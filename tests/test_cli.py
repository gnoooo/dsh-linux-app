"""Tests for argument parsing and pass-through to `dsh web`."""

from __future__ import annotations

import contextlib
import io
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from dsh_desktop.cli import _diagnostics, _effective_settings, _parse
from dsh_desktop.config import Settings


class ForwardingTests(unittest.TestCase):
    """Unknown options must reach `dsh web`, so an embedding launcher can add
    launcher flags (e.g. ``--patch``) without this wrapper knowing them."""

    def test_known_options_are_consumed(self) -> None:
        args, forwarded = _parse(["--port", "8080", "--devtools"])
        self.assertEqual(args.port, 8080)
        self.assertTrue(args.devtools)
        self.assertEqual(forwarded, ())

    def test_unknown_option_is_forwarded(self) -> None:
        args, forwarded = _parse(["--patch", "/tmp/overlay.yml"])
        self.assertEqual(forwarded, ("--patch", "/tmp/overlay.yml"))

    def test_unknown_and_known_mix(self) -> None:
        args, forwarded = _parse(["--patch", "x.yml", "--port", "9"])
        self.assertEqual(args.port, 9)
        self.assertEqual(forwarded, ("--patch", "x.yml"))

    def test_double_dash_forwarding(self) -> None:
        args, forwarded = _parse(["--", "--patch", "x.yml"])
        self.assertEqual(forwarded, ("--patch", "x.yml"))

    def test_positional_after_double_dash(self) -> None:
        _, forwarded = _parse(["--port", "1", "--", "--host", "10.0.0.7"])
        self.assertEqual(forwarded, ("--host", "10.0.0.7"))

    def test_prefixes_of_own_options_are_forwarded(self) -> None:
        """A dsh flag that starts like one of ours must not be swallowed."""
        args, forwarded = _parse(["--dev", "--work", "/tmp", "--conf", "x.yml"])
        self.assertEqual(forwarded, ("--dev", "--work", "/tmp", "--conf", "x.yml"))
        self.assertIsNone(args.devtools)
        self.assertIsNone(args.workspace)
        self.assertIsNone(args.config)


class ExtraArgsTests(unittest.TestCase):
    def _settings(self, config: str, argv: list[str]):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.toml"
            path.write_text(config)
            args, forwarded = _parse(["--config", str(path), *argv])
            environ = {k: v for k, v in os.environ.items() if not k.startswith("DSH_DESKTOP_")}
            with mock.patch.dict(os.environ, environ, clear=True):
                return _effective_settings(args, forwarded)

    def test_forwarded_flags_are_added_after_config_args(self) -> None:
        settings = self._settings('args = ["--model", "x"]\n', ["--patch", "o.yml"])
        self.assertEqual(settings.extra_args, ("--model", "x", "--patch", "o.yml"))

    def test_config_args_kept_without_forwarded_flags(self) -> None:
        settings = self._settings('args = ["--model", "x"]\n', ["--port", "5"])
        self.assertEqual(settings.extra_args, ("--model", "x"))
        self.assertEqual(settings.port, 5)


def _exe(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


def _fake_node(path: Path, version: str, runs_scripts: bool) -> None:
    """A `node` that reports ``version`` and, if new enough, runs the dsh shim."""
    run = 'echo "dsh 9.9.9"' if runs_scripts else "exit 0"
    _exe(path, f'#!/bin/sh\nif [ "$1" = --version ]; then echo {version}; else {run}; fi\n')


class DiagnosticsTests(unittest.TestCase):
    def test_dsh_version_is_probed_with_the_backend_path(self) -> None:
        """An old system node must not hide the dsh version (the Fedora case)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            system_bin = root / "usr/bin"
            _fake_node(system_bin / "node", "v22.0.0", runs_scripts=False)
            for tool in ("sh", "env"):
                os.symlink(f"/usr/bin/{tool}", system_bin / tool)
            home = root / "home"
            _fake_node(home / ".nvm/versions/node/v24.9.0/bin/node", "v24.9.0", True)
            dsh = root / "opt/dsh"
            _exe(dsh, "#!/usr/bin/env node\n")
            environ = {"PATH": str(system_bin), "HOME": str(home)}
            # Importing GTK calls setlocale(); without these the rest of the
            # test run would fall back to ASCII.
            environ.update({k: v for k, v in os.environ.items() if k == "LANG" or k.startswith("LC_")})
            out = io.StringIO()
            with mock.patch.dict(os.environ, environ, clear=True), contextlib.redirect_stdout(out):
                _diagnostics(Settings(command=(str(dsh),), workspace=root))
            self.assertIn("dsh version  dsh 9.9.9", out.getvalue())


if __name__ == "__main__":
    unittest.main()
