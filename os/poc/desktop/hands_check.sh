#!/bin/bash
# MIA's hands inside programs, checked on real Plasma (DEC-0305 H3): run in the Fedora KDE live session from this
# stick, after the graphics card test. It switches accessibility on, opens Firefox (GTK) and LibreOffice Writer if
# they're there, and has MIA's own helper (mia-atspi, beside this file) read each window's buttons and fields.
# Nothing is installed, typed or pressed. The result is saved next to this file as hands_result.txt.
# Why on his hardware: in the spike's headless KWin (a container), a GTK window and LibreOffice crashed KWin with
# accessibility on (docs/mia_os/MIA_OS_HANDS_PLAN.md §5b); real Plasma settles it. Copied to the USB stick's mia
# folder with os/files/mia-atspi beside it (2026-12-07); step 9 of the stick's START_HERE.txt runs it.
here="$(cd "$(dirname "$0")" && pwd)"
out="$HOME/hands_result.txt"
{
  echo "MIA hands check, $(date)"
  rpm -q plasma-workspace kwin python3-gobject at-spi2-core firefox libreoffice-writer 2>&1
  gdbus call --session --dest org.a11y.Bus --object-path /org/a11y/bus --method org.freedesktop.DBus.Properties.Set \
    org.a11y.Status IsEnabled "<true>" >/dev/null 2>&1 && echo "accessibility on: yes" || echo "accessibility on: no"
  sleep 2
  command -v firefox >/dev/null && { firefox about:blank >/dev/null 2>&1 & }
  command -v soffice >/dev/null && { soffice --writer --norestore >/dev/null 2>&1 & }
  echo "waiting 25 seconds for the windows..."
  sleep 25
  for title in "Mozilla Firefox" "LibreOffice Writer" "Konsole"; do
    echo "=== $title"
    /usr/bin/python3 "$here/mia-atspi" outline "$title" | head -c 3000
    echo
  done
  echo "=== a screenshot as MIA takes one (Spectacle in the background; only its size is kept here)"
  spectacle --background --nonotify --fullscreen --output "$HOME/mia_look.png" >/dev/null 2>&1
  [ -s "$HOME/mia_look.png" ] && echo "screenshot: yes ($(stat -c %s "$HOME/mia_look.png") bytes)" || echo "screenshot: no"
  rm -f "$HOME/mia_look.png"
  echo "=== still running (kwin, plasmashell):"
  pgrep -l kwin_wayland; pgrep -l plasmashell
} > "$out" 2>&1
cp "$out" "$here/" && sync && echo "SAVED to the stick: hands_result.txt" || echo "Couldn't save to the stick; it's at $out"
