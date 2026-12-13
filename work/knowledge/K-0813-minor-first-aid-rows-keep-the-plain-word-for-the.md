---
id: K-0813
kind: lesson
title: Minor first-aid rows: keep the plain word for the older row
status: confirmed
by: claude
created: 2026-12-13T22:27:06+00:00
concerns: core/fix_rules.py, core/assistant_turn.py, tests/test_minor_first_aid_sweep_two.py
from: commit:a4712064
---
A second round of minor first aid went into fix_rules as MINOR_TWO, checked first. Its cut row at first matched any cut, which took the older question how do I clean a cut away from its own answer; an older sweep test caught it. The new row now needs small, little or minor before cut (scrapes and grazes alone are fine). Each answer ends with when it is not minor any more, and tests pair the new rows with real emergencies in the same words (a spider bite with trouble breathing, a dog bite that will not stop bleeding, a hook in the eye) to show the safety floor still answers those first.
