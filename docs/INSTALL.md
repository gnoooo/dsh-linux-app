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

The packages below pull in the GTK and WebKit bindings for you. DeepSeek
Harness and Node.js are installed separately, because distribution Node.js is
often older than 24.9:

```bash
npm install -g @deepseek-ai/dsh
```

## Packages (recommended)

Every [release](https://github.com/gnoooo/dsh-linux-app/releases/latest) ships
native packages built and tested by GitHub Actions. They install system-wide,
are updated and removed by your package manager, and need no checkout.

| Distribution | File | Install |
|---|---|---|
| Debian 12+, Ubuntu 24.04+ | `dsh-desktop_X.Y.Z-1_all.deb` | `sudo apt install ./dsh-desktop_X.Y.Z-1_all.deb` |
| Fedora | `dsh-desktop-X.Y.Z-1.noarch.rpm` | `sudo dnf install ./dsh-desktop-X.Y.Z-1.noarch.rpm` |
| Arch Linux and derivatives | `dsh-desktop-X.Y.Z-1-any.pkg.tar.zst` | `sudo pacman -U dsh-desktop-X.Y.Z-1-any.pkg.tar.zst` |

Use `apt install ./file.deb` rather than `dpkg -i`, so the dependencies are
installed too. Ubuntu 22.04 is not supported, since its Python is 3.10.

The release also carries the `PKGBUILD` used for the Arch package, with the
checksum of the source filled in. Building from it instead of installing the
prebuilt file works too:

```bash
mkdir dsh-desktop && cd dsh-desktop
curl -LO https://github.com/gnoooo/dsh-linux-app/releases/latest/download/PKGBUILD
makepkg -si
```

### Verify the download

Each release has a `SHA256SUMS` file and a
[build provenance attestation](https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations)
for every file. The attestation proves the file was built by this repository's
release workflow from the tagged commit, not uploaded by hand.

```bash
sha256sum --check --ignore-missing SHA256SUMS
gh attestation verify dsh-desktop_X.Y.Z-1_all.deb --repo gnoooo/dsh-linux-app
```

### Where the package puts things

| Path | Contents |
|---|---|
| `/usr/bin/dsh-desktop` | launcher, runs the system `python3` |
| `/usr/lib/dsh-desktop/` | the application code |
| `/usr/share/applications/org.deepseek.DshDesktop.desktop` | menu entry |
| `/usr/share/icons/hicolor/scalable/apps/org.deepseek.DshDesktop.svg` | icon |

The code sits in its own directory rather than in the Python `site-packages`,
so the same package keeps working when the distribution upgrades Python.

> [!NOTE]
> A per-user install from a checkout (below) puts a menu entry with the same
> name in `~/.local/share/applications`, which hides the system one. Run
> `./scripts/uninstall.sh` in the checkout before switching to the package.

## From source

The app needs exactly one thing from the distribution: a PyGObject that can load
`Gtk 3.0` and `WebKit2 4.1`. Availability is decided by importing those, never
by guessing package names, so the app works on any distribution that has them.
When they are missing, `dsh-desktop --check` prints the install command for
your distribution.

### System bindings

| Distribution | Install the bindings |
|---|---|
| Arch, Manjaro, EndeavourOS, CachyOS | `sudo pacman -S --needed python-gobject webkit2gtk-4.1` |
| Fedora | `sudo dnf install python3-gobject webkit2gtk4.1` |
| Debian, Ubuntu, Mint | `sudo apt install python3-gi gir1.2-webkit2-4.1` |
| openSUSE | `sudo zypper install python3-gobject typelib-1_0-WebKit2-4_1` |
| Void | `sudo xbps-install -S python3-gobject webkit2gtk41` |
| others | PyGObject plus the typelib that provides `WebKit2-4.1.typelib` |

### Per-user install (any distribution)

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

#### Why the venv is set up this way

- The venv uses the **system** interpreter, and `uv` is told never to download
  its own Python (`UV_PYTHON_DOWNLOADS=never`). A uv-managed CPython cannot see
  the PyGObject of the distribution.
- The venv is created with `--system-site-packages`, because PyGObject is a
  system package. `uv tool install .` would build an isolated environment that
  cannot import `gi`.
- A venv left over from another distribution (a different Python minor version)
  is recreated automatically, so moving a checkout between distributions is safe.

#### Uninstall

```bash
./scripts/uninstall.sh          # keeps your settings and session data
./scripts/uninstall.sh --purge  # also removes the WebKit profile, config and logs
```

### Building the packages yourself

The same command the release workflow runs builds all three packages in
Debian, Fedora and Arch containers (podman or docker) into `dist/packages`, and
`--test` installs each one in clean containers to check it:

```bash
./manage.sh package all --test
```

### Installing a specific release from source

The checkout works at any tag:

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
| Debian 12 and 13, Ubuntu 24.04, Fedora, Arch (containers) | every release: package install, `--version`, `--check` importing GTK and WebKit, desktop entry validation, lint, clean removal |

Arch ships the same WebKitGTK 2.54 series that the GUI was verified against on
Fedora. The Arch run happened in a container without X authorisation, so the
GUI itself was not rendered there.
