# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.0] - 2026-12-10

### Added

- `.deb`, `.rpm` and Arch packages, built with each distribution's own tools
  in containers (`./manage.sh package`) and install-tested on Debian 12 and 13,
  Ubuntu 24.04, Fedora and Arch in CI. The code is installed to
  `/usr/lib/dsh-desktop`, so the packages keep working across Python upgrades.
- A release workflow: a `vX.Y.Z` tag drafts a GitHub release with the packages,
  a ready-to-use `PKGBUILD`, `SHA256SUMS` and build provenance attestations.

### Changed

- The Arch `PKGBUILD` builds from the sdist attached to the release instead of
  the local checkout.
- Options passed through to `dsh web` on the command line are now added after
  `args` from `config.toml` instead of replacing them.
- The backend log is created owner-only (0600) and the GUI token is masked in it.

### Fixed

- Closing the window now stops every process of the backend group, including
  ones the agent started that outlived the `dsh` process.
- Options that merely start like a dsh-desktop option (`--dev`, `--conf`,
  `--work`) are forwarded to `dsh web` instead of being taken as abbreviations.
- Starting and restarting the backend no longer freezes the window: Node.js
  probes and the shutdown grace period run off the GTK main thread.
- The installed desktop entry quotes its `Exec` path, so a checkout under a
  directory with spaces gets a working menu entry.
- `--check` reports the dsh version using the same `PATH` as a real launch.
- On X11 the window's `WM_CLASS` matches the desktop entry, so the taskbar shows
  the right icon.

## [0.1.0] - 2026-11-14

### Added

- Native GTK 3 / WebKitGTK 4.1 window for the `dsh web` GUI, with an
  application icon, desktop entry, and keyboard shortcuts. No browser runtime is
  bundled, the distribution's WebKitGTK is used.
- Backend supervision: `dsh web --no-open --port 0` runs in its own process
  group, its tokenised `dsh web: <url>` line is read and loaded as the first
  WebView navigation, and the group is stopped with `SIGTERM`/`SIGKILL` when the
  window closes.
- Distro-aware diagnostics (`--check`) and install hints for Fedora,
  Debian/Ubuntu, Arch, openSUSE, and Void, including the correct package names
  for each.
- Configuration precedence: built-in defaults, then
  `~/.config/dsh-desktop/config.toml`, then `DSH_DESKTOP_*` environment
  variables, then command-line flags.
- Pass-through launcher flags: unknown options are forwarded to `dsh web` ahead
  of the wrapper's own `--no-open`/`--port` flags, so overlays such as
  `--patch overlay.yml` work.
- Single-instance `Gtk.Application`: launching the app again activates the
  existing window instead of starting a second backend.
- Per-user installer and uninstaller (`scripts/install.sh`,
  `scripts/uninstall.sh`) plus an Arch `PKGBUILD` and `.SRCINFO` for a native
  system package.
- Headless `unittest` suite for the GTK-free modules (`cli`, `config`,
  `distro`, `server`) plus `manage.sh` smoke tests.
- GitHub Actions CI: `uv lock --check`, the headless suite on Python 3.11 and
  3.13, `./manage.sh check`, and sdist/wheel artifacts.

### Changed

- Version handling is centralized in `manage.sh`: `bump` keeps
  `pyproject.toml`, `uv.lock`, `packaging/arch/PKGBUILD`, and
  `packaging/arch/.SRCINFO` in sync, and `check` fails when they disagree.

### Fixed

- Test isolation for system-wide `dsh` installs: tests can disable the
  conventional `/usr/local/bin` and `/usr/bin` candidate paths, so a host
  `dsh` no longer changes launcher-resolution results.
- `--check` now exits `1` when Node.js is absent or older than 24.9, or when the
  configured workspace directory does not exist, matching its documented role
  as a preflight check.
- The Arch PKGBUILD invokes `python3`, so a stray `python` earlier on `PATH`
  cannot break `makepkg`.

[Unreleased]: https://github.com/gnoooo/dsh-linux-app/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/gnoooo/dsh-linux-app/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/gnoooo/dsh-linux-app/releases/tag/v0.1.0
