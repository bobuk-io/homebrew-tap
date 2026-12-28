# bobuk-io Homebrew tap

Official Homebrew casks for bobuk-io macOS apps, and formulae for the
command-line tools spruce and lorebook (macOS and Linux).

## Ting

[Ting](https://bobuk.io/apps/ting/) is a leader-key launcher for apps and links
([source](https://github.com/bobuk-io/ting)).
Requires macOS 14 (Sonoma) or later, on Apple Silicon or Intel.

```sh
brew install --cask bobuk-io/tap/ting
open /Applications/Ting.app
```

If Homebrew asks you to trust the cask, run
`brew trust --cask bobuk-io/tap/ting`, then repeat the install command.

The cask downloads the signed and notarized universal archive from
[Ting releases](https://github.com/bobuk-io/ting/releases), verified with SHA-256.
A Homebrew copy does not update by itself: choose **Ting › Update Ting via Homebrew…**;
built-in Sparkle updates are for manually installed copies. You can also quit Ting,
run `brew upgrade --cask --greedy bobuk-io/tap/ting`, then reopen it.

If Ting is already installed manually, keep using its Sparkle updates or use
`brew install --cask --adopt bobuk-io/tap/ting` to adopt an identical copy.
Homebrew will refuse to adopt a different version. Do not use `--force`.

To uninstall, turn off Ting's launch-at-login setting and quit it, then run:

```sh
brew uninstall --cask bobuk-io/tap/ting
```

Your data is kept. Add `--zap` only if you also want to delete settings,
bindings, micro-apps, their approvals and remembered values, and usage history.

## Splash Finish

[Splash Finish](https://bobuk.io/apps/splash-finish/) is a shared inbox for AI agent
notifications and questions ([source](https://github.com/bobuk-io/splash-finish)).
Requires macOS 14 (Sonoma) or later, on Apple Silicon or Intel. Installs the app and the
`splash-finish` CLI.

```sh
brew install --cask bobuk-io/tap/splash-finish
open "/Applications/Splash Finish.app"
splash-finish install-skills
```

If Homebrew asks for trust, run `brew trust --cask bobuk-io/tap/splash-finish`
and repeat the install.

The cask downloads the signed and notarized universal archive from
[Splash Finish releases](https://github.com/bobuk-io/splash-finish/releases), verified
with SHA-256. The app offers **Update Splash Finish via Homebrew…**;
Sparkle is disabled for Homebrew copies. You can also quit the app and run
`brew upgrade --cask --greedy bobuk-io/tap/splash-finish`, then reopen it.

Before uninstalling, disable **Start at Login**, run `splash-finish uninstall-skills`,
and quit the app. Then run `brew uninstall --cask bobuk-io/tap/splash-finish`.
The inbox and preferences remain unless you explicitly add `--zap`; agent
configuration backups are retained. See the [installation guide](https://bobuk.io/apps/splash-finish/support/)
for switching from the standalone installer while keeping your inbox.

## lowkey

[lowkey](https://bobuk.io/apps/lowkey/) is a minimal browser that opens saved sites in
their own profiles ([source](https://github.com/bobuk-io/lowkey)).
Requires macOS 14 (Sonoma) or later, on Apple Silicon or Intel. Installs the app and the
`lowkeyctl` command.

```sh
brew install --cask bobuk-io/tap/lowkey
open /Applications/lowkey.app
```

If Homebrew asks you to trust the cask, run
`brew trust --cask bobuk-io/tap/lowkey`, then repeat the install command.

The cask downloads the signed and notarized universal archive from
[lowkey releases](https://github.com/bobuk-io/lowkey/releases), verified with SHA-256.
lowkey has no built-in updater. To update, quit lowkey, run
`brew upgrade --cask bobuk-io/tap/lowkey`, then reopen it. Settings, saved sites,
profiles and sign-ins are kept.

If lowkey is already installed manually, use
`brew install --cask --adopt bobuk-io/tap/lowkey` to adopt an identical copy.
Homebrew will refuse to adopt a different version. Do not use `--force`.

To uninstall, quit lowkey, then run:

```sh
brew uninstall --cask bobuk-io/tap/lowkey
```

Your data is kept. Add `--zap` only if you also want to delete the configuration,
input history and every site profile with its cookies and sign-ins.

## HAScS

[HAScS](https://bobuk.io/apps/hascs/) is a menu bar remote for Home Assistant scenes
([source](https://github.com/bobuk-io/HAScS)).
Requires macOS 14 (Sonoma) or later, on Apple Silicon or Intel, and a Home Assistant
instance with a long-lived access token.

```sh
brew install --cask bobuk-io/tap/hascs
open /Applications/HAScS.app
```

If Homebrew asks you to trust the cask, run
`brew trust --cask bobuk-io/tap/hascs`, then repeat the install command.

The cask downloads the signed and notarized universal archive from
[HAScS releases](https://github.com/bobuk-io/HAScS/releases), verified with SHA-256.
HAScS starts in the menu bar; right-click the house icon and choose **Settings**
to connect Home Assistant. HAScS has no built-in updater. To update, quit HAScS,
run `brew upgrade --cask bobuk-io/tap/hascs`, then reopen it. The Keychain
connection and the scene order are kept.

If HAScS is already installed manually, use
`brew install --cask --adopt bobuk-io/tap/hascs` to adopt an identical copy.

To uninstall, quit HAScS, then run:

```sh
brew uninstall --cask bobuk-io/tap/hascs
```

Your data is kept. Add `--zap` only if you also want to delete the scene order
and a legacy `~/.config/HAScS/.env`. The Keychain item (service
`io.bobuk.HAScS.credentials.v1`) stays even with `--zap`: remove it in Keychain
Access, and revoke the token in Home Assistant.

## Groundwork

[Groundwork](https://bobuk.io/apps/groundwork/) is a checklist that makes a new Mac ready
for code ([source](https://github.com/bobuk-io/groundwork)).
Requires macOS 14 (Sonoma) or later, on Apple Silicon or Intel. Installs the app and the
`groundwork` command.

```sh
brew install --cask bobuk-io/tap/groundwork
open /Applications/Groundwork.app
```

If Homebrew asks you to trust the cask, run
`brew trust --cask bobuk-io/tap/groundwork`, then repeat the install command.

The cask downloads the signed and notarized universal archive from
[Groundwork releases](https://github.com/bobuk-io/groundwork/releases), verified with
SHA-256. Groundwork changes nothing until you press **Run**; `groundwork --check` prints
the report in the terminal and changes nothing. Keeping folders out of Spotlight needs
Full Disk Access for Groundwork. To update, quit Groundwork, run
`brew upgrade --cask bobuk-io/tap/groundwork`, then reopen it.

To uninstall, quit Groundwork, then run:

```sh
brew uninstall --cask bobuk-io/tap/groundwork
```

Nothing Groundwork changed on the Mac is undone, and its settings are kept. Add `--zap`
only if you also want to delete the settings in `~/.config/groundwork`.

## Ahti

[Ahti](https://bobuk.io/apps/ahti/) is a disk cleaner that knows what developers keep:
caches, toolchains and AI agents' files ([source](https://github.com/bobuk-io/ahti)).
Requires macOS 14 (Sonoma) or later, on Apple Silicon or Intel.

```sh
brew install --cask bobuk-io/tap/ahti
open /Applications/Ahti.app
```

If Homebrew asks you to trust the cask, run
`brew trust --cask bobuk-io/tap/ahti`, then repeat the install command.

The cask downloads the signed and notarized universal archive from
[Ahti releases](https://github.com/bobuk-io/ahti/releases), verified with SHA-256.
To see the whole home folder, Ahti needs **Full Disk Access** in System Settings; without
it Ahti says how many folders stayed closed. Ahti has no built-in updater. To update,
quit Ahti, run `brew upgrade --cask bobuk-io/tap/ahti`, then reopen it.

To uninstall, quit Ahti, then run:

```sh
brew uninstall --cask bobuk-io/tap/ahti
```

Your settings are kept. Add `--zap` only if you also want to delete them. The Jev key
(Keychain item `io.bobuk.ahti`) stays even with `--zap`: delete it in Ahti's Settings
before you uninstall, or in Keychain Access.

## Maintenance

Each app's release publishes its cask with `Scripts/publish.sh` after the GitHub release:
`Casks/ting.rb`, `Casks/splash-finish.rb`, `Casks/lowkey.rb`, `Casks/hascs.rb`,
`Casks/groundwork.rb` and `Casks/ahti.rb`. Retry only the cask with
`bash Scripts/release/homebrew.sh --publish` from the app's checkout.
No hosted CI is used.

`Casks/*.rb` is the list of available apps, and this file must match it. Check it with
Python 3.9 or later, without extra packages:

```sh
python3 scripts/check_catalog.py          # offline: this file against Casks/ and Formula/
python3 scripts/check_catalog.py --live   # also downloads every cask's archive and compares SHA-256
python3 -m unittest discover -s tests     # tests of the checker
```

The checker reads the definitions as text and never runs them. It accepts only the cask
and formula syntax it knows and fails on anything else, so a new stanza needs a change in
`scripts/check_catalog.py`. A cask with `disable!` or `deprecate!` counts as unavailable:
remove its section here. `--live` only reads public GitHub data; it installs nothing.

Cask definitions and this documentation are available under the
[0BSD license](LICENSE). Applications retain their own licenses.

## spruce

[spruce](https://github.com/bobuk/spruce-vcs) is a task-per-branch workflow on top of
git with a journal of every agent step. macOS and Linux, on arm64 or x86_64; it needs
git 2.38 or later.

```sh
brew install bobuk-io/tap/spruce
spruce --version
```

If Homebrew asks you to trust the formula, run
`brew trust --formula bobuk-io/tap/spruce`, then repeat the install command.

Installs the `spruce` binary from the
[release](https://github.com/bobuk/spruce-vcs/releases) archive for your platform,
verified with SHA-256, with bash, zsh and fish completions.
Update with `brew upgrade bobuk-io/tap/spruce`.

## lorebook

[lorebook](https://github.com/bobuk/lorebook) keeps a project's memory for coding
agents: decisions, area specs and lessons in the repository. macOS and Linux, on arm64
or x86_64.

```sh
brew install bobuk-io/tap/lorebook
lb --version
```

If Homebrew asks you to trust the formula, run
`brew trust --formula bobuk-io/tap/lorebook`, then repeat the install command.

Installs the `lb` binary from the [release](https://github.com/bobuk/lorebook/releases)
archive for your platform, verified with SHA-256. Update with
`brew upgrade bobuk-io/tap/lorebook`.
