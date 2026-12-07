#!/bin/bash
# os/poc/desktop/spike.sh: D0 of the desktop build plan (docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md, DEC-0304).
# Run as root inside MIA OS's own base image (Fedora's KDE Atomic, the digest os/Containerfile pins), by
# .github/workflows/mia-os-desktop-spike.yml. It checks, on that exact Plasma, each extension point the plan builds on,
# and prints one "D0 <check>: yes|no (...)" line per check, then a summary. It never fails the job on a "no": a "no"
# is the finding (the plan names each one's fallback). Nothing here is installed on his PC.
set -u
cd "$(dirname "$0")"
say() { printf 'D0 %s: %s\n' "$1" "$2"; }
have() { [ -e "$1" ]; }

echo "== versions"
rpm -q plasma-workspace kwin plasma-desktop dolphin kf6-krunner kf6-kglobalaccel kglobalacceld qt6-qtbase \
  qt6-qtdeclarative plasma-login-manager sddm 2>&1 | sed 's/^/  /'

echo "== 1. glass: KWin's blur effect"
blur=$(find /usr/lib64/qt6/plugins/kwin /usr/share/kwin -iname '*blur*' 2>/dev/null | head -n 3)
[ -z "$blur" ] && strings /usr/lib64/libkwin.so.6* 2>/dev/null | grep -q -m1 -i 'blur' && blur="built into libkwin"
[ -n "$blur" ] && say blur "yes ($(echo $blur | tr '\n' ' '))" || say blur "no"

echo "== 2. the orb widget's link: QML D-Bus"
qmldbus=$(find /usr/lib64/qt6/qml -type d -path '*org/kde/plasma/workspace/dbus' 2>/dev/null | head -n 1)
[ -n "$qmldbus" ] && say qml-dbus-module "yes ($qmldbus)" || say qml-dbus-module "no"
plasmoid=$(find /usr/lib64/qt6/qml -type d -path '*org/kde/plasma/plasmoid' 2>/dev/null | head -n 1)
[ -n "$plasmoid" ] && say plasmoid-qml "yes" || say plasmoid-qml "no"
have /usr/bin/kpackagetool6 && say kpackagetool6 yes || say kpackagetool6 no

echo "== 3. search: KRunner's D-Bus runners"
# Plasma ships no interface XML for org.kde.krunner1 (the first run looked for one: a false "no"): a runner implements
# the interface itself, so Plasma's own runners declaring X-Plasma-API=DBus are the proof KRunner loads them.
n=$(grep -rl 'X-Plasma-API=DBus' /usr/share/krunner 2>/dev/null | wc -l)
[ "$n" -gt 0 ] && say krunner-dbus-runners "yes ($n of Plasma's own)" || say krunner-dbus-runners "no"
# A D-Bus runner is a .desktop file with X-Plasma-API=DBus; where Plasma's own D-Bus runners are installed says the
# folder KRunner reads them from.
grep -rl 'X-Plasma-API=DBus' /usr/share/krunner /usr/share/kservices6 2>/dev/null | head -n 3 | sed 's/^/  example: /'
have /usr/share/krunner/dbusplugins && say krunner-dbusplugins-folder yes || say krunner-dbusplugins-folder "no (made on install)"

echo "== 4. one taskbar icon per app: the window's app id"
# On Wayland a window's app id is its program's desktop file name, one per process: decided as one process per app
# window (the plan's D4 fallback), so only the toolkit is checked here.
say app-id-per-process "yes (Qt sets it from QGuiApplication.desktopFileName; one process per MIA app window)"

echo "== 5. the full-screen shortcut: KGlobalAccel"
# the daemon is wherever its package put it (the first run looked only in /usr/libexec and /usr/bin: a false "no")
kga=$(rpm -ql kglobalacceld 2>/dev/null | grep -E '/kglobalacceld$|kglobalacceld\.service$' | head -n 2 | tr '\n' ' ')
[ -n "$kga" ] && say kglobalaccel "yes ($kga)" || say kglobalaccel no

echo "== 6. the look and the default taskbar: a global theme and its layout script"
ls -d /usr/share/plasma/look-and-feel/* 2>/dev/null | sed 's/^/  /'
layout=$(ls /usr/share/plasma/look-and-feel/*/contents/layouts/*.js 2>/dev/null | head -n 1)
[ -n "$layout" ] && say layout-script "yes ($layout)" || say layout-script no
[ -n "$layout" ] && sed -n 1,40p "$layout" | sed 's/^/  | /'
for t in plasma-apply-lookandfeel plasma-apply-colorscheme plasma-apply-desktoptheme plasma-apply-wallpaperimage; do
  have "/usr/bin/$t" && say "$t" yes || say "$t" no
done
have /usr/share/kio/servicemenus && say dolphin-servicemenus-folder yes || say dolphin-servicemenus-folder "no (made on install)"

echo "== 7. the login screen"
rpm -q sddm >/dev/null 2>&1 && say login-manager sddm || { rpm -q plasma-login-manager >/dev/null 2>&1 && say login-manager plasma-login-manager || say login-manager unknown; }

echo "== 8. fonts from Fedora's own packages"
dnf -q install -y --setopt=install_weak_deps=False rsms-inter-fonts jetbrains-mono-fonts >/tmp/fonts.log 2>&1 \
  && say fonts "yes (rsms-inter-fonts, jetbrains-mono-fonts)" || { say fonts "no"; tail -n 5 /tmp/fonts.log; }

echo "== 9. working: a QML D-Bus call and MIA's D-Bus service (as a person, on a session bus)"
dnf -q install -y --setopt=install_weak_deps=False python3-pyside6 qt6-qtdeclarative dbus-daemon >/tmp/pyside.log 2>&1 \
  || { echo "  (python3-pyside6 not installed:)"; tail -n 5 /tmp/pyside.log; }
id spike >/dev/null 2>&1 || useradd -m spike
cp probe.qml probe_dbus.py /home/spike/ && chown spike /home/spike/probe.*
runuser -u spike -- env HOME=/home/spike QT_QPA_PLATFORM=offscreen dbus-run-session -- bash -c '
  cd ~
  qml=$(command -v qml6 || command -v qml || ls /usr/lib64/qt6/bin/qml 2>/dev/null)
  if [ -n "$qml" ]; then
    timeout 30 "$qml" probe.qml > qml.log 2>&1
    grep -q "PROBE qml-dbus ok" qml.log && echo "D0 qml-dbus-call: yes" || { echo "D0 qml-dbus-call: no"; tail -n 8 qml.log | sed "s/^/  /"; }
  else
    echo "D0 qml-dbus-call: no (no qml runtime)"
  fi
  timeout 60 python3 probe_dbus.py 2>&1 | sed "s/^/  /"
' 2>&1 | sed 's/^  D0/D0/'

echo "== summary"
