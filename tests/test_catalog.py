"""Tests of scripts/check_catalog.py. They use temporary taps and a local HTTP server only."""

import contextlib
import hashlib
import importlib.util
import io
import json
import re
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("check_catalog", ROOT / "scripts" / "check_catalog.py")
catalog = importlib.util.module_from_spec(SPEC)
sys.modules["check_catalog"] = catalog
SPEC.loader.exec_module(catalog)

ARCHIVE = b"a made-up archive"
SHA = hashlib.sha256(ARCHIVE).hexdigest()

CASK = """cask "@token@" do
  version "1.2.3"
  sha256 "@sha@"

  url "https://github.com/bobuk-io/@token@/releases/download/v#{version}/@Name@-#{version}-universal.zip"
  name "@Name@"
  desc "Example"
  homepage "https://bobuk.io/apps/@token@/"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on macos: :sonoma

  app "@Name@.app"
  binary "#{appdir}/@Name@.app/Contents/MacOS/@Name@", target: "@token@"

  zap trash: [
    "~/.config/@token@",
    "~/Library/Preferences/io.bobuk.@token@.plist",
  ]
end
"""

FORMULA = """class Tool < Formula
  desc "Example"
  homepage "https://github.com/bobuk/tool"
  license "MIT"

  livecheck do
    url :homepage
    strategy :github_latest
  end

  uses_from_macos "git"

  on_macos do
    on_arm do
      url "https://github.com/bobuk/tool/releases/download/v2.0.0/tool-v2.0.0-aarch64-apple-darwin.tar.gz"
      sha256 "@sha@"
    end
    on_intel do
      url "https://github.com/bobuk/tool/releases/download/v2.0.0/tool-v2.0.0-x86_64-apple-darwin.tar.gz"
      sha256 "@sha@"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/tool/releases/download/v2.0.0/tool-v2.0.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "@sha@"
    end
    on_intel do
      url "https://github.com/bobuk/tool/releases/download/v2.0.0/tool-v2.0.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "@sha@"
    end
  end

  def install
    bin.install "tool"
  end

  test do
    system bin/"tool", "--version"
  end
end
""".replace("@sha@", SHA)

CASK_SECTION = """## @Name@

[@Name@](https://bobuk.io/apps/@token@/) ([source](https://github.com/bobuk-io/@token@)).
Requires macOS 14 (Sonoma) or later, on Apple Silicon or Intel.

```sh
brew install --cask bobuk-io/tap/@token@
open /Applications/@Name@.app
```

Archives: [@Name@ releases](https://github.com/bobuk-io/@token@/releases). Update with
`brew upgrade --cask bobuk-io/tap/@token@`.

"""

FORMULA_SECTION = """## tool

[tool](https://github.com/bobuk/tool) for macOS and Linux, on arm64 or x86_64, from its
[releases](https://github.com/bobuk/tool/releases).

```sh
brew install bobuk-io/tap/tool
```
"""


def fill(template, token):
    return template.replace("@token@", token).replace("@Name@", token.capitalize()).replace("@sha@", SHA)


