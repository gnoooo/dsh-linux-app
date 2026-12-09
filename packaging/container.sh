#!/usr/bin/env bash
# Build or install-test one system package inside a distribution container.
# ./manage.sh package and the GitHub workflows run this, so a local build is the
# same as a CI build.
#
#   container.sh build deb|rpm|arch   (needs /src read-only and /out with dist/)
#   container.sh test  deb|rpm|arch   (installs the package found in /out)
#
# /src is the repository, /out holds the wheel and sdist and receives packages.
set -euo pipefail

SRC=${SRC:-/src}
OUT=${OUT:-/out}
APP_ID="org.deepseek.DshDesktop"

say() { printf '==> %s\n' "$*"; }
die() { printf 'container: %s\n' "$*" >&2; exit 1; }

[ $# -eq 2 ] || die "usage: $0 build|test deb|rpm|arch"
ACTION=$1
FORMAT=$2

one() {
    # Exactly one file matching a glob, or die.
    local matches=()
    shopt -s nullglob
    # shellcheck disable=SC2206
    matches=($1)
    shopt -u nullglob
    [ ${#matches[@]} -eq 1 ] || die "expected one file matching $1, found ${#matches[@]}"
    printf '%s\n' "${matches[0]}"
}

WHEEL=$(one "$OUT/dsh_desktop-*-py3-none-any.whl")
VERSION=$(basename "$WHEEL" | sed -E 's/^dsh_desktop-(.+)-py3-none-any\.whl$/\1/')
# PEP 440 pre-releases sort before the release; deb and rpm need a ~ for that.
TILDE_VERSION=$(sed -E 's/^([0-9]+\.[0-9]+\.[0-9]+)\.?(a|b|rc|dev)/\1~\2/' <<<"$VERSION")

# The author from pyproject.toml, read from the wheel. Needs python3, which the
# build functions install first.
maintainer() {
    python3 -I -c 'import sys, zipfile
name, path = sys.argv[1], sys.argv[2]
meta = zipfile.ZipFile(path).read(f"dsh_desktop-{name}.dist-info/METADATA").decode()
print(next(l.split(":", 1)[1].strip() for l in meta.splitlines() if l.startswith("Author-email:")))
' "$VERSION" "$WHEEL" || die "no Author-email in the wheel metadata"
}

export SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-$(stat -c %Y "$WHEEL")}

# -- build ---------------------------------------------------------------------

build_deb() {
    apt-get update -qq
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends python3 >/dev/null
    local root=/tmp/deb-root MAINTAINER
    MAINTAINER=$(maintainer)
    rm -rf "$root"
    bash "$SRC/packaging/stage.sh" "$root" "$WHEEL"

    # Debian keeps the license in /usr/share/doc/<pkg>/copyright (DEP-5).
    {
        printf 'Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\n'
        printf 'Upstream-Name: dsh-desktop\nSource: https://github.com/gnoooo/dsh-linux-app\n\n'
        printf 'Files: *\nCopyright: %s\nLicense: MIT\n' \
            "$(sed -n 's/^Copyright (c) //p' "$SRC/LICENSE" | head -n1)"
        sed -n '/^Permission/,$p' "$SRC/LICENSE" | sed -e 's/^$/./' -e 's/^/ /'
    } > "$root/usr/share/doc/dsh-desktop/copyright"
    rm -rf "$root/usr/share/licenses"
    # Debian's name for the upstream changelog.
    gzip -9n < "$root/usr/share/doc/dsh-desktop/CHANGELOG.md" > "$root/usr/share/doc/dsh-desktop/changelog.gz"
    rm "$root/usr/share/doc/dsh-desktop/CHANGELOG.md"
    {
        printf 'dsh-desktop (%s-1) unstable; urgency=medium\n\n' "$TILDE_VERSION"
        printf '  * Upstream release %s. See CHANGELOG.md.gz.\n\n' "$VERSION"
        printf ' -- %s  %s\n' "$MAINTAINER" "$(date -u -R -d "@$SOURCE_DATE_EPOCH")"
    } | gzip -9n > "$root/usr/share/doc/dsh-desktop/changelog.Debian.gz"

    install -d -m755 "$root/DEBIAN"
    sed -e "s|@VERSION@|$TILDE_VERSION-1|" \
        -e "s|@MAINTAINER@|$MAINTAINER|" \
        -e "s|@INSTALLED_SIZE@|$(du -sk --exclude=DEBIAN "$root" | cut -f1)|" \
        "$SRC/packaging/deb/control.in" > "$root/DEBIAN/control"
    (cd "$root" && find usr -type f -print0 | sort -z | xargs -0 md5sum) > "$root/DEBIAN/md5sums"
    find "$root" -exec touch -h -d "@$SOURCE_DATE_EPOCH" {} +

    dpkg-deb --root-owner-group -Zxz --build "$root" "$OUT/dsh-desktop_${TILDE_VERSION}-1_all.deb"
}

build_rpm() {
    dnf install -y -q rpm-build python3 >/dev/null
    local root=/tmp/rpm-root MAINTAINER
    MAINTAINER=$(maintainer)
    rm -rf "$root"
    bash "$SRC/packaging/stage.sh" "$root" "$WHEEL"
    rpmbuild -bb "$SRC/packaging/rpm/dsh-desktop.spec" \
        --define "_topdir /tmp/rpmbuild" \
        --define "stagedir $root" \
        --define "pkg_version $TILDE_VERSION" \
        --define "pkg_maintainer $MAINTAINER" \
        --define "pkg_date $(LC_ALL=C date -u -d "@$SOURCE_DATE_EPOCH" '+%a %b %d %Y')" \
        --define "use_source_date_epoch_as_buildtime 1" \
        --define "clamp_mtime_to_source_date_epoch 1"
    cp /tmp/rpmbuild/RPMS/noarch/dsh-desktop-*.noarch.rpm "$OUT/"
}

build_arch() {
    pacman -Syu --noconfirm --needed -q base-devel python python-build \
        python-installer python-hatchling >/dev/null
    local sdist work
    sdist=$(one "$OUT/dsh_desktop-*.tar.gz")
    id builder >/dev/null 2>&1 || useradd -m builder
    work=/tmp/arch-build
    rm -rf "$work"
    install -d -o builder "$work"
    cp "$sdist" "$work/"
    # The released PKGBUILD carries the real checksum of the sdist it fetches.
    sed -e "s|^sha256sums=.*|sha256sums=('$(sha256sum "$sdist" | cut -d' ' -f1)')|" \
        "$SRC/packaging/arch/PKGBUILD" > "$work/PKGBUILD"
    chown -R builder "$work"
    # -d: the runtime depends (WebKitGTK...) are not needed to build.
    su builder -c "cd $work && makepkg -f -d --noconfirm && makepkg --printsrcinfo > .SRCINFO"
    cp "$work"/dsh-desktop-*-any.pkg.tar.zst "$OUT/"
    cp "$work/PKGBUILD" "$OUT/PKGBUILD"
    cp "$work/.SRCINFO" "$OUT/SRCINFO"
}

# -- test ----------------------------------------------------------------------

install_package() {
    case "$FORMAT" in
        deb)
            apt-get update -qq
            DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
                "$(one "$OUT/dsh-desktop_*_all.deb")" desktop-file-utils lintian >/dev/null
            ;;
        rpm)
            dnf install -y -q "$(one "$OUT/dsh-desktop-*.noarch.rpm")" \
                desktop-file-utils rpmlint >/dev/null
            ;;
        arch)
            pacman -Syu --noconfirm --needed -q desktop-file-utils >/dev/null
            pacman -U --noconfirm "$(one "$OUT/dsh-desktop-*-any.pkg.tar.zst")" >/dev/null
            ;;
    esac
}

