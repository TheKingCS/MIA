---
id: K-0587
kind: implementation
title: The creek generator walkthrough; all seven salvage builds now staged
status: confirmed
by: claude
created: 2026-12-10T07:26:36+00:00
concerns: core/salvage_hydro_path.py, core/hydro_power.py, core/self_reliance.py
from: commit:e016a0b9, dec:DEC-0310
---
core/salvage_hydro_path.py completes the staged walkthroughs for every salvage build (water, wind, filter, rocket stove, solar heater, pedal, creek), all in self_reliance's power area. Its first stage won't finish until the water's rights have been asked, beside the counted fall and flow. Its lesson quotes 10 gpm at 20 ft on a cup wheel as about 19 W and 0.45 kWh a day; tests tie that to hydro_power.watts and kwh_a_day, and 2.31 ft a psi to water_sums.FT_PER_PSI.
