<p align="center">
  <strong>README</strong> · <a href="docs/INSTALL.md">Install</a> · <a href="docs/USAGE.md">Usage</a> · <a href="docs/CONFIGURATION.md">Configuration</a> · <a href="docs/EMBEDDING.md">Embedding</a>
</p>
<p align="center">
  <a href="docs/ARCHITECTURE.md">Architecture</a> · <a href="docs/TROUBLESHOOTING.md">Troubleshooting</a> · <a href="docs/DEVELOPMENT.md">Development</a> · <a href="CHANGELOG.md">Changelog</a>
</p>

<h1 align="center">dsh-desktop</h1>

<p align="center"><em>DeepSeek Harness in a real Linux window, not a browser tab.</em></p>

<p align="center">
  <a href="https://github.com/gnoooo/dsh-linux-app/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/gnoooo/dsh-linux-app/ci.yml?branch=master&style=flat-square&label=CI"></a>
  <a href="https://github.com/gnoooo/dsh-linux-app/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/gnoooo/dsh-linux-app?style=flat-square"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?style=flat-square">
  <img alt="GTK 3 + WebKitGTK 4.1" src="https://img.shields.io/badge/GTK%203-WebKitGTK%204.1-4a86cf?style=flat-square">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-22c55e?style=flat-square"></a>
</p>

![DeepSeek Harness running in dsh-desktop](docs/screenshot.png)

`dsh web` from [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness)
already serves a complete GUI, but it lives in a browser tab. dsh-desktop gives
that same GUI its own application window, with an icon, a menu entry, a single
instance and a backend that starts and stops with the window. Nothing of the
DSH frontend is reimplemented. The app is a launcher plus a WebKitGTK view.

## Why dsh-desktop?

- **A native window**: its own icon, `.desktop` entry and taskbar presence, built on the GTK 3 and WebKitGTK your distribution already ships.
- **Lightweight**: around 60 MB of memory, no bundled browser runtime and no pip dependencies. PyGObject is the only library it needs.
- **Zero setup for the backend**: it runs `dsh web --no-open --port 0`, reads the one-time URL and loads it. Closing the window stops the whole backend process group.
- **Single instance**: launching it again brings the existing window forward instead of starting a second backend.
- **Finds the right Node.js**: DSH needs Node 24.9 or newer, and the app picks a suitable Node by version even from a menu launch with a minimal `PATH`.
- **Launcher friendly**: unknown flags go straight to `dsh web`, the environment is inherited and `--check` works as a preflight with clear exit codes.
- **Works on any distribution** that provides GTK 3 and WebKitGTK 4.1, with a per-user installer and a native Arch package.

## Quick start

```bash
# 1. Install the GTK and WebKit bindings (Fedora shown, other distros in docs/INSTALL.md)
sudo dnf install python3-gobject webkit2gtk4.1

# 2. Install dsh-desktop for your user
git clone https://github.com/gnoooo/dsh-linux-app && cd dsh-linux-app
./scripts/install.sh

# 3. Check that everything is in place
dsh-desktop --check

# 4. Launch it from your application menu, or from a terminal
dsh-desktop
```

"DeepSeek Harness" now appears in your application menu. DSH itself must be
reachable as `dsh` on `PATH`, or the app falls back to `npx -y @deepseek-ai/dsh`.

## Requirements

| Component | Version |
|---|---|
| Linux with GTK 3 and WebKitGTK 4.1 | any recent distribution |
| Python with PyGObject | 3.11 or newer |
| Node.js | 24.9 or newer (required by DSH) |
| DeepSeek Harness | `dsh` on `PATH`, or through `npx` |

See [Install](docs/INSTALL.md) for the package names on each distribution.

## Documentation

| Guide | Start here if… |
|---|---|
| [Install](docs/INSTALL.md) | you are setting up the bindings, the per-user install or the Arch package. |
| [Usage](docs/USAGE.md) | you want the command-line options, `--check` and the keyboard shortcuts. |
| [Configuration](docs/CONFIGURATION.md) | you want to change the launcher, port, workspace, zoom or file locations. |
| [Embedding](docs/EMBEDDING.md) | you are starting dsh-desktop from your own launcher or script. |
| [Architecture](docs/ARCHITECTURE.md) | you want to know how the backend is started and supervised. |
| [Troubleshooting](docs/TROUBLESHOOTING.md) | the window stays empty, the backend exits or the menu entry does nothing. |
| [Development](docs/DEVELOPMENT.md) | you are changing the code, running tests or cutting a release. |
| [Changelog](CHANGELOG.md) | you want to see what changed between versions. |

## How it fits together

```
cli.py ── settings ──▶ app.py (Gtk.Application, single instance)
                          └── window.py (Gtk.Stack: loading | error | WebView)
                                └── server.py (DshServer)
                                      └── dsh web --no-open --port 0
                                            └── prints "dsh web: <url>"
```

The app starts `dsh web` in its own process group, waits for the
`dsh web: <url>` line and loads that tokenised URL as the first navigation of
the WebView. Links in the chat open in your normal browser, so the window never
leaves the local GUI. Read [Architecture](docs/ARCHITECTURE.md) for the details.

## Keyboard shortcuts

| Keys | Action |
|---|---|
| `F5`, `Ctrl+R` | reload the interface |
| `Ctrl+Shift+R` | restart the backend |
| `F12`, `Ctrl+Shift+I` | developer tools |
| `F11` | fullscreen |
| `Ctrl+Shift+L` | copy the GUI URL |
| `Ctrl` `+` / `-` / `0` | zoom in, zoom out, reset zoom |
| `Ctrl+Q` | quit |

## Development

```bash
./manage.sh test    # headless unittest suite
./manage.sh check   # versions, lock file, packaging, syntax
```

The project manager, the source layout and the release process are described
in [Development](docs/DEVELOPMENT.md).

## License

MIT, see [LICENSE](LICENSE). The icon is derived from the DeepSeek Harness
favicon (MIT).

---

<p align="center"><sub>dsh-desktop: the DeepSeek Harness GUI, at home on your Linux desktop.</sub></p>
