#!/usr/bin/env bash
# Lay out the system-wide install tree shared by the .deb, .rpm and Arch
# packages, from a built wheel.
#
#   packaging/stage.sh DESTDIR WHEEL
#
# The code goes to a private directory, /usr/lib/dsh-desktop, instead of the
# Python site-packages. Site-packages is versioned (python3.13, python3.14...)
# and its location differs per distribution, so a package built for one Python
# would break at the next interpreter upgrade. The app is pure Python with no
# pip dependencies, so one noarch tree works with any system Python 3.11+.
#
# The wheel is extracted as is: it already holds the package and its
# dist-info, so importlib.metadata reports the right version.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_ID="org.deepseek.DshDesktop"
LIBDIR="/usr/lib/dsh-desktop"

die() { printf 'stage: %s\n' "$*" >&2; exit 1; }

[ $# -eq 2 ] || die "usage: $0 DESTDIR WHEEL"
DESTDIR=$1
WHEEL=$2
[ -f "$WHEEL" ] || die "wheel not found: $WHEEL"
case "$(basename "$WHEEL")" in
    dsh_desktop-*-py3-none-any.whl) ;;
    *) die "not a dsh-desktop wheel: $WHEEL" ;;
esac

# shellcheck source=../scripts/install.sh
source "$ROOT/scripts/install.sh"   # only defines render_desktop_entry

install -d -m755 "$DESTDIR/usr/bin" "$DESTDIR$LIBDIR"
python3 -I -m zipfile -e "$WHEEL" "$DESTDIR$LIBDIR"
# The wheel's RECORD lists paths relative to site-packages, and no tool will
# ever uninstall this copy with pip, so it would only mislead.
rm -f "$DESTDIR$LIBDIR"/dsh_desktop-*.dist-info/RECORD
find "$DESTDIR$LIBDIR" -type d -exec chmod 755 {} +
find "$DESTDIR$LIBDIR" -type f -exec chmod 644 {} +

# -I: ignore PYTHONPATH and the user site, so only the system PyGObject is
#     seen and nothing in the environment can change what gets imported.
# -B: never write __pycache__ under /usr, even when run as root.
cat > "$DESTDIR/usr/bin/dsh-desktop" <<EOF
#!/bin/sh
exec /usr/bin/python3 -I -B -c 'import sys
sys.path.insert(0, "$LIBDIR")
sys.argv[0] = "dsh-desktop"
from dsh_desktop.cli import main
raise SystemExit(main())' "\$@"
EOF
chmod 755 "$DESTDIR/usr/bin/dsh-desktop"

install -Dm644 "$ROOT/src/dsh_desktop/icon.svg" \
    "$DESTDIR/usr/share/icons/hicolor/scalable/apps/$APP_ID.svg"
install -d -m755 "$DESTDIR/usr/share/applications"
render_desktop_entry /usr/bin/dsh-desktop > "$DESTDIR/usr/share/applications/$APP_ID.desktop"
chmod 644 "$DESTDIR/usr/share/applications/$APP_ID.desktop"

install -Dm644 "$ROOT/README.md" "$DESTDIR/usr/share/doc/dsh-desktop/README.md"
install -Dm644 "$ROOT/CHANGELOG.md" "$DESTDIR/usr/share/doc/dsh-desktop/CHANGELOG.md"
install -Dm644 "$ROOT/LICENSE" "$DESTDIR/usr/share/licenses/dsh-desktop/LICENSE"
