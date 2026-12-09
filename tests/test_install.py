"""Tests for the desktop entry and the system install tree.

scripts/install.sh is sourced, which only defines its helpers, and
packaging/stage.sh writes into a temporary directory, so nothing is installed.
"""

from __future__ import annotations

import os
import pathlib
import stat
import subprocess
import tempfile
import unittest
import zipfile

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


STAGE = ROOT / "packaging/stage.sh"


class StageTests(unittest.TestCase):
    """packaging/stage.sh lays out the tree every system package ships."""

    def _wheel(self, directory: pathlib.Path) -> pathlib.Path:
        wheel = directory / "dsh_desktop-1.2.3-py3-none-any.whl"
        with zipfile.ZipFile(wheel, "w") as archive:
            for source in sorted((ROOT / "src/dsh_desktop").glob("*.py")):
                archive.write(source, f"dsh_desktop/{source.name}")
            info = "dsh_desktop-1.2.3.dist-info"
            archive.writestr(f"{info}/METADATA", "Metadata-Version: 2.4\nName: dsh-desktop\nVersion: 1.2.3\n")
            archive.writestr(f"{info}/RECORD", "")
        return wheel

    def test_layout_and_launcher(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            dest = tmp_path / "root"
            subprocess.run(
                ["bash", str(STAGE), str(dest), str(self._wheel(tmp_path))],
                check=True, capture_output=True, timeout=60,
            )
            lib = dest / "usr/lib/dsh-desktop"
            self.assertTrue((lib / "dsh_desktop/cli.py").is_file())
            self.assertFalse((lib / "dsh_desktop-1.2.3.dist-info/RECORD").exists())
            launcher = dest / "usr/bin/dsh-desktop"
            self.assertEqual(stat.S_IMODE(launcher.stat().st_mode), 0o755)
            entry = dest / "usr/share/applications/org.deepseek.DshDesktop.desktop"
            self.assertIn('Exec="/usr/bin/dsh-desktop"', entry.read_text())
            self.assertTrue(
                (dest / "usr/share/icons/hicolor/scalable/apps/org.deepseek.DshDesktop.svg").is_file()
            )
            for path in dest.rglob("*"):
                mode = stat.S_IMODE(path.lstat().st_mode)
                if path.is_dir() or path == launcher:
                    self.assertEqual(mode, 0o755, path)
                else:
                    self.assertEqual(mode, 0o644, path)

            # Run the launcher against the staged tree instead of /usr/lib.
            local = tmp_path / "launcher"
            local.write_text(launcher.read_text().replace("/usr/lib/dsh-desktop", str(lib)))
            local.chmod(0o755)
            env = dict(os.environ, PYTHONPATH="/nonexistent")
            result = subprocess.run(
                [str(local), "--version"], capture_output=True, text=True, env=env, timeout=60
            )
            self.assertEqual(result.stdout.strip(), "dsh-desktop 1.2.3", result.stderr)
            self.assertEqual(list(lib.rglob("__pycache__")), [])

    def test_rejects_other_wheels(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            other = pathlib.Path(tmp) / "other-1.0-py3-none-any.whl"
            other.write_bytes(b"")
            result = subprocess.run(
                ["bash", str(STAGE), str(pathlib.Path(tmp) / "root"), str(other)],
                capture_output=True, text=True, timeout=60,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("not a dsh-desktop wheel", result.stderr)


if __name__ == "__main__":
    unittest.main()
