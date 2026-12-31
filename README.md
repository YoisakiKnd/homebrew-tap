# Yoisaki Homebrew tap

This tap distributes prebuilt releases of [Teleaf](https://github.com/YoisakiKnd/teleaf), [NakuruMusic](https://github.com/YoisakiKnd/NakuruMusic), [NotionQuill](https://github.com/YoisakiKnd/NotionQuill), [congminal](https://github.com/YoisakiKnd/congminal), and [DMMGameBrowser](https://github.com/YoisakiKnd/DMMGameBrowser).

## Teleaf (`teleaf` & `teleaf-tui`) · macOS / Linux

Starting with `v0.5.0`, [Teleaf](https://github.com/YoisakiKnd/teleaf) is published in this tap as two separate packages sharing the same local account directory (`tg-tui`):

- **`teleaf`** (`Casks/teleaf.rb` on macOS, `Formula/teleaf.rb` on macOS / Linux): Native desktop GUI client (`Teleaf.app` / `teleaf`), with high-DPI rendering, built-in animated sticker decoders (GIF / APNG / WebP / TGS / WebM), continuous audio playback bar, profile/group management, folder rule editor, privacy & security center, local PBKDF2 passcode lock, and up to 4 hot-switched accounts.
- **`teleaf-tui`** (`Formula/teleaf-tui.rb` on macOS / Linux): Standalone terminal TUI client (`teleaf-tui`), zero GUI dependencies, designed for SSH, `tmux`, and keyboard-driven terminal workflows with Kitty / iTerm2 / Sixel / halfblock inline media.

```sh
brew tap YoisakiKnd/tap

# macOS native desktop app bundle (/Applications/Teleaf.app + teleaf command)
brew install --cask YoisakiKnd/tap/teleaf
# Or install the desktop formula (macOS / Linux; Linux requires system GTK 4.14+, e.g. libgtk-4-1)
brew install --formula YoisakiKnd/tap/teleaf
teleaf --check

# Standalone terminal TUI client (macOS / Linux, no GUI dependencies)
brew install YoisakiKnd/tap/teleaf-tui
teleaf-tui --check
```

Supports macOS 15+ and Ubuntu 24.04-compatible Linux, on ARM64 and x64. Packages include TDLib and third-party licenses; Teleaf uses MIT. No Rust toolchain or separate TDLib installation is needed.

`Formula/teleaf.rb`, `Casks/teleaf.rb`, and `Formula/teleaf-tui.rb` are synced from the latest stable upstream Release after checking all archive URLs, `SHA256SUMS`, and GitHub asset digests. The **Sync Teleaf release** workflow runs hourly and can also be run manually; no personal access token is required. Updated packages are tested with Homebrew on all four platforms. Failed verification leaves the previous formulae and cask intact.

Existing users of the old `YoisakiKnd/teleaf` tap should run `brew update` to apply its tap migration, then `brew upgrade YoisakiKnd/tap/teleaf` (or install `YoisakiKnd/tap/teleaf-tui` for the standalone terminal edition). The new tap must remain installed for future updates.

## NakuruMusic · macOS

NakuruMusic is a YouTube Music terminal client. The built-in audio player is enabled by default, so mpv is not required.

```sh
brew tap YoisakiKnd/tap
brew install nakuru-music
nakuru-music
```

Press `,` in the app to open Settings and switch to mpv if it is installed. The Formula installs the prebuilt release binary for Apple Silicon or Intel and verifies its SHA-256 checksum.

## NotionQuill · macOS

[NotionQuill](https://github.com/YoisakiKnd/NotionQuill) (轻羽) is a thin shell around Notion's own web app: the window is ours, the page inside is Notion's, so every feature is present because none of them are reimplemented. What is left out is the outer layer — no bundled browser engine, no Node, no updater. It ships as a universal `.dmg`, so one download covers Apple Silicon and Intel.

```sh
brew tap YoisakiKnd/tap
brew install --cask YoisakiKnd/tap/notionquill
```

Unlike Teleaf and NakuruMusic this one is a **cask**, not a formula: the app is a GUI bundle that comes out of a `.dmg` and goes into `/Applications`. It is unsigned and not notarised — Homebrew does not sign it for you — so the first launch is blocked by Gatekeeper: right-click the icon and choose **Open**, or allow it in System Settings → Privacy & Security.

The cask is not synced automatically yet. When NotionQuill publishes a release, `version`, `url` and `sha256` in `Casks/notionquill.rb` are updated from that release's `SHA256SUMS`. The **Test NotionQuill cask** workflow installs the cask on macOS whenever that file changes.

## congminal · macOS

A native terminal emulator with tabs, split panes, SSH/SFTP, Git, monitoring, and notifications.

```sh
brew tap YoisakiKnd/tap
brew install --cask YoisakiKnd/tap/congminal
congminal --version
```

The universal app supports Apple Silicon and Intel on macOS 11+. The cask installs `congminal.app` and a `congminal` command, and retains the SFTP authentication helper inside the app. It installs the verified upstream release directly, without a Rust toolchain or extra runtime packages. SSH uses your system client; SFTP requires OpenSSH 8.7+ with askpass support. The app is ad-hoc signed but not notarized; if macOS blocks the first launch, allow it in System Settings → Privacy & Security.

`brew upgrade --cask congminal` applies published cask updates. The **Sync congminal release** workflow checks the latest stable GitHub Release hourly and can also be run manually; no personal access token is required. It updates only the cask `version` and `sha256`, after the release's `.zip.sha256` file and the GitHub asset digest agree. Prereleases, older versions and a changed checksum for an already published version are rejected and leave the previous cask intact. After an update it starts the **Test congminal cask** workflow, which installs the cask on Apple Silicon and Intel, verifies both binaries, the CLI link, bundle version and licenses, and tests uninstall. First launch of this non-notarized app requires macOS approval; CI does not bypass Gatekeeper.

## DMMGameBrowser · macOS

[DMMGameBrowser](https://github.com/YoisakiKnd/DMMGameBrowser) is a low-memory, multi-tab desktop browser for DMM & FANZA web games powered by C++20 and CEF 158 (with H.264/AAC codecs, Arc-style single sidebar, universal game-only stripping, built-in split proxy, and E2E encrypted cookie sync).

```sh
brew tap YoisakiKnd/tap
brew install --cask --no-quarantine YoisakiKnd/tap/dmmgamebrowser
```

Installs native `DMMGameBrowser.app` into `/Applications` and exposes the `dmmgamebrowser` CLI command. User data is stored in `~/Library/Application Support/DMMGameBrowser` so `brew upgrade --cask dmmgamebrowser` preserves all games, cookies, and IndexedDB caches.
