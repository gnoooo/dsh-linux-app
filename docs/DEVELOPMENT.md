# Development

<p align="center">
  <a href="../README.md">README</a> · <a href="INSTALL.md">Install</a> · <a href="USAGE.md">Usage</a> · <a href="CONFIGURATION.md">Configuration</a> · <a href="EMBEDDING.md">Embedding</a>
</p>
<p align="center">
  <a href="ARCHITECTURE.md">Architecture</a> · <a href="TROUBLESHOOTING.md">Troubleshooting</a> · <strong>Development</strong> · <a href="../CHANGELOG.md">Changelog</a>
</p>

## Project manager

`./manage.sh` wraps the everyday tasks:

```bash
./manage.sh help       # list the commands
./manage.sh info       # version, runtime (GTK, WebKit, dsh), lock and git state
./manage.sh check      # versions, uv.lock, packaging/arch, compileall, shell syntax
./manage.sh test       # unittest suite
./manage.sh bump patch # pyproject, uv.lock, PKGBUILD and .SRCINFO, with rollback
./manage.sh build      # sdist and wheel into dist/
./manage.sh clean all  # caches, dist, makepkg artifacts (try --dry-run first)
./manage.sh codes      # exit codes of manage.sh
```

`bump` keeps the four version sources in step (`pyproject.toml`, `uv.lock`,
`packaging/arch/PKGBUILD` and `packaging/arch/.SRCINFO`) and restores all of
them if any step fails. `check` fails when they disagree, so a release cannot
ship a package with a stale `pkgver`.

## Without the script

```bash
uv venv --system-site-packages      # once, PyGObject lives in the system Python
uv pip install -e .

PYTHONPATH=src python3 -m unittest discover -s tests -v
.venv/bin/dsh-desktop --check
```

## Source layout

```
manage.sh         project manager (info, bump, check, test, build, clean)
src/dsh_desktop/
  cli.py          argument parsing, --check diagnostics, pass-through to dsh web
  app.py          Gtk.Application, single instance, signal handling
  window.py       window, WebKit view, loading and error views, shortcuts
  server.py       launcher resolution and backend supervision (no GTK)
  config.py       config.toml and environment overrides
  distro.py       distribution detection and package hints
  paths.py        XDG directories
tests/            headless tests for the GTK-free modules
dev/              git hooks and release version checks
packaging/arch/   PKGBUILD and .SRCINFO
scripts/          per-user installer and uninstaller
```

The tests cover the modules that do not import GTK, so they run on a headless
machine.

## Continuous integration

GitHub Actions runs on every push to `master`, on every pull request and on
manual dispatch. The workflow:

- runs `uv lock --check`,
- runs the unittest suite on Python 3.11 and 3.13,
- runs `./manage.sh check`,
- builds the sdist and the wheel in a separate job and uploads them as artifacts.

See [`.github/workflows/ci.yml`](../.github/workflows/ci.yml).

## Releasing

1. Bump the version with `./manage.sh bump patch` (or `minor`, `major`).
2. Move the `Unreleased` entries of [CHANGELOG.md](../CHANGELOG.md) under the new version.
3. Commit, tag `vX.Y.Z` and run `./manage.sh check --tag vX.Y.Z`.
4. Push the commit and the tag, then publish the release on GitHub.
