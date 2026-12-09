"""Tests for argument parsing and pass-through to `dsh web`."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from dsh_desktop.cli import _effective_settings, _parse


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


if __name__ == "__main__":
    unittest.main()
