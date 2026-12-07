#!/usr/bin/env bash
# os/poc/desktop/windows.sh: the check of her hands on the desktop's windows (DEC-0305 H2,
# docs/mia_os/MIA_OS_HANDS_PLAN.md) inside the pinned Kinoite base image: a real KWin (headless, its virtual output,
# 1920x1080), her desktop companion on the session bus (gui/desktop_companion.py, which collects the KWin scripts'
# answers), two test windows (PySide6, on Wayland), then os/poc/desktop/windows_probe.py drives
# core/desktop_windows.py against them. Run as root by .github/workflows/mia-os-desktop-spike.yml with the repository
# at /repo (the container needs --cap-add SYS_NICE for kwin_wayland). Prints "H2 <check>: yes|no" lines.
set -u
dnf -q install -y --setopt=install_weak_deps=False python3-pyside6 dbus-daemon >/tmp/w.log 2>&1 || tail -n 3 /tmp/w.log
id hands >/dev/null 2>&1 || useradd -m hands 2>/dev/null
mkdir -p /run/user/hands/mia && chown -R hands /run/user/hands && chmod 700 /run/user/hands
cat > /home/hands/probe_window.py <<'EOF'
import sys
from PySide6.QtWidgets import QApplication, QLabel
app = QApplication(sys.argv)
label = QLabel(sys.argv[1])
label.setWindowTitle(sys.argv[1])
label.resize(640, 400)
label.show()
sys.exit(app.exec())
EOF
cat > /home/hands/session.sh <<'EOF'
cd ~
printf '{"url": "http://127.0.0.1:1", "token": "t"}' > "$MIA_DESKTOP_SESSION_FILE"
QT_QPA_PLATFORM=offscreen python3 -m gui.desktop_companion --once 90 > companion.log 2>&1 &
for i in $(seq 1 30); do gdbus introspect --session --dest org.mia.Desktop --object-path / >/dev/null 2>&1 && break; sleep 1; done
QT_QPA_PLATFORM=wayland python3 probe_window.py "Budget 2026.ods — probe" > w1.log 2>&1 &
QT_QPA_PLATFORM=wayland python3 probe_window.py "Field notes — probe" > w2.log 2>&1 &
sleep 4
python3 /repo/os/poc/desktop/windows_probe.py
echo "-- companion:"; tail -n 8 companion.log | sed 's/^/  /'
echo "-- windows:"; tail -n 4 w1.log w2.log 2>/dev/null | sed 's/^/  /'
EOF
chown hands /home/hands/*.py /home/hands/session.sh
command -v kwin_wayland >/dev/null && echo "H2 kwin: yes" || echo "H2 kwin: no"
runuser -u hands -- env HOME=/home/hands XDG_RUNTIME_DIR=/run/user/hands MIA_HOME=/home/hands/mia PYTHONPATH=/repo \
  MIA_DESKTOP_SESSION_FILE=/run/user/hands/mia/desktop.json LIBGL_ALWAYS_SOFTWARE=1 dbus-run-session -- \
  kwin_wayland --virtual --width 1920 --height 1080 --no-lockscreen --exit-with-session "bash /home/hands/session.sh" \
  > /tmp/kwin-hands.log 2>&1
echo "  kwin exited: $?"
grep -E '^(H2 |-- |  )' /tmp/kwin-hands.log
echo "-- kwin (last lines):"; grep -vE '^(H2 |-- |  )' /tmp/kwin-hands.log | grep -v portal-WARNING | tail -n 15 | sed 's/^/  /'
echo "== done"
