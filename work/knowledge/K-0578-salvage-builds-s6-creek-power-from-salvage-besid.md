---
id: K-0578
kind: implementation
title: Salvage builds S6: creek power from salvage, beside the rule of thumb
status: confirmed
by: claude
created: 2026-12-10T05:33:32+00:00
concerns: core/hydro_power.py, core/improvise.py, core/assistant_turn.py
from: commit:10c5b7fe, dec:DEC-0310
---
core/hydro_power.rig_hydro: 0.1886 W per gpm per ft, times 0.50 (nozzle on a cup wheel), 0.40 (pump as turbine) or 0.25 (water wheel, under 10 ft); half the measured flow taken; the smallest pipe up to 4 in losing at most 10% of the fall (Hazen-Williams, schedule 40, 3 and 4 in added); a cup wheel's rpm from the jet's 8.02 sqrt(H) at 0.46; generators judged by core/wind_sums.cut_in_rpm. Routing: core/power_sums.micro_hydro already answered 'how much power from my creek' (the hundred-third sweep), so rig_hydro answers only with a build word or a salvaged generator (BUILDING), and its route sits before micro_hydro's. The pipe's pressure stop is left out under 10 ft (no pipe) and said in general when the fall isn't known.
