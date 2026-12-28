#!/usr/bin/env python3
"""Check that README.md matches the casks and formulae of this tap.

Default mode is offline: Casks/*.rb is the list of available apps, and README.md must
document exactly these apps with the requirements and links of their definitions.
With --live it also downloads every cask's archive from its public GitHub release and
compares the SHA-256. Nothing is installed or executed.

The definitions are read as text by a small strict parser. Ruby is never run, and a line
the parser does not know is an error: a skipped line could hide a requirement.
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import re
import shlex
import sys
import tempfile
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

TAP = "bobuk-io/tap"
OWNER = "bobuk-io"
WEB = "https://github.com"
API = "https://api.github.com"
TIMEOUT = 60  # seconds without data
CHUNK = 1 << 20

# `depends_on macos: :sonoma` is a minimum in Homebrew, not an exact version.
MACOS = {
    "big_sur": "11",
    "monterey": "12",
    "ventura": "13",
    "sonoma": "14",
    "sequoia": "15",
    "tahoe": "26",
    "golden_gate": "27",
}


class Unsupported(Exception):
    """A definition has syntax this checker cannot judge."""


@dataclass
class Cask:
    token: str
    path: Path
    version: str
    sha256: str
    url: str
    homepage: str
    macos: str  # symbol of the oldest supported release
    unavailable: str | None  # "disable!" or "deprecate!"
    repo: str = ""  # owner/name
    tag: str = ""
    archive: str = ""


@dataclass
class Formula:
    token: str
    path: Path
    repo: str
    platforms: set[tuple[str, str]] = field(default_factory=set)  # (macOS|Linux, arm64|x86_64)


# --- definitions -----------------------------------------------------------------------

STR = r'"((?:[^"\\]|\\.)*)"'
DATE_BECAUSE = r'(?:\s+[a-z_]+: (?:"[^"]*"|:\w+)(?:, [a-z_]+: (?:"[^"]*"|:\w+))*)?'

# Every accepted one-line cask stanza. A value the checker needs is group 1.
CASK_LINES = {
    "version": re.compile(r'version "([0-9]+(?:\.[0-9]+)*)"'),
    "sha256": re.compile(r'sha256 "([0-9a-f]{64})"'),
    "url": re.compile(r"url " + STR),
    "name": re.compile(r"name " + STR),
    "desc": re.compile(r"desc " + STR),
    "homepage": re.compile(r'homepage "(https://[^"#\s]+)"'),
    "macos": re.compile(r'depends_on macos: (?=:\w+$|">= :\w+"$)(?:">= )?:(\w+)"?'),
    "app": re.compile(r"app " + STR),
    "binary": re.compile(r"binary " + STR + r'(?:, target: "[^"]+")?'),
    "auto_updates": re.compile(r"auto_updates (true|false)"),
    "disable!": re.compile(r"disable!" + DATE_BECAUSE),
    "deprecate!": re.compile(r"deprecate!" + DATE_BECAUSE),
    "zap": re.compile(r"zap trash: " + STR),
}
CASK_REQUIRED = ("version", "sha256", "url", "homepage", "macos", "app")
CASK_REPEATED = ("name", "app", "binary")
LIVECHECK_LINE = re.compile(r"(?:url :\w+|url \"[^\"]*\"|strategy :\w+|regex\(.*\)i?)")


def source_lines(path: Path):
    """(number, line) of every line that is not blank and not a comment."""
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip() and not line.lstrip().startswith("#"):
            yield number, line.rstrip()


def unsupported(path: Path, number: int, line: str) -> Unsupported:
    return Unsupported(f"{path.parent.name}/{path.name}:{number}: unsupported syntax: {line.strip()}")


def parse_cask(path: Path) -> Cask:
    where = f"{path.parent.name}/{path.name}"
    lines = list(source_lines(path))
    head = re.fullmatch(r'cask "([a-z0-9][a-z0-9@.-]*)" do', lines[0][1]) if lines else None
    if not head:
        raise Unsupported(f'{where}: does not start with: cask "<token>" do')
    if lines[-1][1] != "end":
        raise unsupported(path, *lines[-1])
    if head[1] != path.stem:
        raise Unsupported(f'{where}: the token "{head[1]}" differs from the file name')

    found: dict[str, str] = {}
    block = None  # the inside of `livecheck do` or `zap trash: [`
    for number, line in lines[1:-1]:
        text = line.strip()
        if block == "livecheck":
            if text == "end":
                block = None
            elif not LIVECHECK_LINE.fullmatch(text):
                raise unsupported(path, number, line)
            continue
        if block == "zap":
            if text == "]":
                block = None
            elif not re.fullmatch(STR + ",?", text):
                raise unsupported(path, number, line)
            continue
        if text == "livecheck do":
            block = "livecheck"
            continue
        if text == "zap trash: [":
            block = "zap"
            continue
        for key, pattern in CASK_LINES.items():
            match = pattern.fullmatch(text)
            if match:
                break
        else:
            raise unsupported(path, number, line)
        if key in found and key not in CASK_REPEATED:
            raise Unsupported(f"{where}:{number}: a second {text.split()[0]} stanza")
        found[key] = match[1] if match.groups() else ""
    if block:
        raise Unsupported(f"{where}: the {block} block is not closed")
    missing = [key for key in CASK_REQUIRED if key not in found]
    if missing:
        names = ", ".join("depends_on macos" if key == "macos" else key for key in missing)
        raise Unsupported(f"{where}: no {names} stanza")
    if found["macos"] not in MACOS:
        raise Unsupported(f"{where}: unknown macOS release :{found['macos']}")

    version = found["version"]
    url = found["url"].replace("#{version}", version)
    # The archive name proves both processor types; another name needs a new rule here.
    match = re.fullmatch(
        rf"{re.escape(WEB)}/({OWNER}/[\w.-]+)/releases/download/([^/#]+)/([\w.-]+-universal\.zip)", url
    )
    if not match:
        raise Unsupported(
            f"{where}: unsupported url {url}: expected "
            f"{WEB}/{OWNER}/<repo>/releases/download/v<version>/<Name>-<version>-universal.zip"
        )
    repo, tag, archive = match.groups()
    if tag != f"v{version}" or not archive.endswith(f"-{version}-universal.zip"):
        raise Unsupported(f"{where}: the url {url} is not of version {version}")
    return Cask(
        token=path.stem,
        path=path,
        version=version,
        sha256=found["sha256"],
        url=url,
        homepage=found["homepage"],
        macos=found["macos"],
        unavailable=next((key for key in ("disable!", "deprecate!") if key in found), None),
        repo=repo,
        tag=tag,
        archive=archive,
    )


FORMULA_LINE = re.compile(
    r'(?:(?:desc|license|version) "[^"]*"|homepage "https://[^"]+"'
    r'|(?:depends_on|uses_from_macos) "[^"]+"(?: => (?::\w+|\[:\w+(?:, :\w+)*\]))?)'
)
FORMULA_URL = re.compile(r'url "(https://[^"]+)"')
FORMULA_SHA = re.compile(r'sha256 "[0-9a-f]{64}"')
FORMULA_REPO = re.compile(rf"{re.escape(WEB)}/([\w.-]+/[\w.-]+)/releases/download/[^/]+/[^/]+")
OS_BLOCK = {"on_macos do": "macOS", "on_linux do": "Linux"}
CPU_BLOCK = {"on_arm do": "arm64", "on_intel do": "x86_64"}


def parse_formula(path: Path) -> Formula:
    where = f"{path.parent.name}/{path.name}"
    lines = list(source_lines(path))
    class_name = "".join(part.capitalize() for part in re.split(r"[-_]", path.stem))
    if not lines or lines[0][1] != f"class {class_name} < Formula":
        raise Unsupported(f"{where}: does not start with: class {class_name} < Formula")
    if lines[-1][1] != "end":
        raise unsupported(path, *lines[-1])

    repos: set[str] = set()
    platforms: set[tuple[str, str]] = set()
    skipping = False  # the Ruby body of `def install` or `test do`: not metadata
    livecheck = False
    system = cpu = None
    for number, line in lines[1:-1]:
        text = line.strip()
        if skipping:
            skipping = line != "  end"
        elif livecheck:
            if text == "end":
                livecheck = False
            elif not LIVECHECK_LINE.fullmatch(text):
                raise unsupported(path, number, line)
        elif line in ("  def install", "  test do"):
            skipping = True
        elif line == "  livecheck do":
            livecheck = True
        elif text in OS_BLOCK and not system:
            system = OS_BLOCK[text]
        elif text in CPU_BLOCK and system and not cpu:
            cpu = CPU_BLOCK[text]
        elif text == "end" and cpu:
            cpu = None
        elif text == "end" and system:
            system = None
        elif FORMULA_URL.fullmatch(text) and system and cpu:
            url = FORMULA_URL.fullmatch(text)[1]
            match = FORMULA_REPO.fullmatch(url)
            if not match:
                raise Unsupported(f"{where}:{number}: unsupported url {url}")
            repos.add(match[1])
            platforms.add((system, cpu))
        elif FORMULA_SHA.fullmatch(text) and cpu:
            pass
        elif FORMULA_LINE.fullmatch(text) and not cpu:
            pass
        else:
            raise unsupported(path, number, line)
    if skipping or livecheck or system:
        raise Unsupported(f"{where}: a block is not closed")
    if len(repos) != 1:
        raise Unsupported(f"{where}: expected the release archives of one repository, found {sorted(repos)}")
    return Formula(path.stem, path, repos.pop(), platforms)


def load(folder: Path, parse, errors: list[str]) -> dict:
    """Parse every definition. A broken one is an error and does not hide the others."""
    result = {}
    for path in sorted(folder.rglob("*.rb")):
        try:
            result[path.stem] = parse(path)
        except (Unsupported, UnicodeDecodeError) as error:
            errors.append(str(error))
    return result


# --- README ----------------------------------------------------------------------------


@dataclass
class Command:
    line: int
    verb: str
    flags: list[str]
    names: list[str]
    text: str
    fenced: bool


@dataclass
class Section:
    title: str
    text: str = ""
    commands: list[Command] = field(default_factory=list)


def brew_commands(code: str, line: int, fenced: bool) -> list[Command]:
    lexer = shlex.shlex(code, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        words = list(lexer)
    except ValueError:  # an apostrophe in a code span that is not a shell command
        words = code.split()
    commands = []
    while "brew" in words:
        words = words[words.index("brew") + 1 :]
        end = next((i for i, word in enumerate(words) if re.fullmatch(r"[;&|()<>]+", word)), len(words))
        call = words[:end]
        if call:
            rest = call[1:]
            commands.append(
                Command(
                    line,
                    call[0],
                    [word for word in rest if word.startswith("-")],
                    [word for word in rest if not word.startswith("-")],
                    shlex.join(["brew", *call]),
                    fenced,
                )
            )
    return commands


def parse_readme(text: str) -> list[Section]:
    """Split README.md at its `## ` headings and collect the brew commands of each part."""
    # Hidden text documents nothing. Keep its line breaks for the line numbers.
    text = re.sub(r"<!--.*?(?:-->|\Z)", lambda match: "\n" * match[0].count("\n"), text, flags=re.S)
    sections = [Section("(introduction)")]
    prose: list[tuple[int, str]] = []

    def flush() -> None:
        if prose:
            block = "\n".join(line for _, line in prose)
            for match in re.finditer(r"(`+)(.+?)\1", block, flags=re.S):
                number = prose[0][0] + block.count("\n", 0, match.start())
                sections[-1].commands += brew_commands(" ".join(match[2].split()), number, False)
            prose.clear()

    fence = None
    pending = ""  # a shell line that goes on after a backslash
    for number, line in enumerate(text.splitlines(), 1):
        mark = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if fence:
            if mark and mark[1].startswith(fence) and not line.strip().strip(fence[0]):
                fence = None
            elif line.endswith("\\"):
                pending += line[:-1] + " "
            else:
                sections[-1].commands += brew_commands(pending + line, number, True)
                pending = ""
        elif mark:
            flush()
            fence = mark[1]
        elif line.startswith("## "):
            flush()
            sections.append(Section(line[3:].strip()))
        elif not line.strip():
            flush()
        else:
            prose.append((number, line))
        sections[-1].text += line + "\n"
    flush()
    for section in sections:
        section.text = " ".join(section.text.split())
    return sections


# --- offline check ---------------------------------------------------------------------


def check_links(section: Section, repo: str, need_releases: bool) -> list[str]:
    errors = []
    source = f"{WEB}/{repo}"
    links = [link.rstrip(".,;:") for link in re.findall(r"https?://(?:www\.)?github\.com/[^\s)>\]\"'`]*", section.text)]
    for link in links:
        if link != source and not link.startswith((source + "/", source + "#")):
            errors.append(f'README.md section "{section.title}": link {link} is not of {source}')
    if source not in links:
        errors.append(f'README.md section "{section.title}": no source link {source}')
    if need_releases and not any(link.startswith(source + "/releases") for link in links):
        errors.append(f'README.md section "{section.title}": no releases link {source}/releases')
    return errors


def check_cask_section(cask: Cask, section: Section) -> list[str]:
    where = f'README.md section "{section.title}"'
    errors = check_links(section, cask.repo, need_releases=True)
    number = MACOS[cask.macos]
    codename = cask.macos.replace("_", " ")
    names = "|".join(name.replace("_", " ") for name in MACOS)

    stated = re.search(rf"Requires macOS (?:\d+|{names})\b(?: \([\w ]+\))? or (?:later|newer)", section.text, re.I)
    if not stated:
        errors.append(f'{where}: no "Requires macOS {number} … or later"')
    mentions = re.finditer(rf"\bmacOS (\d+(?:\.\d+)*|(?:{names})\b)(?: \(([\w ]+)\))?", section.text, re.I)
    for match in mentions:
        release, extra = match[1].lower(), (match[2] or "").lower()
        if release not in (number, codename) or extra not in ("", codename):
            errors.append(f"{where}: says {match[0]}, but {cask.path.name} requires macOS {number} ({codename.title()})")
    for processor in ("Apple Silicon", "Intel"):
        if not re.search(rf"\b{processor}\b", section.text, re.I):
            errors.append(f"{where}: does not name {processor}, but {cask.archive} is universal")
    for link in re.findall(r"https?://bobuk\.io/apps/[^\s)>\]\"'`]*", section.text):
        if not link.startswith(cask.homepage):
            errors.append(f"{where}: link {link} is not of the homepage {cask.homepage}")
    return errors


def check_formula_section(formula: Formula, section: Section) -> list[str]:
    where = f'README.md section "{section.title}"'
    errors = check_links(section, formula.repo, need_releases=True)
    # README states systems and processors apart, so every combination must exist.
    systems = {system for system, _ in formula.platforms}
    processors = {processor for _, processor in formula.platforms}
    if len(formula.platforms) != len(systems) * len(processors):
        errors.append(f"{formula.path.name}: not every system has the same processors: {sorted(formula.platforms)}")
    for name in ("macOS", "Linux", "arm64", "x86_64"):
        stated = re.search(rf"\b{name}\b", section.text) is not None
        defined = name in systems | processors
        if stated and not defined:
            errors.append(f"{where}: names {name}, but {formula.path.name} has no archive for it")
        elif defined and not stated:
            errors.append(f"{where}: does not name {name}, but {formula.path.name} supports it")
    return errors


def check_command(command: Command, casks: dict[str, Cask], formulae: dict[str, Formula]) -> list[str]:
    where = f"README.md:{command.line}: `{command.text}`"
    errors = []
    is_cask = "--cask" in command.flags or "--casks" in command.flags
    for name in command.names:
        if not name.startswith(TAP + "/"):
            if command.verb in ("install", "reinstall"):
                errors.append(f"{where}: write the full name {TAP}/<name>, not {name}")
            continue
        token = name[len(TAP) + 1 :]
        if is_cask and token in casks:
            if casks[token].unavailable:
                errors.append(f"{where}: the cask {token} is unavailable ({casks[token].unavailable})")
        elif is_cask and token in formulae:
            errors.append(f"{where}: {token} is a formula, not a cask: remove --cask")
        elif not is_cask and token in casks:
            errors.append(f"{where}: {token} is a cask: add --cask")
        elif not is_cask and token in formulae:
            pass
        else:
            kind = "cask" if is_cask else "formula"
            errors.append(f"{where}: unknown {kind} {token}")
    return errors


def check_offline(root: Path) -> tuple[dict[str, Cask], dict[str, Formula], list[str], list[str]]:
    """Return the casks, the formulae, the errors and the notes (which do not fail)."""
    errors: list[str] = []
    notes: list[str] = []
    casks = load(root / "Casks", parse_cask, errors)
    formulae = load(root / "Formula", parse_formula, errors)
    active = {token: cask for token, cask in casks.items() if not cask.unavailable}
    if not active:
        errors.append("Casks: no active cask found")
    try:
        sections = parse_readme((root / "README.md").read_text(encoding="utf-8"))
    except OSError as error:
        errors.append(f"README.md: {error.strerror}")
        return casks, formulae, errors, notes

    # A definition that did not parse has its own error: do not call it unknown too.
    broken = {path.stem for folder in ("Casks", "Formula") for path in (root / folder).rglob("*.rb")}
    broken -= casks.keys() | formulae.keys()
    known = casks.keys() | formulae.keys() | broken
    installs: dict[tuple[str, str], list[Section]] = {}
    for section in sections:
        for command in section.commands:
            if any(name[len(TAP) + 1 :] in broken for name in command.names if name.startswith(TAP + "/")):
                continue
            errors += check_command(command, casks, formulae)
            if command.fenced and command.verb == "install" and len(command.names) == 1:
                if command.flags in ([], ["--cask"]):
                    key = ("cask" if command.flags else "formula", command.names[0])
                    installs.setdefault(key, []).append(section)
        # Names outside commands, for example in a sentence.
        for token in sorted(set(re.findall(rf"\b{TAP}/([\w@.-]*\w)", section.text)) - known):
            message = f'README.md section "{section.title}": {TAP}/{token} is not in this tap'
            if not any(f"{TAP}/{token}" in command.names for command in section.commands):
                errors.append(message)

    owners: dict[int, str] = {}
    for kind, items, check in (("cask", active, check_cask_section), ("formula", formulae, check_formula_section)):
        for token, item in items.items():
            command = f"brew install {'--cask ' if kind == 'cask' else ''}{TAP}/{token}"
            places = installs.get((kind, f"{TAP}/{token}"), [])
            if not places:
                if kind == "cask":
                    errors.append(f"README.md: no code block with `{command}` for {item.path.name}")
                else:
                    notes.append(f"README.md does not document the formula {token} (`{command}`)")
                continue
            if len(places) > 1:
                errors.append(f"README.md: `{command}` is in {len(places)} code lines, expected one")
            section = places[0]
            if id(section) in owners:
                errors.append(f'README.md section "{section.title}": installs both {owners[id(section)]} and {token}')
                continue
            owners[id(section)] = token
            errors += check(item, section)
    return casks, formulae, errors, notes


# --- live check ------------------------------------------------------------------------


class Missing(Exception):
    """GitHub answered, and the release or the asset is not there."""


class Mismatch(Exception):
    """The release is there and differs from the cask."""


class Incomplete(Exception):
    """No answer to rely on: network, API or rate limit. Says nothing about the cask."""


def open_url(url: str, accept: str):
    request = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "catalog-check"})
    try:
        return urllib.request.urlopen(request, timeout=TIMEOUT)
    except urllib.error.HTTPError as error:
        error.close()
        if error.code in (404, 410):
            raise Missing(f"HTTP {error.code} for {url}") from None
        hint = " (GitHub rate limit)" if error.headers.get("x-ratelimit-remaining") == "0" else ""
        raise Incomplete(f"HTTP {error.code}{hint} for {url}") from None
    except (OSError, http.client.HTTPException) as error:
        raise Incomplete(f"{error} for {url}") from None


def find_asset(cask: Cask, api: str) -> dict:
    url = f"{api}/repos/{cask.repo}/releases/tags/{cask.tag}"
    try:
        with open_url(url, "application/vnd.github+json") as response:
            release = json.load(response)
        tag, draft = release["tag_name"], release["draft"]
        assets = {asset["name"]: asset for asset in release["assets"]}
        asset = assets.get(cask.archive)
        if asset:
            asset = {key: asset[key] for key in ("state", "size", "browser_download_url")}
    except Missing as error:
        raise Missing(f"no published release {cask.tag} in {cask.repo}: {error}") from None
    except (OSError, http.client.HTTPException) as error:
        raise Incomplete(f"{error} for {url}") from None
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise Incomplete(f"unexpected API answer ({type(error).__name__}: {error}) for {url}") from None
    if tag != cask.tag:
        raise Mismatch(f"the release has the tag {tag}, the cask needs {cask.tag}")
    if draft:
        raise Missing(f"the release {tag} is a draft")
    if not asset or asset["state"] != "uploaded":
        raise Missing(f"the release {tag} has no asset {cask.archive}; it has: {', '.join(sorted(assets)) or 'nothing'}")
    if asset["browser_download_url"] != cask.url:
        raise Mismatch(f"the asset url is {asset['browser_download_url']}, the cask has {cask.url}")
    return asset


def download(url: str, target: Path, size: int) -> str:
    """Save the archive and return its SHA-256. A short or long body is Incomplete."""
    digest = hashlib.sha256()
    received = 0
    with open_url(url, "application/octet-stream") as response, target.open("wb") as file:
        try:
            while received <= size:
                chunk = response.read(CHUNK)
                if not chunk:
                    break
                received += len(chunk)
                digest.update(chunk)
                file.write(chunk)
        except (OSError, http.client.HTTPException) as error:
            raise Incomplete(f"download stopped after {received} bytes: {error}") from None
    if received != size:
        raise Incomplete(f"received {received} bytes, the asset has {size}")
    return digest.hexdigest()


def verify_live(cask: Cask, api: str, web: str) -> bool:
    """Verify one cask against its published release and print the evidence."""
    actual = "not computed"
    try:
        asset = find_asset(cask, api)
        with tempfile.TemporaryDirectory(prefix="catalog-") as folder:
            actual = download(web + cask.url[len(WEB) :], Path(folder) / cask.archive, asset["size"])
        if actual != cask.sha256:
            raise Mismatch("the SHA-256 of the archive differs from the cask")
        outcome = "VERIFIED"
    except Missing as error:
        outcome = f"MISSING: {error}"
    except Mismatch as error:
        outcome = f"MISMATCH: {error}"
    except Incomplete as error:
        outcome = f"INCOMPLETE: {error}"
    print(
        f"{cask.token}\n"
        f"  version:         {cask.version}\n"
        f"  release:         {WEB}/{cask.repo}/releases/tag/{cask.tag}\n"
        f"  archive:         {cask.archive}\n"
        f"  cask url:        {cask.url}\n"
        f"  expected sha256: {cask.sha256}\n"
        f"  actual sha256:   {actual}\n"
        f"  checked at:      {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S} UTC\n"
        f"  outcome:         {outcome}",
        flush=True,
    )
    return outcome == "VERIFIED"


# --- command line ----------------------------------------------------------------------


def main(argv: list[str] | None = None, *, api: str = API, web: str = WEB) -> int:
    """Return 0 only when every requested check was complete and passed."""
    parser = argparse.ArgumentParser(description="Check README.md against Casks/*.rb and Formula/*.rb.")
    parser.add_argument("--live", action="store_true", help="also download and verify every cask's public archive")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent, help="the tap's folder")
    options = parser.parse_args(argv)

    casks, formulae, errors, notes = check_offline(options.root)
    active = [cask for cask in casks.values() if not cask.unavailable]
    # A definition that did not parse cannot be verified, but it counts.
    expected = len(list((options.root / "Casks").rglob("*.rb"))) - (len(casks) - len(active))
    for note in notes:
        print(f"note: {note}")
    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    print(
        f"offline: {'FAILED' if errors else 'ok'}: "
        f"{len(active)} active casks ({', '.join(cask.token for cask in active)}), "
        f"{len(formulae)} formulae ({', '.join(formulae)}), {len(errors)} errors",
        flush=True,
    )
    if not options.live:
        return 1 if errors else 0

    verified = sum([verify_live(cask, api, web) for cask in active])
    complete = expected > 0 and verified == expected
    print(f"live: {'ok' if complete else 'FAILED'}: {verified} of {expected} active casks verified")
    return 0 if complete and not errors else 1


if __name__ == "__main__":
    sys.exit(main())
