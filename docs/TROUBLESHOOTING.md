# Troubleshooting

<p align="center">
  <a href="../README.md">README</a> · <a href="INSTALL.md">Install</a> · <a href="USAGE.md">Usage</a> · <a href="CONFIGURATION.md">Configuration</a> · <a href="EMBEDDING.md">Embedding</a>
</p>
<p align="center">
  <a href="ARCHITECTURE.md">Architecture</a> · <strong>Troubleshooting</strong> · <a href="DEVELOPMENT.md">Development</a> · <a href="../CHANGELOG.md">Changelog</a>
</p>

Start with these two in every case:

```bash
dsh-desktop --check
cat ~/.local/state/dsh-desktop/dsh-web.log
```

`--check` shows the toolkit, launcher and Node.js the app would use. The log
holds the backend output of the last launch.

## The window says the backend exited without reporting an address

This is almost always Node.js. Look at the `node` line of `dsh-desktop --check`.
DSH needs 24.9 or newer. Switch to a newer one with `nvm use 24`, or point
`command` in the [config file](CONFIGURATION.md) at a specific `dsh`.
[Architecture](ARCHITECTURE.md#choosing-a-nodejs) explains why an old Node makes
DSH exit silently.

## Nothing happens when clicking the menu entry

Run `dsh-desktop` from a terminal to see the error, then `dsh-desktop --check`.
The `.desktop` file points at an absolute path inside the `.venv` of the
repository. If the repository moved, run `./scripts/install.sh` again.

## The page is blank or shows "authentication required"

Reload with `F5`. If that does not help, press `Ctrl+Shift+R` to restart the
backend with a fresh token. The backend log is at
`~/.local/state/dsh-desktop/dsh-web.log`.

## The first launch is slow

`npx` is downloading the package. It is cached after that. Install DSH globally
to avoid `npx` entirely:

```bash
npm install -g @deepseek-ai/dsh
```

## `--check` says the bindings are missing

Install the packages it prints, or pick the line for your distribution in
[Install](INSTALL.md#system-bindings). If you use the per-user install, make
sure the venv was created by `./scripts/install.sh`. A venv without
`--system-site-packages` cannot import `gi`.
