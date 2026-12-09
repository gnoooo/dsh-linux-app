# Embedding

<p align="center">
  <a href="../README.md">README</a> · <a href="INSTALL.md">Install</a> · <a href="USAGE.md">Usage</a> · <a href="CONFIGURATION.md">Configuration</a> · <strong>Embedding</strong>
</p>
<p align="center">
  <a href="ARCHITECTURE.md">Architecture</a> · <a href="TROUBLESHOOTING.md">Troubleshooting</a> · <a href="DEVELOPMENT.md">Development</a> · <a href="../CHANGELOG.md">Changelog</a>
</p>

dsh-desktop is a separate process, not a library. A launcher (dsh-romeo or
your own script) starts it, and it runs `dsh web` itself. Three things follow
from that.

- **The environment is inherited.** A launcher sets `ROMEO_LLM_KEY`,
  `OPENAI_BASE_URL`, `DSH_HOME` and so on, and the backend sees them. An overlay
  that reads its key with `apiKeyEnv: ROMEO_LLM_KEY` works unchanged.
- **Launcher flags are passed through.** Anything dsh-desktop does not
  recognise goes to `dsh web`, so `--patch overlay.yml` applies an extra overlay.
- **Authentication stays internal.** The app consumes the tokenised URL that
  `dsh web` prints. The launcher never has to open a browser or forward a URL.

## Starting it from a launcher

```bash
# what a launcher runs (the overlay is optional)
dsh-desktop --dsh /path/to/dsh --patch /path/to/overlay.yml
```

`--dsh` pins the exact `dsh` binary the launcher prepared, instead of relying on
`PATH` detection. The resulting backend command line is:

```
dsh web --patch /path/to/overlay.yml --no-open --port 0
```

> [!IMPORTANT]
> The order matters. `dsh web …` is rewritten to `dsh --profile web …`, and
> launcher options are only parsed up to the first option the launcher does not
> know. A launcher flag therefore has to come before `--no-open`. dsh-desktop
> inserts pass-through arguments at that position for you.

## Exit codes

| Exit | Meaning |
|---|---|
| `0` | the GUI ran and the window was closed normally, or `--check` found nothing wrong |
| `1` | `--check` found a missing requirement: bindings, launcher, supported Node.js or workspace |
| `2` | bad configuration or flags |
| `3` | the GUI could not start because the GTK 3 or WebKitGTK 4.1 bindings are missing |

## Preflight

`dsh-desktop --check` is a cheap preflight for a launcher's own `--doctor`, for
example before starting a tunnel. It prints the launcher it would use, the Node
version and the install command for missing bindings, and exits with `1` when a
required piece is absent. See [Usage](USAGE.md#diagnostics-with---check) for a
sample output.
