# Install

<p align="center">
  <a href="../README.md">README</a> · <strong>Install</strong> · <a href="USAGE.md">Usage</a> · <a href="CONFIGURATION.md">Configuration</a> · <a href="EMBEDDING.md">Embedding</a>
</p>
<p align="center">
  <a href="ARCHITECTURE.md">Architecture</a> · <a href="TROUBLESHOOTING.md">Troubleshooting</a> · <a href="DEVELOPMENT.md">Development</a> · <a href="../CHANGELOG.md">Changelog</a>
</p>

## Requirements

- **Linux** with GTK 3 and WebKitGTK 4.1
- **Python 3.11+** with PyGObject
- **Node.js 24.9+**, which is the `engines` requirement of DSH
- **DeepSeek Harness**, reachable as `dsh` on `PATH` or through `npx`

The app needs exactly one thing from the distribution: a PyGObject that can load
`Gtk 3.0` and `WebKit2 4.1`. Availability is decided by importing those, never
by guessing package names, so the app works on any distribution that has them.
When they are missing, `dsh-desktop --check` prints the install command for
your distribution.

## System bindings

| Distribution | Install the bindings |
|---|---|
| Arch, Manjaro, EndeavourOS, CachyOS | `sudo pacman -S --needed python-gobject webkit2gtk-4.1` |
| Fedora | `sudo dnf install python3-gobject webkit2gtk4.1` |
| Debian, Ubuntu, Mint | `sudo apt install python3-gi gir1.2-webkit2-4.1` |
| openSUSE | `sudo zypper install python3-gobject typelib-1_0-WebKit2-4_1` |
| Void | `sudo xbps-install -S python3-gobject webkit2gtk41` |
| others | PyGObject plus the typelib that provides `WebKit2-4.1.typelib` |

## Per-user install (any distribution)

```bash
git clone https://github.com/gnoooo/dsh-linux-app && cd dsh-linux-app
./scripts/install.sh
```

The script:

1. checks that the GTK and WebKit bindings import,
2. creates `.venv` with `--system-site-packages` and installs the package into it,
3. links `~/.local/bin/dsh-desktop`,
4. writes an icon and a `.desktop` entry under `~/.local/share`.

"DeepSeek Harness" then appears in your application menu and `dsh-desktop` is
on your `PATH`. The installer tells you if `~/.local/bin` is not on `PATH` yet.
You can also run the app straight from the checkout:

```bash
.venv/bin/dsh-desktop
```

### Why the venv is set up this way

- The venv uses the **system** interpreter, and `uv` is told never to download
  its own Python (`UV_PYTHON_DOWNLOADS=never`). A uv-managed CPython cannot see
  the PyGObject of the distribution.
- The venv is created with `--system-site-packages`, because PyGObject is a
  system package. `uv tool install .` would build an isolated environment that
  cannot import `gi`.
- A venv left over from another distribution (a different Python minor version)
  is recreated automatically, so moving a checkout between distributions is safe.

### Uninstall

```bash
./scripts/uninstall.sh          # keeps your settings and session data
./scripts/uninstall.sh --purge  # also removes the WebKit profile, config and logs
```

## Arch Linux package

`packaging/arch/PKGBUILD` builds a native pacman package. It installs
`/usr/bin/dsh-desktop`, the icon and the desktop entry system-wide, and declares
`python-gobject` and `webkit2gtk-4.1` as dependencies.

```bash
cd packaging/arch
makepkg -si
```

`/usr/bin/dsh-desktop` then runs on the system Python. The code is the same as
the per-user install, only the interpreter and the install prefix differ.

> [!NOTE]
> The PKGBUILD builds from the checkout it lives in and is not ready for the AUR
> as it stands. Before submitting it, switch `source=` and `sha256sums=` to a
> release tarball and regenerate `.SRCINFO`, so the package builds from a tagged
> release instead of a local working tree.

## Installing a specific release

Tagged versions are published on the
[releases page](https://github.com/gnoooo/dsh-linux-app/releases). The checkout
works at any tag:

```bash
git clone https://github.com/gnoooo/dsh-linux-app && cd dsh-linux-app
git checkout v0.1.0
./scripts/install.sh
```

## Tested platforms

| Platform | What was verified |
|---|---|
| Fedora 43, KDE on Wayland | full GUI against a live `dsh web`, installer, `.desktop` entry |
| Arch Linux (rolling, Python 3.14) | package names, `install.sh`, the full unittest suite, `makepkg` build, installed `/usr/bin/dsh-desktop` |

Arch ships the same WebKitGTK 2.54 series that the GUI was verified against on
Fedora. The Arch run happened in a container without X authorisation, so the
GUI itself was not rendered there.
