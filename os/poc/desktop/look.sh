#!/usr/bin/env bash
# os/poc/desktop/look.sh: D1's check (docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md D1): the generated Aquatic look
# (os/plasma/, from core/kde_theme.py) placed where the image puts it, Plasma's own tools asked whether they accept
# it, then a real Plasma session started headless (KWin's virtual output, 1920x1080, OpenGL in software: the
# software painter has no blur, and crashed on the screenshot in the fourth run) for a new account and its
# screen saved as /out/desktop.png: the look with no MIA running, which D1's "done when" asks for.
#
# Run as root inside the pinned Kinoite base image by .github/workflows/mia-os-desktop-spike.yml, with os/plasma
# mounted at /plasma and an output folder at /out. Prints "D1 <check>: yes|no" lines; never fails the job, so every
# finding is read.
set -u
say() { echo "D1 $1: $2"; }

echo "== what Fedora already sets in /etc/xdg (the image's copy must keep what matters)"
for f in kdeglobals plasmarc kwinrc; do
  if [ -f "/etc/xdg/$f" ]; then echo "-- /etc/xdg/$f:"; sed 's/^/  /' "/etc/xdg/$f"; else echo "-- /etc/xdg/$f: none"; fi
done
for f in $(grep -rl LookAndFeelPackage /etc/xdg /usr/share/kde-settings 2>/dev/null); do
  echo "  sets the look: $f"; grep -n 'LookAndFeelPackage\|ColorScheme' "$f" | sed 's/^/    /'
done
grep -rh 'XDG_CONFIG_DIRS' /etc/profile.d /usr/share/kde-settings /etc/xdg/plasma-workspace 2>/dev/null | sed 's/^/  /' | head -n 5

echo "== placed as the image places them"
cp -r /plasma/color-schemes/. /usr/share/color-schemes/
cp -r /plasma/desktoptheme/. /usr/share/plasma/desktoptheme/
cp -r /plasma/look-and-feel/. /usr/share/plasma/look-and-feel/
cp -r /plasma/wallpapers/. /usr/share/wallpapers/
cp -r /plasma/xdg/. /etc/xdg/
mkdir -p /usr/share/plasma/plasmoids && cp -r /plasma/plasmoids/. /usr/share/plasma/plasmoids/
mkdir -p /usr/share/icons && cp -r /plasma/icons/. /usr/share/icons/
kpackagetool6 --type Plasma/Applet --show org.mia.orb >/tmp/orb.log 2>&1 \
  && echo "D1 orb-widget-package: yes" || { echo "D1 orb-widget-package: no"; sed 's/^/  /' /tmp/orb.log; }
for w in org.mia.today org.mia.status; do  # D8: the Today card and the status line
  kpackagetool6 --type Plasma/Applet --show $w >/tmp/w.log 2>&1 \
    && echo "D8 $w-widget-package: yes" || { echo "D8 $w-widget-package: no"; sed 's/^/  /' /tmp/w.log; }
done
ls /usr/lib64/qt6/qml/org/kde/plasma/plasma5support >/dev/null 2>&1 \
  && echo "D1 plasma5support-qml (the orb's command source): yes" || echo "D1 plasma5support-qml: no"
command -v gdbus >/dev/null && echo "D1 gdbus: yes" || echo "D1 gdbus: no"
kpackagetool6 --type Plasma/LookAndFeel --show org.mia.aquatic >/tmp/lf.log 2>&1 \
  && say look-and-feel-package "yes" || { say look-and-feel-package "no"; sed 's/^/  /' /tmp/lf.log; }
kpackagetool6 --type Plasma/Theme --show mia-aquatic >/tmp/dt.log 2>&1 \
  && say desktop-theme-package "yes" || { say desktop-theme-package "no"; sed 's/^/  /' /tmp/dt.log; }
kpackagetool6 --type Wallpaper/Images --show MIAAquatic >/tmp/wp.log 2>&1 \
  && say wallpaper-package "yes" || { say wallpaper-package "no ($(head -n 1 /tmp/wp.log))"; }
