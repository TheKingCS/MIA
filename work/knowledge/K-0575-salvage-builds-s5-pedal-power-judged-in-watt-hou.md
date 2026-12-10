---
id: K-0575
kind: implementation
title: Salvage builds S5: pedal power judged in watt-hours
status: confirmed
by: claude
created: 2026-12-10T04:59:57+00:00
concerns: core/pedal_power.py, core/improvise.py, core/assistant_turn.py
from: commit:ac6e13c2, dec:DEC-0310
---
core/pedal_power.rig_pedal: 75 W kept up for an hour, 60% reaching the battery (45 Wh); the back wheel at 250 rpm on 26 in; cut-in from core/wind_sums.cut_in_rpm, aimed 1.3x above so an easy pace charges; roller or pulley size = 26 x 250 / target rpm. A car alternator is told it spends 30 to 50 W of the rider's 75 on its own field; a dynamo-only answer skips the hour's watt-hours (3 W). The route is broad (any bike or pedal word) but gated on rig_pedal answering, which refuses pumps and water (rig_water's), cost and repairs.
