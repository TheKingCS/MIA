#!/usr/bin/env bash
# os/poc/desktop/runner.sh: D3's check of her start-menu search runner (os/files/mia-krunner) inside the pinned
# Kinoite base image: the Python D-Bus library it uses is in Fedora's image, the files go where the image puts them,
# D-Bus starts the runner on the first search, and a search through KRunner's interface returns what her runtime
# said (a stand-in server answering /api/desktop/search, as core/desktop_search shapes it), plus nothing at all when
# her runtime isn't there. Run as root by .github/workflows/mia-os-desktop-spike.yml with the repository at /repo.
# Prints "D3 <check>: yes|no" lines.
set -u
say() { echo "D3 $1: $2"; }

rpm -q python3-dbus python3-gobject >/tmp/rpm.log 2>&1 && say python-dbus-in-image "yes ($(tr '\n' ' ' </tmp/rpm.log))" \
  || { say python-dbus-in-image no; cat /tmp/rpm.log; }
install -Dm644 /repo/os/files/org.mia.search.desktop /usr/share/krunner/dbusplugins/org.mia.search.desktop
install -Dm644 /repo/os/files/org.mia.search.dbus-service /usr/share/dbus-1/services/org.mia.search.service
install -Dm755 /repo/os/files/mia-krunner /usr/lib/mia/os/files/mia-krunner
dnf -q install -y --setopt=install_weak_deps=False dbus-daemon >/dev/null 2>&1 || true
id run >/dev/null 2>&1 || useradd -m run 2>/dev/null
mkdir -p /run/user/run && chown run /run/user/run && chmod 700 /run/user/run
cp /repo/os/poc/desktop/fake_runtime.py /home/run/ && chown run /home/run/fake_runtime.py

runuser -u run -- env HOME=/home/run XDG_RUNTIME_DIR=/run/user/run dbus-run-session -- bash -c '
  cd ~
  call() { gdbus call --session --dest org.mia.search --object-path /runner --method org.kde.krunner1.Match "$1" 2>&1; }
  # her runtime not running: no session file, so nothing (and no error in his search)
  out=$(call garage)
  [ "$out" = "(@a(sssida{sv}) [],)" ] && echo "D3 nothing-without-her: yes" || echo "D3 nothing-without-her: no ($out)"
  # her runtime running (a stand-in on 127.0.0.1): the session file says where, with a token
  python3 fake_runtime.py 8765 & server=$!
  sleep 1
  mkdir -p "$XDG_RUNTIME_DIR/mia"
  printf "{\"url\": \"http://127.0.0.1:8765\", \"token\": \"t0ken\"}" > "$XDG_RUNTIME_DIR/mia/desktop.json"
  out=$(call garage)
  echo "  $out"
  echo "$out" | grep -q "mia:hub.html?area=garage" && echo "$out" | grep -q "Ask MIA: garage" \
    && echo "D3 match-through-krunner-api: yes" || echo "D3 match-through-krunner-api: no"
  grep -q "Bearer t0ken" fake_runtime.log && echo "D3 signed-in-request: yes" || echo "D3 signed-in-request: no"
  out=$(gdbus call --session --dest org.mia.search --object-path /runner --method org.kde.krunner1.Run "mia:https://example.com" "" 2>&1)
  echo "D3 run-refuses-other-addresses: $([ "$out" = "()" ] && echo yes || echo "no ($out)")"
  kill $server
'
echo "== done"
