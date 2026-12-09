# Architecture

<p align="center">
  <a href="../README.md">README</a> · <a href="INSTALL.md">Install</a> · <a href="USAGE.md">Usage</a> · <a href="CONFIGURATION.md">Configuration</a> · <a href="EMBEDDING.md">Embedding</a>
</p>
<p align="center">
  <strong>Architecture</strong> · <a href="TROUBLESHOOTING.md">Troubleshooting</a> · <a href="DEVELOPMENT.md">Development</a> · <a href="../CHANGELOG.md">Changelog</a>
</p>

## The contract with `dsh web`

`dsh web` prints the single line a wrapper needs:

```
dsh web: http://127.0.0.1:3080/?token=<one-time token>
```

It also supports `--port 0` (let the OS pick a free port) and `--no-open` (do
not launch a browser). So the wrapper runs

```bash
dsh web --no-open --port 0
```

reads that URL and loads it in a WebKitGTK view. Closing the window stops the
whole process group of the backend.

## Why GTK and WebKitGTK

| Approach | Cost | Verdict |
|---|---|---|
| **GTK 3 + WebKitGTK** (this app) | about 60 MB RSS, no bundled runtime | uses the WebKitGTK the distribution already ships and starts instantly |
| Electron | about 200 MB per app, its own Chromium | too heavy for a thin wrapper |
| Tauri (Rust) | about 5 MB binary | fine, but a large build for a wrapper this thin |
| `chromium --app=…` | close to nothing | no native window control, and Chromium must be installed |

The app has **no pip dependencies**. The only library it needs is PyGObject,
which comes from the distribution.

## Components

```
cli.py ── settings ──▶ app.py (Gtk.Application, single instance)
                          └── window.py (Gtk.Stack: loading | error | WebView)
                                └── server.py (DshServer)
                                      └── dsh web --no-open --port 0
                                            └── prints "dsh web: <url>"
```

| Module | Role |
|---|---|
| `cli.py` | argument parsing, `--check` diagnostics, pass-through to `dsh web` |
| `app.py` | `Gtk.Application`, single instance, signal handling |
| `window.py` | window, WebKit view, loading and error views, shortcuts |
| `server.py` | launcher resolution and backend supervision (no GTK) |
| `config.py` | `config.toml` and environment overrides |
| `distro.py` | distribution detection and package hints |
| `paths.py` | XDG directories |

`server.py` runs the child in its own process group, pumps stdout and stderr on
threads and matches the `dsh web: <url>` line. On shutdown it sends `SIGTERM`
to the group and escalates to `SIGKILL` if needed. It has no GTK imports and is
covered by headless tests.

## Choosing a Node.js

The `dsh` shim is a `#!/usr/bin/env node` script, so whatever `node` resolves
to decides whether DSH starts at all. Two situations break naive wrappers:

- A `.desktop` launch inherits a minimal `PATH`. A distribution Node, often
  older than 24.9 (Fedora ships 22.x for example), shadows the newer one your
  shell uses.
- Prepending the directory of the `dsh` shim looks helpful, but that directory
  may hold the old Node that installed it.

Under an unsupported Node, DSH **exits with status 0 and prints nothing**, which
looks like a hang. dsh-desktop therefore picks a Node by *version*. It keeps the
inherited `PATH` when that Node is new enough, otherwise it prepends a
version-manager Node that is, and it reports the exact version on failure.

## Why the token URL is the first navigation

DSH sets its session cookie with `SameSite=Strict` and answers the tokenised URL
with a redirect to the clean root. A navigation *started from* a local
`dsh-desktop://` page counts as cross-site, so WebKit would withhold that cookie
on the redirect and the GUI would show "authentication required".

That is why the token URL must be the **first** navigation of the WebView, and
why the loading and error screens are plain GTK widgets instead of local HTML
pages.
