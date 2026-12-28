# bobuk-io Homebrew tap

Official Homebrew casks for bobuk-io macOS apps, and formulae for the
command-line tools spruce and lorebook (macOS and Linux).

## Ting

Requires macOS 14 or later, on Apple Silicon or Intel.

```sh
brew install --cask bobuk-io/tap/ting
open /Applications/Ting.app
```

If Homebrew asks you to trust the cask, run
`brew trust --cask bobuk-io/tap/ting`, then repeat the install command.

The cask downloads the signed and notarized universal archive from
[Ting releases](https://github.com/bobuk-io/ting/releases), verified with SHA-256.
Ting also supports built-in Sparkle updates. To update with Homebrew instead,
quit Ting, run `brew upgrade --cask --greedy bobuk-io/tap/ting`, then reopen it.

If Ting is already installed manually, keep using its built-in updates or use
`brew install --cask --adopt bobuk-io/tap/ting` to adopt an identical copy.
Homebrew will refuse to adopt a different version. Do not use `--force`.

## Uninstall

Turn off Ting's launch-at-login setting and quit it, then run:

```sh
brew uninstall --cask bobuk-io/tap/ting
```

Your data is kept. Add `--zap` only if you also want to delete settings,
bindings, micro-apps, their approvals and remembered values, and usage history.

## Splash Finish

Requires macOS 14 or later, on Apple Silicon or Intel. Installs the app and the
`splash-finish` CLI from the signed, notarized universal release.

```sh
brew install --cask bobuk-io/tap/splash-finish
open "/Applications/Splash Finish.app"
splash-finish install-skills
```

If Homebrew asks for trust, run `brew trust --cask bobuk-io/tap/splash-finish`
and repeat the install. The app offers **Update Splash Finish via Homebrew…**;
Sparkle is disabled for Homebrew copies. You can also quit the app and run
`brew upgrade --cask --greedy bobuk-io/tap/splash-finish`, then reopen it.

Before uninstalling, disable **Start at Login**, run `splash-finish uninstall-skills`,
and quit the app. Then run `brew uninstall --cask bobuk-io/tap/splash-finish`.
The inbox and preferences remain unless you explicitly add `--zap`; agent
configuration backups are retained. See the [installation guide](https://bobuk.io/apps/splash-finish/support/)
for switching from the standalone installer while keeping your inbox.

## lowkey

Requires macOS 14 or later, on Apple Silicon or Intel. Installs the app and the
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

Requires macOS 14 or later, on Apple Silicon or Intel, and a Home Assistant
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

## Maintenance

Ting's `Scripts/publish.sh` updates `Casks/ting.rb` after publishing a release.
Retry with `bash Scripts/update_homebrew.sh --publish` from the Ting checkout.
Splash Finish uses the same commands in its checkout to publish or retry
`Casks/splash-finish.rb` after a release.
lowkey and HAScS publish `Casks/lowkey.rb` and `Casks/hascs.rb` with their release
(`Scripts/publish.sh`); retry with `bash Scripts/release/homebrew.sh --publish` from
the app's checkout.
No hosted CI is used.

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
