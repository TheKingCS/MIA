---
id: K-0555
kind: lesson
title: Read a VM desktop test's screenshots, not only its checks
status: confirmed
by: claude
created: 2026-12-09T06:16:08+00:00
concerns: os/Containerfile, .github/workflows/mia-os-vm.yml
from: commit:31207d2, dec:DEC-0304
---
D9's checks said yes for several runs while every screenshot from the Plasma login on was the same frozen frame: the checks talk to Plasma over D-Bus and the session's services, which can answer while nothing is drawn. The cause was the test's own relogin. Run 48193151401, after the fix, drew the desktop and also showed Fedora's Welcome Center over it, which no check would have caught; it is now hidden at login in os/Containerfile.
