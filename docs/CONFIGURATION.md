# Configuration

<p align="center">
  <a href="../README.md">README</a> · <a href="INSTALL.md">Install</a> · <a href="USAGE.md">Usage</a> · <strong>Configuration</strong> · <a href="EMBEDDING.md">Embedding</a>
</p>
<p align="center">
  <a href="ARCHITECTURE.md">Architecture</a> · <a href="TROUBLESHOOTING.md">Troubleshooting</a> · <a href="DEVELOPMENT.md">Development</a> · <a href="../CHANGELOG.md">Changelog</a>
</p>

## Precedence

Settings are resolved in this order, each level overriding the previous one:

1. built-in defaults
2. `~/.config/dsh-desktop/config.toml`
3. `DSH_DESKTOP_*` environment variables
4. command-line flags

## Config file

`~/.config/dsh-desktop/config.toml`. Every key is optional.

```toml
# How to start DSH. Omit to auto-detect.
command = ["npx", "-y", "@deepseek-ai/dsh"]

# Extra arguments for `dsh web`. Options given to dsh-desktop that it does
# not know itself are added after these.
args = []

# 0 lets the OS pick a free port.
port = 0
# host = "127.0.0.1"

# Working directory for the backend (the agent's default workspace).
workspace = "~/code"

# Warn that startup is slow after this many seconds.
startup_timeout = 180

# Enable WebKit developer extras up front (F12 always works).
devtools = false

# Initial zoom factor.
zoom = 1.0
```

## Environment variables

| Variable | Matches |
|---|---|
| `DSH_DESKTOP_COMMAND` | `command` |
| `DSH_DESKTOP_ARGS` | `args` |
| `DSH_DESKTOP_PORT` | `port` |
| `DSH_DESKTOP_HOST` | `host` |
| `DSH_DESKTOP_WORKSPACE` | `workspace` |
| `DSH_DESKTOP_STARTUP_TIMEOUT` | `startup_timeout` |
| `DSH_DESKTOP_DEVTOOLS` | `devtools` |
| `DSH_DESKTOP_ZOOM` | `zoom` |
| `DSH_DESKTOP_CONFIG` | path of the config file itself |

## Launcher detection

When `command` is not set, the launcher is chosen in this order:

1. `command` in `config.toml`, or `--dsh`
2. `dsh` on `PATH`
3. a Node version-manager install (`~/.nvm`, `fnm`, `volta`) or `~/.local/bin`
4. a system-wide install (`/usr/local/bin/dsh`, `/usr/bin/dsh`)
5. `npx -y @deepseek-ai/dsh`

`dsh-desktop --check` shows which one was picked and why, on its `launcher` and
`origin` lines.

## Files and directories

| Path | Contents |
|---|---|
| `~/.config/dsh-desktop/config.toml` | settings |
| `~/.local/share/dsh-desktop` | WebKit profile and cookies |
| `~/.cache/dsh-desktop` | WebKit cache |
| `~/.local/state/dsh-desktop/dsh-web.log` | backend output, rewritten at each launch |

These follow the XDG base directory variables when they are set.
`./scripts/uninstall.sh --purge` removes all of them.
