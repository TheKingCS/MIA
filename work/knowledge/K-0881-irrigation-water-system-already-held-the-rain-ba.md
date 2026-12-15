---
id: K-0881
kind: lesson
title: Irrigation: water_system already held the rain barrel and the hydrant
status: confirmed
by: claude
created: 2026-12-15T07:28:58+00:00
concerns: core/water_system.py, core/crop_growing.py, core/assistant_turn.py
from: commit:656f62550aace223d60bf5663b4104c72c51fd9b
---
Sweep 59 wrote a smelly-rain-barrel row and a leaking-hydrant row before finding water_system's 'Keeping rain barrel water fresh' and 'A frost-free hydrant keeps its valve...' rows, the second of which already covers a leaking or running hydrant (sweep 29's test caught it). Both duplicates were removed and the old rows widened or routed. Lesson: grep water_system (and its WELL_THREE) for any outdoor water noun before writing one.