# how Fedora's own wallpapers are packaged, for comparison: kpackagetool6 can't show Fedora's own either (the second
# run), so a wallpaper is found by its folder (metadata.json and contents/images), not as a package
w=$(ls -d /usr/share/wallpapers/*/ 2>/dev/null | head -n 1)
[ -n "$w" ] && { echo "  Fedora's: $w"; ls "$w" | sed 's/^/    /'; head -c 400 "$w/metadata.json" 2>/dev/null | sed 's/^/    /'; echo;
  kpackagetool6 --type Wallpaper/Images --show "$(basename "$w")" 2>&1 | head -n 2 | sed 's/^/    kpackagetool6: /'; }

echo "== fonts"
dnf -q install -y --setopt=install_weak_deps=False rsms-inter-fonts jetbrains-mono-fonts dbus-daemon >/tmp/f.log 2>&1 \
  || tail -n 3 /tmp/f.log
fc-list | grep -qi 'Inter' && say font-inter yes || say font-inter no

echo "== the splash, rendered by Qt Quick offscreen"
dnf -q install -y --setopt=install_weak_deps=False python3-pyside6 >/tmp/ps.log 2>&1 || tail -n 3 /tmp/ps.log
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software python3 - <<'PY'
import sys
from PySide6.QtCore import QTimer, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView
app = QGuiApplication(sys.argv)
view = QQuickView()
view.setResizeMode(QQuickView.SizeRootObjectToView)
view.resize(1920, 1080)
view.setSource(QUrl.fromLocalFile("/usr/share/plasma/look-and-feel/org.mia.aquatic/contents/splash/Splash.qml"))
errors = [e.toString() for e in view.errors()]
if view.rootObject() is not None:
    view.rootObject().setProperty("stage", 4)
view.show()
def grab():
    image = view.grabWindow()
    ok = image.save("/out/splash.png")
    # a small copy in the log too, for readers who can't download the run's artifact
    from PySide6.QtCore import QBuffer, QByteArray, QIODevice, Qt
    data = QByteArray(); buf = QBuffer(data); buf.open(QIODevice.WriteOnly)
    image.scaled(960, 540, Qt.KeepAspectRatio, Qt.SmoothTransformation).save(buf, "PNG")
    print("SPLASH-PNG-BASE64 " + bytes(data.toBase64()).decode())
    print(f"D1 splash: {'yes (/out/splash.png)' if ok and not errors else 'no'}")
    for e in errors:
        print(f"  {e}")
    app.quit()
QTimer.singleShot(1500, grab)
app.exec()
PY

echo "== the login screen (D1's last part): how plasma-login-manager is themed"
rpm -q plasma-login-manager 2>&1 | sed 's/^/  /'
rpm -ql plasma-login-manager 2>/dev/null | grep -Ev '/locale/|/doc/|\.mo$' | head -n 60 | sed 's/^/  file: /'
for f in /usr/lib/plasmalogin.conf.d/* /etc/plasmalogin.conf /usr/share/plasma-login-manager/*.conf; do
  [ -f "$f" ] && { echo "  -- $f"; grep -v '^\s*$' "$f" | head -n 40 | sed 's/^/    /'; }
done
ls /usr/share/plasma/look-and-feel/*/contents/ 2>/dev/null | sed 's/^/  laf: /' | head -n 30
# (never run plasmalogin itself here: it starts the login daemon and waits, which hung the run.) What its greeter and
# wallpaper tool read, from their strings: the config keys and theme names a look for it would set.
for b in /usr/libexec/plasma-login-greeter /usr/bin/plasma-login-wallpaper /usr/bin/plasmalogin; do
  echo "  -- strings of $b"
  timeout 20 strings "$b" 2>/dev/null | grep -iE 'theme|wallpaper|lookandfeel|colorscheme|kdeglobals|\.conf|DefaultSession|plasmalogin.*rc' \
    | sort -u | head -n 40 | sed 's/^/    /'
done
# Where those settings live: any file in the image naming them (a kcfg, a default config), and the greeter's group
# names next to them.
timeout 60 grep -rlI -e WallpaperPluginId -e defaultSession /usr/share/config.kcfg /usr/share/plasmalogin /etc /usr/lib/plasmalogin 2>/dev/null | head -n 10 | sed 's/^/  names them: /'
for f in $(timeout 60 grep -rlI WallpaperPluginId /usr/share/config.kcfg 2>/dev/null | head -n 3); do sed 's/^/    /' "$f" | head -n 60; done
timeout 20 strings /usr/libexec/plasma-login-greeter | grep -E '^(\[)?[A-Z][A-Za-z]+(\])?$' | grep -iE 'greeter|general|theme|wallpaper|users|session' | sort -u | head -n 20 | sed 's/^/  group?: /'
timeout 20 strings /usr/libexec/plasma-login-greeter | grep -iE 'rc$|\.conf|config' | sort -u | head -n 20 | sed 's/^/  config?: /'
getent passwd plasmalogin | sed 's/^/  greeter user: /'
# Qt keeps its string literals as UTF-16, which plain `strings` misses: the config file's name and its groups.
for b in /usr/libexec/plasma-login-greeter /usr/bin/plasmalogin /usr/bin/plasma-login-wallpaper; do
  timeout 20 strings -el "$b" 2>/dev/null | grep -iE 'rc$|\.conf|greeter|wallpaper|session|theme|general|users|plasmalogin' \
    | sort -u | head -n 40 | sed "s|^|  utf16 $(basename $b): |"
done
rpm -qa | grep -iE 'login|kcm' | sed 's/^/  package: /'
ls /usr/lib64/qt6/plugins/plasma/kcms/systemsettings/ 2>/dev/null | grep -iE 'login|sddm' | sed 's/^/  kcm: /'
cat /usr/lib/systemd/user/plasma-wallpaper.service 2>/dev/null | sed 's/^/  wallpaper.service: /'
ls /usr/lib/plasmalogin/plasmalogin.conf.d/ 2>/dev/null && cat /usr/lib/plasmalogin/plasmalogin.conf.d/* 2>/dev/null | sed 's/^/  lib conf: /'

echo "== a new account's first Plasma session, headless"
id look >/dev/null 2>&1 || useradd -m look 2>/dev/null
mkdir -p /run/user/look && chown look /run/user/look && chmod 700 /run/user/look
for tool in kwin_wayland plasmashell spectacle; do command -v "$tool" >/dev/null && say "$tool" yes || say "$tool" no; done
# kwin_wayland carries a file capability (CAP_SYS_NICE, to raise its priority) a container refuses to exec unless it
# holds it ("Operation not permitted", the first D1 run; a plain copy aborted, code 134): the workflow adds it.
getcap "$(command -v kwin_wayland)" 2>/dev/null | sed 's/^/  /'
runuser -u look -- env HOME=/home/look XDG_RUNTIME_DIR=/run/user/look KWIN_SCREENSHOT_NO_PERMISSION_CHECKS=1 \
  LIBGL_ALWAYS_SOFTWARE=1 QT_LOGGING_RULES="kwin_*.debug=true" dbus-run-session -- \
  kwin_wayland --virtual --width 1920 --height 1080 --no-lockscreen --exit-with-session \
  "bash -c 'plasmashell >/tmp/plasmashell.log 2>&1 & sleep 40; spectacle --background --nonotify --fullscreen --output /home/look/desktop.png >/tmp/spectacle.log 2>&1; sleep 3'" \
  >/tmp/kwin.log 2>&1
echo "  kwin exited: $?"
runuser -u look -- env XDG_RUNTIME_DIR=/run/user/look kwin_wayland --version 2>&1 | head -n 3 | sed 's/^/  /'
if [ -s /home/look/desktop.png ]; then
  cp /home/look/desktop.png /out/desktop.png && say screenshot "yes (/out/desktop.png)"
else
  say screenshot no
  echo "-- kwin:"; grep -v 'portal-WARNING' /tmp/kwin.log | grep -v '^\s*$' | tail -n 25 | sed 's/^/  /'
  echo "-- plasmashell:"; tail -n 15 /tmp/plasmashell.log 2>/dev/null | sed 's/^/  /'
  echo "-- spectacle:"; tail -n 8 /tmp/spectacle.log 2>/dev/null | sed 's/^/  /'
fi
grep -h 'LookAndFeelPackage\|ColorScheme' /home/look/.config/kdeglobals 2>/dev/null | sed 's/^/  his kdeglobals: /'
cp /tmp/kwin.log /tmp/plasmashell.log /out/ 2>/dev/null
echo "== done"
