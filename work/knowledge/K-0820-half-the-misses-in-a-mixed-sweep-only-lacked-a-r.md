---
id: K-0820
kind: lesson
title: Half the misses in a mixed sweep only lacked a route
status: confirmed
by: claude
created: 2026-12-14T01:22:57+00:00
concerns: core/house_fixes.py, core/assistant_turn.py, tests/test_mixed_day_sweep_two.py
from: commit:32c27bf7
---
A second mixed sweep sent 15 of 30 to the model; 6 of them (a bottle calf, jerky in the oven, a truck battery in winter, a grill grate, flies on the porch, the chimney) already had good rows and needed only a route. The rest got rows in the season tables. A muddy boots row first written as clean ... boots with mud optional would have taken any boot cleaning question; it now needs the word mud, and a test keeps clean leather boots off it.
