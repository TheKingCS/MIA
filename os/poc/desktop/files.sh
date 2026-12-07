#!/usr/bin/env bash
# os/poc/desktop/files.sh: D6's check of MIA in the file manager inside the pinned Kinoite base image: Dolphin and
# KIO's service-menu folder are there, her two service menus install where the image puts them, and the right-click
# helper (os/files/mia-file, on Fedora's own Python) sends "Keep in MIA" to her Files and "Read this receipt" to her
# inbox, signed in, against a stand-in for her runtime (fake_runtime.py), and says so when she isn't running. Run as
# root by .github/workflows/mia-os-desktop-spike.yml with the repository at /repo. Prints "D6 <check>: yes|no" lines.
set -u
say() { echo "D6 $1: $2"; }

rpm -q dolphin kf6-kio-core >/tmp/rpm.log 2>&1 && say dolphin-and-kio "yes ($(tr '\n' ' ' </tmp/rpm.log))" \
  || { say dolphin-and-kio no; cat /tmp/rpm.log; }
ls -d /usr/share/kio/servicemenus >/dev/null 2>&1 && say servicemenu-folder "yes ($(ls /usr/share/kio/servicemenus | wc -l) there)" \
  || say servicemenu-folder "no (made by the image's COPY)"
install -Dm644 /repo/os/files/org.mia.servicemenu.desktop /usr/share/kio/servicemenus/org.mia.servicemenu.desktop
install -Dm644 /repo/os/files/org.mia.receipt.desktop /usr/share/kio/servicemenus/org.mia.receipt.desktop
install -Dm755 /repo/os/files/mia-file /usr/lib/mia/os/files/mia-file
dnf -q install -y --setopt=install_weak_deps=False dbus-daemon >/dev/null 2>&1 || true
id run >/dev/null 2>&1 || useradd -m run 2>/dev/null
mkdir -p /run/user/run && chown run /run/user/run && chmod 700 /run/user/run
cp /repo/os/poc/desktop/fake_runtime.py /home/run/ && chown run /home/run/fake_runtime.py
printf 'a receipt' > "/home/run/Store receipt.pdf" && printf 'notes' > /home/run/notes.txt && chown run /home/run/*.pdf /home/run/notes.txt

runuser -u run -- env HOME=/home/run XDG_RUNTIME_DIR=/run/user/run dbus-run-session -- bash -c '
  cd ~
  helper=/usr/lib/mia/os/files/mia-file
  $helper keep notes.txt; [ $? = 1 ] && echo "D6 says-when-she-isnt-running: yes" || echo "D6 says-when-she-isnt-running: no"
  python3 fake_runtime.py 8766 & server=$!
  sleep 1
  mkdir -p "$XDG_RUNTIME_DIR/mia"
  printf "{\"url\": \"http://127.0.0.1:8766\", \"token\": \"t0ken\"}" > "$XDG_RUNTIME_DIR/mia/desktop.json"
  $helper keep "$HOME/notes.txt"; echo "  keep exit $?"
  $helper receipt "$HOME/Store receipt.pdf"; echo "  receipt exit $?"
  $helper ask "$HOME/notes.txt"; echo "  ask exit $?"
  cat fake_runtime.log
  grep -q "POST /api/files/upload?path= notes.txt 5 Bearer t0ken" fake_runtime.log && echo "D6 keep-to-her-files: yes" || echo "D6 keep-to-her-files: no"
  grep -q "POST /api/inbox/upload Store%20receipt.pdf 9 Bearer t0ken" fake_runtime.log && echo "D6 receipt-to-her-inbox: yes" || echo "D6 receipt-to-her-inbox: no"
  [ "$(grep -c "POST /api/files/upload" fake_runtime.log)" = 2 ] && echo "D6 ask-shares-the-file: yes" || echo "D6 ask-shares-the-file: no"
  $helper keep /home; [ $? = 1 ] && echo "D6 folder-refused: yes" || echo "D6 folder-refused: no"
  kill $server
'
echo "== done"
