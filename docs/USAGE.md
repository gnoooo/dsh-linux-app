# Usage

<p align="center">
  <a href="../README.md">README</a> · <a href="INSTALL.md">Install</a> · <strong>Usage</strong> · <a href="CONFIGURATION.md">Configuration</a> · <a href="EMBEDDING.md">Embedding</a>
</p>
<p align="center">
  <a href="ARCHITECTURE.md">Architecture</a> · <a href="TROUBLESHOOTING.md">Troubleshooting</a> · <a href="DEVELOPMENT.md">Development</a> · <a href="../CHANGELOG.md">Changelog</a>
</p>

## Launching

Open "DeepSeek Harness" from your application menu, or run:

```bash
dsh-desktop
```

The window shows a loading screen while `dsh web` starts, then the DSH GUI.
Launching the app a second time brings the existing window forward. Closing the
window stops the backend.

## Command-line options

| Option | What it does |
|---|---|
| `--dsh COMMAND` | launcher for dsh, for example `'npx -y @deepseek-ai/dsh'` or `/path/to/dsh` (default: auto-detect) |
| `--host ADDR` | bind address for the backend |
| `--port PORT` | backend port (default: `0`, the OS picks a free one) |
| `--workspace DIR` | working directory for the backend (default: your home directory) |
| `--startup-timeout SECONDS` | warn that startup is slow after this long (default: `180`) |
| `--zoom FACTOR` | initial zoom factor (default: `1.0`) |
| `--devtools` | enable the WebKit developer extras up front (`F12` works anyway) |
| `--config FILE` | read settings from `FILE` instead of `~/.config/dsh-desktop/config.toml` |
| `--check` | print diagnostics and exit |
| `--version`, `-V` | print the version |

Any option dsh-desktop does not recognise is passed to `dsh web`, so an overlay
or a newer dsh flag works without the wrapper knowing about it:

```bash
dsh-desktop --patch ./extra.yml
```

Command-line flags override the environment and the config file. See
[Configuration](CONFIGURATION.md) for the full precedence.

## Diagnostics with `--check`

`--check` prints what the app would use, without opening a window:

```console
$ dsh-desktop --check
dsh-desktop 0.1.0
python       3.14.10  (/home/you/code/dsh-linux-app/.venv/bin/python)
distro       Arch Linux
gtk          3.24.52
webkitgtk    2.54.2
config       /home/you/.config/dsh-desktop/config.toml (absent)
data         /home/you/.local/share/dsh-desktop
cache        /home/you/.cache/dsh-desktop
state        /home/you/.local/state/dsh-desktop
log          /home/you/.local/state/dsh-desktop/dsh-web.log
launcher     /home/you/.nvm/versions/node/v24.22.2/bin/dsh
origin       PATH
bin dir      /home/you/.nvm/versions/node/v24.22.2/bin
node         v24.22.2
dsh version  0.2.2-rc.3
workspace    /home/you (ok)
port         0 (OS-assigned)
backend      auto-detect
```

When the bindings are missing, it also prints the install command for your
distribution. It exits with `1` when a required piece is absent: the bindings,
the launcher, a supported Node.js or the workspace directory. The full list of
exit codes is in [Embedding](EMBEDDING.md#exit-codes).

## Keyboard shortcuts

| Keys | Action |
|---|---|
| `F5`, `Ctrl+R` | reload the interface |
| `Ctrl+Shift+R` | restart the backend with a fresh token |
| `F12`, `Ctrl+Shift+I` | developer tools |
| `F11` | fullscreen |
| `Ctrl+Shift+L` | copy the GUI URL |
| `Ctrl` `+` / `-` / `0` | zoom in, zoom out, reset zoom |
| `Ctrl+Q` | quit |

Links in the chat open in your normal browser. The app window never navigates
away from the local GUI.
