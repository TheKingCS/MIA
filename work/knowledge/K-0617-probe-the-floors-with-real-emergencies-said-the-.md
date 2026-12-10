---
id: K-0617
kind: test-procedure
title: Probe the floors with real emergencies said the everyday way, through whole turns
status: confirmed
by: claude
created: 2026-12-10T19:50:16+00:00
concerns: core/first_aid_floor.py, core/safety_floor.py, core/talk_it_out.py, tests/test_first_aid_floor_never_misses.py, tests/test_safety_floor.py
from: commit:046fd965
---
2026-12-10: 40 real emergencies phrased casually ('I can't catch my breath', 'my water broke', 'I'm throwing up blood', 'I feel like ending it all') found 18 reaching nothing at first_aid_floor, one saved as a note by the quick-note path, and a crisis line reaching the model. Probe first_aid_floor.kinds AND whole turns (tools/turn_probe), since core/safety_floor runs separately and before it. The crisis reply used to end the turn, so a heavy bleed said in self-harm words got no bleeding steps; talk_it_out now puts the first-aid steps first, then the crisis words. New kinds: eye, labor, urgent (no CPR line). Narrow false alarms only by exact everyday words (_FIGURE, or the alternative itself).
