"""Tests for the desktop entry written by scripts/install.sh.

The script is sourced, which only defines its helpers, so nothing is installed.
"""

from __future__ import annotations

import pathlib
import subprocess
import unittest

ROOT = pathlib.Path(__file__).parents[1]
INSTALL = ROOT / "scripts/install.sh"

_STRING_ESCAPES = {"s": " ", "n": "\n", "t": "\t", "r": "\r", "\\": "\\"}


def _unescape_string(value: str) -> str:
    """Desktop Entry spec: escapes of the string type, applied first."""
    out, chars = [], iter(value)
    for char in chars:
        if char == "\\":
            nxt = next(chars, "")
            out.append(_STRING_ESCAPES.get(nxt, "\\" + nxt))
        else:
            out.append(char)
    return "".join(out)


def _parse_exec(value: str) -> list[str]:
    """Desktop Entry spec: Exec quoting, applied after string unescaping."""
    args: list[str] = []
    current: list[str] = []
    quoted = False
    in_arg = False
    chars = iter(_unescape_string(value))
    for char in chars:
        if quoted:
            if char == "\\":
                current.append(next(chars))
            elif char == '"':
                quoted = False
            else:
                current.append(char)
        elif char == '"':
            quoted = in_arg = True
        elif char == " ":
            if in_arg:
                args.append("".join(current))
                current, in_arg = [], False
        else:
            current.append(char)
            in_arg = True
    if in_arg:
        args.append("".join(current))
    return [arg.replace("%%", "%") for arg in args]


def render(exec_path: str) -> str:
    result = subprocess.run(
        ["bash", "-c", 'source "$1" && render_desktop_entry "$2"', "_", str(INSTALL), exec_path],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    return result.stdout


def exec_line(entry: str) -> str:
    for line in entry.splitlines():
        if line.startswith("Exec="):
            return line[len("Exec="):]
    raise AssertionError("no Exec= line")


class DesktopEntryTests(unittest.TestCase):
    def test_plain_path_round_trips(self) -> None:
        path = "/home/you/dsh-linux-app/.venv/bin/dsh-desktop"
        self.assertEqual(_parse_exec(exec_line(render(path))), [path])

    def test_path_with_spaces_is_one_argument(self) -> None:
        path = "/home/you/My Projects/dsh linux app/.venv/bin/dsh-desktop"
        self.assertEqual(_parse_exec(exec_line(render(path))), [path])

    def test_reserved_characters_survive(self) -> None:
        path = '/tmp/a"b`c$d\\e%f&g|h/.venv/bin/dsh-desktop'
        self.assertEqual(_parse_exec(exec_line(render(path))), [path])

    def test_placeholders_are_all_replaced(self) -> None:
        entry = render("/opt/x/dsh-desktop")
        self.assertNotIn("@", entry.replace("@deepseek", ""))
        self.assertIn("Icon=org.deepseek.DshDesktop", entry)
        self.assertIn("StartupWMClass=org.deepseek.DshDesktop", entry)


if __name__ == "__main__":
    unittest.main()