class TapCase(unittest.TestCase):
    """A valid temporary tap with the casks alpha and beta and the formula tool."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.write("Casks/alpha.rb", fill(CASK, "alpha"))
        self.write("Casks/beta.rb", fill(CASK, "beta"))
        self.write("Formula/tool.rb", FORMULA)
        self.write("README.md", "# Tap\n\n" + fill(CASK_SECTION, "alpha") + fill(CASK_SECTION, "beta") + FORMULA_SECTION)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def edit(self, name, old, new):
        text = (self.root / name).read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.write(name, text.replace(old, new))

    def run_checker(self, *arguments, **endpoints):
        output, errors = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            code = catalog.main(["--root", str(self.root), *arguments], **endpoints)
        return code, output.getvalue(), errors.getvalue()

    def assert_passes(self):
        code, output, errors = self.run_checker()
        self.assertEqual((code, errors), (0, ""), output)
        return output

    def assert_fails(self, *messages):
        code, output, errors = self.run_checker()
        self.assertEqual(code, 1, output)
        for message in messages:
            self.assertIn(message, errors)
        return errors


class RealTapTest(unittest.TestCase):
    """The committed README.md, casks and formulae."""

    @classmethod
    def setUpClass(cls):
        cls.casks, cls.formulae, cls.errors, cls.notes = catalog.check_offline(ROOT)
        cls.sections = {section.title: section for section in catalog.parse_readme((ROOT / "README.md").read_text())}

    def test_catalog_matches_the_definitions(self):
        self.assertEqual(self.errors, [])
        self.assertTrue(self.casks)
        self.assertEqual(len(self.casks), len(list((ROOT / "Casks").glob("*.rb"))))

    def test_all_six_apps_are_documented(self):
        apps = {
            "ting": "Ting",
            "splash-finish": "Splash Finish",
            "groundwork": "Groundwork",
            "ahti": "Ahti",
            "lowkey": "lowkey",
            "hascs": "HAScS",
        }
        for token, title in apps.items():
            with self.subTest(token):
                section = self.sections[title]
                self.assertEqual(catalog.check_cask_section(self.casks[token], section), [])
                self.assertIn(f"brew install --cask bobuk-io/tap/{token}", [c.text for c in section.commands])

    def test_both_formula_sections_are_documented(self):
        for token in ("spruce", "lorebook"):
            with self.subTest(token):
                section = self.sections[token]
                self.assertEqual(catalog.check_formula_section(self.formulae[token], section), [])
                self.assertIn(f"brew install bobuk-io/tap/{token}", [c.text for c in section.commands])
                self.assertNotIn(token, self.casks)


class OfflineTest(TapCase):
    def test_valid_tap_passes(self):
        output = self.assert_passes()
        self.assertIn("2 active casks (alpha, beta), 1 formulae (tool)", output)

    def test_empty_inventory_fails(self):
        for path in (self.root / "Casks").iterdir():
            path.unlink()
        self.assert_fails("no active cask found")

    def test_missing_install_command(self):
        self.edit("README.md", fill(CASK_SECTION, "beta"), "")
        self.assert_fails("no code block with `brew install --cask bobuk-io/tap/beta` for beta.rb")

    def test_hidden_or_inline_command_is_not_documentation(self):
        block = "```sh\nbrew install --cask bobuk-io/tap/beta\nopen /Applications/Beta.app\n```"
        for name, text in {"comment": f"<!--\n{block}\n-->", "inline": "`brew install --cask bobuk-io/tap/beta`"}.items():
            with self.subTest(name):
                self.setUp()
                self.edit("README.md", block, text)
                self.assert_fails("no code block with `brew install --cask bobuk-io/tap/beta`")

    def test_extra_install_command(self):
        self.edit("README.md", "## tool", fill(CASK_SECTION, "gamma") + "## tool")
        self.assert_fails("`brew install --cask bobuk-io/tap/gamma`: unknown cask gamma")

    def test_unknown_name_in_a_sentence(self):
        self.edit("README.md", "# Tap\n", "# Tap\n\nSee also bobuk-io/tap/gamma.\n")
        self.assert_fails("bobuk-io/tap/gamma is not in this tap")

    def test_short_name(self):
        self.edit("README.md", "install --cask bobuk-io/tap/beta", "install --cask beta")
        self.assert_fails("write the full name bobuk-io/tap/<name>, not beta")

    def test_two_apps_in_one_section(self):
        self.edit("README.md", "## Beta\n", "")
        self.assert_fails("installs both alpha and beta")

    def test_unavailable_cask(self):
        for stanza in ('disable! date: "2026-12-01", because: :discontinued', "deprecate!"):
            with self.subTest(stanza):
                self.setUp()
                self.edit("Casks/beta.rb", '  app "Beta.app"\n', f'  app "Beta.app"\n  {stanza}\n')
                self.assert_fails(f"the cask beta is unavailable ({stanza.split()[0]})")
                self.edit("README.md", fill(CASK_SECTION, "beta"), "")
                self.assertIn("1 active casks (alpha)", self.assert_passes())

    def test_formula_and_cask_confusion(self):
        self.edit("README.md", "brew install bobuk-io/tap/tool", "brew install --cask bobuk-io/tap/tool")
        self.assert_fails("tool is a formula, not a cask: remove --cask")
        self.edit("README.md", "install --cask bobuk-io/tap/alpha", "install bobuk-io/tap/alpha")
        self.assert_fails("alpha is a cask: add --cask", "no code block with `brew install --cask bobuk-io/tap/alpha`")

    def test_undocumented_formula_is_a_note(self):
        self.edit("README.md", FORMULA_SECTION, "")
        self.assertIn("note: README.md does not document the formula tool", self.assert_passes())

    def test_wrong_macos(self):
        good = "macOS 14 (Sonoma) or later"
        for bad in ("macOS 13 or later", "macOS 14 (Ventura) or later", "macOS Tahoe or newer", "macOS 14.4 or later"):
            with self.subTest(bad):
                self.setUp()
                self.edit("README.md", good, bad)
                self.assert_fails("but alpha.rb requires macOS 14 (Sonoma)")
        self.setUp()
        self.edit("README.md", f"Requires {good}, on", "Runs on")
        self.assert_fails('no "Requires macOS 14')

    def test_changed_macos_in_the_cask(self):
        self.edit("Casks/alpha.rb", ":sonoma", '">= :sequoia"')
        self.assert_fails("alpha.rb requires macOS 15 (Sequoia)")

    def test_macos_wording(self):
        for wording in ("macOS 14 or later", "macOS Sonoma or newer", "macOS 14\n(Sonoma) or later"):
            with self.subTest(wording):
                self.setUp()
                self.edit("README.md", "macOS 14 (Sonoma) or later", wording)
                self.assert_passes()

    def test_missing_processor(self):
        self.edit("README.md", "on Apple Silicon or Intel", "on Apple Silicon")
        self.assert_fails("does not name Intel")

    def test_formula_platforms(self):
        self.edit("README.md", "macOS and Linux", "macOS")
        self.assert_fails("does not name Linux")
        linux = FORMULA[FORMULA.index("  on_linux do") : FORMULA.index("  def install")]
        self.edit("Formula/tool.rb", linux, "")
        self.assert_passes()
        self.edit("README.md", "for macOS,", "for macOS and Linux,")
        self.assert_fails("names Linux, but tool.rb has no archive for it")

    def test_wrong_links(self):
        cases = {
            "https://github.com/bobuk-io/alpha/releases": "https://github.com/bobuk-io/beta/releases",
            "https://github.com/bobuk-io/alpha)": "https://github.com/bobuk-io/alphabet)",
            "https://bobuk.io/apps/alpha/": "https://bobuk.io/apps/beta/",
            "https://github.com/bobuk/tool/releases": "https://github.com/bobuk/other/releases",
        }
        for good, bad in cases.items():
            with self.subTest(bad):
                self.setUp()
                self.edit("README.md", good, bad)
                self.assert_fails(f"link {bad.rstrip(')')} is not of")

    def test_missing_links(self):
        self.edit("README.md", " ([source](https://github.com/bobuk-io/alpha))", "")
        self.edit("README.md", "[Beta releases](https://github.com/bobuk-io/beta/releases)", "Beta releases")
        self.assert_fails(
            "no source link https://github.com/bobuk-io/alpha",
            "no releases link https://github.com/bobuk-io/beta/releases",
        )

    def test_unsupported_cask(self):
        cases = [
            ('  version "1.2.3"', "  version :latest"),
            (f'  sha256 "{SHA}"', "  sha256 :no_check"),
            (f'  sha256 "{SHA}"', f'  sha256 arm: "{SHA}", intel: "{SHA}"'),
            ("  depends_on macos: :sonoma", "  depends_on macos: [:sonoma, :tahoe]"),
            ("  depends_on macos: :sonoma", "  depends_on macos: :sonoma\n  depends_on arch: :arm64"),
            ("  depends_on macos: :sonoma", "  on_arm do\n    depends_on macos: :sonoma\n  end"),
            ("    strategy :github_latest", "    system \"true\""),
            ('  app "Alpha.app"', '  app "Alpha.app" if true'),
            ('  app "Alpha.app"', '  pkg "Alpha.pkg"'),
        ]
        for old, new in cases:
            with self.subTest(new):
                self.setUp()
                self.edit("Casks/alpha.rb", old, new)
                errors = self.assert_fails("unsupported syntax: ")
                self.assertRegex(errors, r"Casks/alpha\.rb:\d+: ")
                self.assertNotIn("unknown cask", errors)

    def test_incomplete_cask(self):
        cases = [
            ("  depends_on macos: :sonoma\n", "", "no depends_on macos stanza"),
            (":sonoma", ":sonomaa", "unknown macOS release :sonomaa"),
            ('  version "1.2.3"', '  version "1.2.3"\n  version "1.2.4"', "a second version stanza"),
            ("v#{version}", "v1.2.2", "is not of version 1.2.3"),
            ("bobuk-io/alpha", "someone/alpha", "unsupported url"),
            ("-universal.zip", "-arm64.zip", "unsupported url"),
            ("#{version}-u", "#{version.major}-u", "unsupported url"),
            ('cask "alpha"', 'cask "alpine"', "differs from the file name"),
            ("  ]\nend", "end", "block is not closed"),
        ]
        for old, new, message in cases:
            with self.subTest(message):
                self.setUp()
                self.edit("Casks/alpha.rb", old, new)
                self.assert_fails("Casks/alpha.rb", message)
        self.write("Casks/alpha.rb", "")
        self.assert_fails("Casks/alpha.rb: does not start with")

    def test_unsupported_formula(self):
        cases = [
            ('  license "MIT"', '  license "MIT"\n  head "https://github.com/bobuk/tool.git"', "unsupported syntax"),
            ("    on_arm do", "    if Hardware::CPU.arm?", "unsupported syntax"),
            ("https://github.com/bobuk/tool/releases", "https://example.com/tool/releases", "unsupported url"),
            ("class Tool < Formula", "class Other < Formula", "does not start with"),
        ]
        for old, new, message in cases:
            with self.subTest(new):
                self.setUp()
                self.edit("Formula/tool.rb", old, new)
                self.assert_fails("Formula/tool.rb", message)

    def test_ruby_is_not_executed(self):
        marker = self.root / "executed"
        self.edit("Casks/alpha.rb", '  desc "Example"', f'  desc "Example"\n  File.write("{marker}", "")')
        self.assert_fails("unsupported syntax: File.write")
        self.assertFalse(marker.exists())


class LiveTest(TapCase):
    """--live against a local server in place of github.com and api.github.com."""

    def setUp(self):
        super().setUp()
        self.answers = {}  # path -> (status, body) or (status, body, Content-Length)
        self.requests = []
        for token in ("alpha", "beta"):
            self.publish(token)
        case = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                case.requests.append(self.path)
                status, body, *length = case.answers.get(self.path, (404, b"{}"))
                self.send_response(status)
                self.send_header("Content-Length", str(length[0] if length else len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        self.base = f"http://127.0.0.1:{server.server_port}"

    def api_path(self, token):
        return f"/api/repos/bobuk-io/{token}/releases/tags/v1.2.3"

    def file_path(self, token):
        return f"/bobuk-io/{token}/releases/download/v1.2.3/{token.capitalize()}-1.2.3-universal.zip"

    def publish(self, token, body=ARCHIVE, **changes):
        path = self.file_path(token)
        asset = {
            "name": path.rsplit("/", 1)[1],
            "state": "uploaded",
            "size": len(body),
            "browser_download_url": "https://github.com" + path,
        }
        release = {"tag_name": "v1.2.3", "draft": False, "assets": [asset], **changes}
        self.answers[self.api_path(token)] = (200, json.dumps(release).encode())
        self.answers[path] = (200, body)

    def live(self):
        return self.run_checker("--live", api=self.base + "/api", web=self.base)

    def assert_live_fails(self, outcome):
        code, output, _ = self.live()
        self.assertEqual(code, 1, output)
        self.assertIn(f"outcome:         {outcome}", output)
        self.assertIn("live: FAILED: 1 of 2 active casks verified", output)
        return output

    def test_verified(self):
        code, output, errors = self.live()
        self.assertEqual((code, errors), (0, ""), output)
        self.assertEqual(output.count("VERIFIED"), 2)
        self.assertEqual(len(re.findall(rf"actual sha256:   {SHA}", output)), 2)
        self.assertIn("release:         https://github.com/bobuk-io/alpha/releases/tag/v1.2.3", output)
        self.assertRegex(output, r"checked at:      \d{4}-\d\d-\d\d \d\d:\d\d:\d\d UTC")
        self.assertIn("live: ok: 2 of 2 active casks verified", output)

    def test_offline_mode_uses_no_network(self):
        code, output, _ = self.run_checker(api=self.base + "/api", web=self.base)
        self.assertEqual((code, self.requests), (0, []))
        self.assertNotIn("live", output)

    def test_wrong_checksum(self):
        self.publish("alpha", b"another archive")
        output = self.assert_live_fails("MISMATCH: the SHA-256")
        self.assertIn(hashlib.sha256(b"another archive").hexdigest(), output)

    def test_unpublished_version(self):
        self.edit("Casks/alpha.rb", 'version "1.2.3"', 'version "9.9.9"')
        self.assert_live_fails("MISSING: no published release v9.9.9")

    def test_release_of_another_version(self):
        self.publish("alpha", tag_name="v1.2.2")
        self.assert_live_fails("MISMATCH: the release has the tag v1.2.2")

    def test_missing_asset(self):
        self.publish("alpha", assets=[])
        self.assert_live_fails("MISSING: the release v1.2.3 has no asset Alpha-1.2.3-universal.zip")

    def test_asset_under_another_name(self):
        name = "alpha-1.2.3-universal.zip"
        self.publish("alpha", assets=[{"name": name, "state": "uploaded", "size": 1, "browser_download_url": ""}])
        self.assert_live_fails("MISSING: the release v1.2.3 has no asset Alpha-1.2.3-universal.zip; it has: " + name)

    def test_asset_file_is_gone(self):
        del self.answers[self.file_path("alpha")]
        self.assert_live_fails("MISSING: HTTP 404")

    def test_api_failure(self):
        for status in (403, 429, 500):
            with self.subTest(status):
                self.answers[self.api_path("alpha")] = (status, b"{}")
                output = self.assert_live_fails(f"INCOMPLETE: HTTP {status}")
                self.assertNotIn("MISSING", output)

    def test_unexpected_api_answer(self):
        for body in (b"<html>", b"[]", b'{"tag_name": "v1.2.3"}'):
            with self.subTest(body):
                self.answers[self.api_path("alpha")] = (200, body)
                self.assert_live_fails("INCOMPLETE: unexpected API answer")

    def test_download_failure(self):
        self.answers[self.file_path("alpha")] = (503, b"")
        self.assert_live_fails("INCOMPLETE: HTTP 503")
        self.answers[self.file_path("alpha")] = (200, ARCHIVE[:5], len(ARCHIVE))
        self.assert_live_fails("INCOMPLETE: ")

    def test_no_connection(self):
        code, output, _ = self.run_checker("--live", api="http://127.0.0.1:1", web=self.base)
        self.assertEqual(code, 1)
        self.assertEqual(output.count("outcome:         INCOMPLETE: "), 2)
        self.assertIn("live: FAILED: 0 of 2", output)

    def test_offline_errors_fail_a_live_run(self):
        self.edit("README.md", "macOS 14 (Sonoma)", "macOS 13")
        code, output, _ = self.live()
        self.assertEqual(code, 1)
        self.assertIn("live: ok: 2 of 2", output)

    def test_unsupported_cask_is_not_verified(self):
        self.edit("Casks/alpha.rb", "  depends_on macos: :sonoma", "  depends_on arch: :arm64")
        code, output, _ = self.live()
        self.assertEqual(code, 1)
        self.assertIn("live: FAILED: 1 of 2 active casks verified", output)


if __name__ == "__main__":
    unittest.main()