remove_package() {
    case "$FORMAT" in
        deb) DEBIAN_FRONTEND=noninteractive apt-get purge -y -qq dsh-desktop >/dev/null ;;
        rpm) dnf remove -y -q dsh-desktop >/dev/null ;;
        arch) pacman -Rns --noconfirm dsh-desktop >/dev/null ;;
    esac
}

lint_package() {
    case "$FORMAT" in
        # Not an upload to the Debian archive, so there are no bugs to close.
        deb) lintian --fail-on error --suppress-tags no-manual-page,initial-upload-closes-no-bugs \
                "$(one "$OUT/dsh-desktop_*_all.deb")" ;;
        rpm) rpmlint "$(one "$OUT/dsh-desktop-*.noarch.rpm")" || true ;;
        arch) ;;
    esac
}

test_package() {
    # In a subshell: os-release defines VERSION too, which would clobber ours.
    local PRETTY_NAME
    PRETTY_NAME=$(. /etc/os-release && printf '%s' "$PRETTY_NAME")
    say "installing the $FORMAT package on $PRETTY_NAME"
    install_package

    say "dsh-desktop --version"
    local reported
    reported=$(dsh-desktop --version)
    printf '    %s\n' "$reported"
    [ "$reported" = "dsh-desktop $VERSION" ] || die "expected version $VERSION"

    say "dsh-desktop --check (no dsh in the container, so exit 1 is expected)"
    local report status=0
    report=$(dsh-desktop --check 2>&1) || status=$?
    printf '%s\n' "$report" | sed 's/^/    /'
    [ "$status" -le 1 ] || die "--check exited $status"
    grep -q '^webkitgtk ' <<<"$report" || die "the GTK/WebKit bindings did not import"

    say "desktop entry and icon"
    desktop-file-validate "/usr/share/applications/$APP_ID.desktop"
    grep -qx 'Exec="/usr/bin/dsh-desktop"' "/usr/share/applications/$APP_ID.desktop" \
        || die "unexpected Exec line"
    [ -f "/usr/share/icons/hicolor/scalable/apps/$APP_ID.svg" ] || die "icon missing"
    [ -z "$(find /usr/lib/dsh-desktop -name __pycache__)" ] || die "bytecode written under /usr"

    say "lint"
    lint_package

    say "removing"
    remove_package
    [ ! -e /usr/bin/dsh-desktop ] && [ ! -e /usr/lib/dsh-desktop ] \
        || die "files left behind after removal"
    say "ok: $FORMAT on $PRETTY_NAME"
}

case "$ACTION:$FORMAT" in
    build:deb) build_deb ;;
    build:rpm) build_rpm ;;
    build:arch) build_arch ;;
    test:deb | test:rpm | test:arch) test_package ;;
    *) die "usage: $0 build|test deb|rpm|arch" ;;
esac
