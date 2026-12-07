#!/usr/bin/env bash
# os/poc/desktop/windows.sh: the check of her hands on the desktop's windows (DEC-0305 H2,
# docs/mia_os/MIA_OS_HANDS_PLAN.md) inside the pinned Kinoite base image: a real KWin (headless, its virtual output,
# 1920x1080), her desktop companion on the session bus (gui/desktop_companion.py, which collects the KWin scripts'
# answers), two test windows (PySide6, on Wayland), then os/poc/desktop/windows_probe.py drives
# core/desktop_windows.py against them. Run as root by .github/workflows/mia-os-desktop-spike.yml with the repository
# at /repo (the container needs --cap-add SYS_NICE for kwin_wayland). Prints "H2 <check>: yes|no" lines.
set -u
dnf -q install -y --setopt=install_weak_deps=False python3-pyside6 dbus-daemon python3-gobject at-spi2-core \
  >/tmp/w.log 2>&1 || tail -n 3 /tmp/w.log
# other toolkits for H3, best effort (a "no" is a finding): GTK's zenity, LibreOffice Writer
dnf -q install -y --setopt=install_weak_deps=False zenity libreoffice-writer >/tmp/w2.log 2>&1 \
  && echo "H3 other-toolkits-installed: yes" || { echo "H3 other-toolkits-installed: no"; tail -n 3 /tmp/w2.log; }
rpm -q python3-gobject at-spi2-core 2>&1 | sed 's/^/  /'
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
cat > /home/hands/order_form.py <<'EOF'
import sys
from PySide6.QtWidgets import QApplication, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget
app = QApplication(sys.argv)
w = QWidget()
w.setWindowTitle(sys.argv[1] if len(sys.argv) > 1 else "Order form — probe")
name, done = QLineEdit(), QLabel("not yet")
name.setAccessibleName("Customer name")
save, send = QPushButton("Save"), QPushButton("Send")
save.clicked.connect(lambda: done.setText("saved: " + name.text()))
send.clicked.connect(lambda: done.setText("SENT"))
box = QVBoxLayout(w)
for widget in (name, save, send, done):
    box.addWidget(widget)
w.resize(480, 300)
w.show()
sys.exit(app.exec())
EOF
cat > /home/hands/session.sh <<'EOF'
cd ~
printf '{"url": "http://127.0.0.1:1", "token": "t"}' > "$MIA_DESKTOP_SESSION_FILE"
QT_QPA_PLATFORM=offscreen python3 -m gui.desktop_companion --once 90 > companion.log 2>&1 &
for i in $(seq 1 30); do gdbus introspect --session --dest org.mia.Desktop --object-path / >/dev/null 2>&1 && break; sleep 1; done
QT_QPA_PLATFORM=wayland python3 probe_window.py "Budget 2026.ods — probe" > w1.log 2>&1 &
QT_QPA_PLATFORM=wayland python3 probe_window.py "Field notes — probe" > w2.log 2>&1 &
# H3: a program already open before accessibility is switched on, as most of his will be
QT_QPA_PLATFORM=wayland python3 order_form.py "Early form — probe" > w0.log 2>&1 &
sleep 4
python3 /repo/os/poc/desktop/windows_probe.py
echo "-- companion:"; tail -n 8 companion.log | sed 's/^/  /'
echo "-- windows:"; tail -n 4 w1.log w2.log 2>/dev/null | sed 's/^/  /'
# H3: accessibility switched on the way MIA OS would (the a11y bus's IsEnabled), then a program started after it
gdbus call --session --dest org.a11y.Bus --object-path /org/a11y/bus --method org.freedesktop.DBus.Properties.Set \
  org.a11y.Status IsEnabled "<true>" > a11y.log 2>&1 && echo "H3 a11y-enabled: yes" || echo "H3 a11y-enabled: no ($(head -c 200 a11y.log))"
QT_QPA_PLATFORM=wayland python3 order_form.py > w3.log 2>&1 &
# other toolkits: GTK (zenity's form) and LibreOffice Writer, when they installed
command -v zenity >/dev/null && GDK_BACKEND=wayland zenity --forms --title "GTK form — probe" --add-entry "Pickup day" > w4.log 2>&1 &
command -v soffice >/dev/null && soffice --writer --norestore --nologo > w5.log 2>&1 &
sleep 12
/usr/bin/python3 /repo/os/poc/desktop/atspi_probe.py
echo "-- order form:"; tail -n 4 w3.log 2>/dev/null | sed 's/^/  /'
echo "-- gtk, writer:"; tail -n 3 w4.log w5.log 2>/dev/null | sed 's/^/  /'
EOF
chown hands /home/hands/*.py /home/hands/session.sh
command -v kwin_wayland >/dev/null && echo "H2 kwin: yes" || echo "H2 kwin: no"
runuser -u hands -- env HOME=/home/hands XDG_RUNTIME_DIR=/run/user/hands MIA_HOME=/home/hands/mia PYTHONPATH=/repo \
  MIA_DESKTOP_SESSION_FILE=/run/user/hands/mia/desktop.json LIBGL_ALWAYS_SOFTWARE=1 dbus-run-session -- \
  kwin_wayland --virtual --width 1920 --height 1080 --no-lockscreen --exit-with-session "bash /home/hands/session.sh" \
  > /tmp/kwin-hands.log 2>&1
echo "  kwin exited: $?"
grep -E '^(H[23] |-- |  )' /tmp/kwin-hands.log
echo "-- kwin (last lines):"; grep -vE '^(H[23] |-- |  )' /tmp/kwin-hands.log | grep -v portal-WARNING | tail -n 15 | sed 's/^/  /'
echo "== done"
