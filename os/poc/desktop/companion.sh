#!/usr/bin/env bash
# os/poc/desktop/companion.sh: D2's check of her desktop companion (gui/desktop_companion.py) inside the pinned
# Kinoite base image, on Fedora's PySide6 (the image's own venv isn't in the base): it claims org.mia.Desktop on a
# session bus, answers Ping, opens her page and Talk (offscreen) and refuses an outside address, and a second
# companion steps aside. Run as root by .github/workflows/mia-os-desktop-spike.yml with the repository at /repo.
# Prints "D2 <check>: yes|no" lines.
set -u
dnf -q install -y --setopt=install_weak_deps=False python3-pyside6 dbus-daemon >/tmp/d.log 2>&1 || tail -n 3 /tmp/d.log
python3 -c "import PySide6.QtWebEngineWidgets" 2>/dev/null && echo "D2 pyside-webengine: yes" || {
  echo "D2 pyside-webengine: no (Fedora's python3-pyside6 lacks it; the image's venv has it)"; }
id comp >/dev/null 2>&1 || useradd -m comp 2>/dev/null
mkdir -p /run/user/comp/mia && chown -R comp /run/user/comp && chmod 700 /run/user/comp
cp /repo/os/poc/desktop/fake_runtime.py /home/comp/ && chown comp /home/comp/fake_runtime.py
runuser -u comp -- env HOME=/home/comp XDG_RUNTIME_DIR=/run/user/comp MIA_HOME=/home/comp/mia PYTHONPATH=/repo \
  MIA_DESKTOP_SESSION_FILE=/run/user/comp/mia/desktop.json QT_QPA_PLATFORM=offscreen \
  QTWEBENGINE_CHROMIUM_FLAGS="--disable-gpu --no-sandbox" dbus-run-session -- bash -c '
  cd ~
  python3 fake_runtime.py 8765 & server=$!
  printf "{\"url\": \"http://127.0.0.1:8765\", \"token\": \"t0ken\"}" > "$MIA_DESKTOP_SESSION_FILE"
  python3 -m gui.desktop_companion --once 40 > companion.log 2>&1 & comp=$!
  for i in $(seq 1 30); do gdbus introspect --session --dest org.mia.Desktop --object-path / >/dev/null 2>&1 && break; sleep 1; done
  out=$(gdbus call --session --dest org.mia.Desktop --object-path / --method org.mia.Desktop.Ping 2>&1)
  echo "$out" | grep -q "MIA" && echo "D2 ping: yes" || echo "D2 ping: no ($out)"
  gdbus call --session --dest org.mia.Desktop --object-path / --method org.mia.Desktop.OpenPage "projects.html" >/dev/null 2>&1 \
    && echo "D2 open-page-call: yes" || echo "D2 open-page-call: no"
  gdbus call --session --dest org.mia.Desktop --object-path / --method org.mia.Desktop.Ask "what is due" >/dev/null 2>&1 \
    && echo "D2 ask-call: yes" || echo "D2 ask-call: no"
  gdbus call --session --dest org.mia.Desktop --object-path / --method org.mia.Desktop.OpenPage "https://example.com" >/dev/null 2>&1
  sleep 6
  grep -q "/web/projects.html" fake_runtime.log && echo "D2 page-loaded-from-her: yes" || echo "D2 page-loaded-from-her: no"
  grep -q "talk=what" fake_runtime.log && echo "D2 talk-loaded-with-words: yes" || echo "D2 talk-loaded-with-words: no"
  grep -q "example.com" fake_runtime.log && echo "D2 outside-refused: no" || echo "D2 outside-refused: yes"
  python3 -m gui.desktop_companion --once 2 > second.log 2>&1; code=$?
  [ "$code" = 1 ] && echo "D2 second-steps-aside: yes" || echo "D2 second-steps-aside: no (exit $code)"
  echo "-- companion log:"; tail -n 15 companion.log | sed "s/^/  /"
  echo "-- requests:"; sed "s/^/  /" fake_runtime.log | cut -c1-120
  kill $comp $server 2>/dev/null
'
echo "== done"
