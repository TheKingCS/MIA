---
id: K-0818
kind: lesson
title: A how-to about a fault that still gives water is not the no-water emergency
status: confirmed
by: claude
created: 2026-12-14T00:25:26+00:00
concerns: core/home_trouble.py, core/water_system.py, core/assistant_turn.py
from: commit:2da825c3
---
In a water sweep, how do I fix a pressure tank thats waterlogged got home_trouble's no-water steps (fill jugs from the tank first), because the well trouble pattern held pressure tank ... waterlogged. A waterlogged tank still gives water; the alternative came out and water_system's WELL_THREE answers the fix. home_trouble runs before the code routes, so a route alone could not fix it. Also: how often should I change my water filter went to maintenance_how_often, which matched a garden bed's watering task by the word water; a route to water_rule now comes first. A general bleach-for-drinking-water row must stay off wells, cisterns and a said amount of gallons, which bleach_for_water works out exactly.
