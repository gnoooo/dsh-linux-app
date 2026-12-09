# Built by packaging/container.sh from a tree laid out by packaging/stage.sh:
#
#   rpmbuild -bb dsh-desktop.spec --define "stagedir DIR" --define "pkg_version X.Y.Z"
#
# The code lives in /usr/lib/dsh-desktop rather than the Python site-packages,
# so one noarch package works across Fedora releases and Python upgrades.

%global debug_package %{nil}
# Nothing to byte-compile: the launcher runs Python with -B, and compiled files
# would be tied to the build host's Python version.
%global __brp_python_bytecompile %{nil}
%global _python_bytecompile_extra 0

Name:           dsh-desktop
Version:        %{pkg_version}
Release:        1
Summary:        Native desktop window for the DeepSeek Harness web GUI
License:        MIT
URL:            https://github.com/gnoooo/dsh-linux-app
Packager:       %{pkg_maintainer}
BuildArch:      noarch

Requires:       python3 >= 3.11
Requires:       python3-gobject
Requires:       gtk3
Requires:       webkit2gtk4.1
Requires:       hicolor-icon-theme
Recommends:     xdg-utils
Suggests:       nodejs
Suggests:       npm

%description
dsh-desktop runs `dsh web` from DeepSeek Harness in the background and shows
its GUI in a GTK 3 and WebKitGTK window, with its own icon, menu entry and a
single instance. The backend starts and stops with the window.

DeepSeek Harness itself and Node.js 24.9 or newer are installed separately,
for example with `npm install -g @deepseek-ai/dsh`.

%install
cp -a %{stagedir}/. %{buildroot}/

%files
%license %{_datadir}/licenses/%{name}/LICENSE
%doc %{_docdir}/%{name}/README.md
%doc %{_docdir}/%{name}/CHANGELOG.md
%{_bindir}/dsh-desktop
%{_prefix}/lib/dsh-desktop/
%{_datadir}/applications/org.deepseek.DshDesktop.desktop
%{_datadir}/icons/hicolor/scalable/apps/org.deepseek.DshDesktop.svg

%changelog
* %{pkg_date} %{pkg_maintainer} - %{pkg_version}-1
- Upstream release %{pkg_version}, see %{_docdir}/%{name}/CHANGELOG.md
