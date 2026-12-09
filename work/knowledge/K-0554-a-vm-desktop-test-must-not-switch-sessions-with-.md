---
id: K-0554
kind: lesson
title: A VM desktop test must not switch sessions with the login manager running
status: confirmed
by: claude
created: 2026-12-09T00:07:39+00:00
concerns: .github/workflows/mia-os-vm.yml, tests/test_today.py
from: commit:ffb54f0, dec:DEC-0304
---
MIA OS's VM test (mia-os-vm.yml) passed every D9 check while its screenshots never showed Plasma. Its autologin has Relogin=true, so ending the MIA session (loginctl terminate-user) with the login manager running logged the person straight back in, into Plasma; restarting the login manager then killed that session but not its KWin and plasmashell, which run as user services in a lingering user manager. The next login's startplasma reused them, and they had no screen (frozen splash, black frames). Checks that read config files and D-Bus can't see this: look at the screenshots. Stop the login manager, end the sessions, then start it. Also: a test module that sets TODAY = date.today() at import fails when a suite crosses midnight; read it per test.
