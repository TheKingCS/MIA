---
id: K-0556
kind: lesson
title: Plasma's Welcome Center starts from a kded module, not autostart
status: confirmed
by: claude
created: 2026-12-09T11:03:48+00:00
concerns: os/Containerfile, .github/workflows/mia-os-vm.yml
from: commit:925a004, dec:DEC-0304
---
Hiding /etc/xdg/autostart/org.kde.plasma-welcome.desktop did nothing: Fedora's image has no such file (the build printed 'not installed', run 48242414863) and the window still opened. Plasma 6 launches it from the kded module kded_plasma_welcome, which shows it when plasma-welcomerc has no LastSeenVersion. It is turned off for every account with [Module-kded_plasma_welcome] autoload=false in /etc/xdg/kded5rc (kded reads kded5rc, even in KF6). The VM test prints 'Welcome Center at login: shown|not shown'.
