---
id: K-0711
kind: lesson
title: General signal and pace rows need lookaheads for their specific siblings
status: confirmed
by: claude
created: 2026-12-12T09:32:29+00:00
concerns: core/woods_rules.py, tests/test_navigation_sweep.py
from: commit:bbb8c877
---
In the navigation sweep, the general signalling-for-help row caught the ground-to-air question, and the pace count row caught ranger beads. A leading negative lookahead for the specific subjects (plane, mirror, whistle, fire; ranger, beads) let the specific rows answer. test_navigation_web, test_navigation_module and test_web_push fail in the cloud container without any change (a missing library).
