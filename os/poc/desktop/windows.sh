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
# other toolkits for H3, best effort (a "no" is a finding): a GTK 3 form, LibreOffice Writer on its KDE front end
# (MIA OS's Plasma uses it). Not zenity: GTK 4 loads icons in a bwrap sandbox this container can't make, and aborts
# (the third run, 2026-12-07); LibreOffice's GTK front end went down the same way.
dnf -q install -y --setopt=install_weak_deps=False gtk3 libreoffice-writer libreoffice-kf6 >/tmp/w2.log 2>&1 \
  && echo "H3 other-toolkits-installed: yes" || { echo "H3 other-toolkits-installed: no"; tail -n 3 /tmp/w2.log; }
cat > /home/hands/gtk_form.py <<'EOF'
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk
w = Gtk.Window(title="GTK form — probe")
box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
entry = Gtk.Entry()
entry.get_accessible().set_name("Pickup day")
done = Gtk.Label(label="not yet")
save = Gtk.Button(label="Save")
save.connect("clicked", lambda b: done.set_text("saved: " + entry.get_text()))
for widget in (entry, save, done):
    box.add(widget)
w.add(box)
w.connect("destroy", Gtk.main_quit)
w.show_all()
Gtk.main()
EOF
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
# H3: a program already open before accessibility is switched on. Her runtime switches it on when she first reads a
# window (core/desktop_access.enable), not at login: switched on as the session started, KWin crashed (the fifth
# run, 2026-12-07); switched on later, with windows open, it never did.
QT_QPA_PLATFORM=wayland python3 order_form.py "Early form — probe" > w0.log 2>&1 &
sleep 3
QT_QPA_PLATFORM=offscreen python3 -m gui.desktop_companion --once 120 > companion.log 2>&1 &
for i in $(seq 1 30); do gdbus introspect --session --dest org.mia.Desktop --object-path / >/dev/null 2>&1 && break; sleep 1; done
QT_QPA_PLATFORM=wayland python3 probe_window.py "Budget 2026.ods — probe" > w1.log 2>&1 &
QT_QPA_PLATFORM=wayland python3 probe_window.py "Field notes — probe" > w2.log 2>&1 &
sleep 4
python3 /repo/os/poc/desktop/windows_probe.py
echo "-- companion:"; tail -n 8 companion.log | sed 's/^/  /'
echo "-- windows:"; tail -n 4 w1.log w2.log 2>/dev/null | sed 's/^/  /'
# H3: accessibility switched on the way her runtime does (the a11y bus's IsEnabled), then programs started after it
gdbus call --session --dest org.a11y.Bus --object-path /org/a11y/bus --method org.freedesktop.DBus.Properties.Set \
  org.a11y.Status IsEnabled "<true>" > a11y.log 2>&1 && echo "H3 a11y-enabled: yes" || echo "H3 a11y-enabled: no ($(head -c 200 a11y.log))"
QT_QPA_PLATFORM=wayland python3 order_form.py > w3.log 2>&1 &
sleep 5
/usr/bin/python3 /repo/os/poc/desktop/atspi_probe.py qt
echo "-- order form:"; tail -n 4 w3.log 2>/dev/null | sed 's/^/  /'
# Full desktop programs one at a time, so a crash only loses the checks after it: this headless, software-drawn KWin
# crashed as Dolphin, LibreOffice or a GTK 3 window opened (2026-12-07), with accessibility on or not; only the plain
# Qt test windows never crashed it. Her "open my home folder" (H1, which starts Dolphin), then Writer, then GTK.
python3 /repo/os/poc/desktop/windows_probe.py open
command -v soffice >/dev/null && SAL_USE_VCLPLUGIN=kf6 soffice --writer --norestore --nologo > w5.log 2>&1 &
sleep 15
/usr/bin/python3 /repo/os/poc/desktop/atspi_probe.py writer
echo "-- writer:"; tail -n 3 w5.log 2>/dev/null | sed 's/^/  /'
GDK_BACKEND=wayland /usr/bin/python3 gtk_form.py > w4.log 2>&1 &
sleep 6
/usr/bin/python3 /repo/os/poc/desktop/atspi_probe.py gtk
echo "-- gtk:"; tail -n 3 w4.log 2>/dev/null | sed 's/^/  /'
EOF
chown hands /home/hands/*.py /home/hands/session.sh
command -v kwin_wayland >/dev/null && echo "H2 kwin: yes" || echo "H2 kwin: no"
runuser -u hands -- env HOME=/home/hands XDG_RUNTIME_DIR=/run/user/hands MIA_HOME=/home/hands/mia PYTHONPATH=/repo \
  MIA_DESKTOP_SESSION_FILE=/run/user/hands/mia/desktop.json LIBGL_ALWAYS_SOFTWARE=1 dbus-run-session -- \
  kwin_wayland --virtual --width 1920 --height 1080 --no-lockscreen --exit-with-session "bash /home/hands/session.sh" \
  > /tmp/kwin-hands.log 2>&1
echo "  kwin exited: $?"
grep -E '^(H[123] |-- |  )' /tmp/kwin-hands.log
echo "-- kwin (last lines):"; grep -vE '^(H[123] |-- |  )' /tmp/kwin-hands.log | grep -v portal-WARNING | tail -n 15 | sed 's/^/  /'
echo "== done"
