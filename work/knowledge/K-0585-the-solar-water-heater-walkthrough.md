---
id: K-0585
kind: implementation
title: The solar water heater walkthrough
status: confirmed
by: claude
created: 2026-12-10T07:23:15+00:00
concerns: core/salvage_solar_heat_path.py, core/solar_heat.py
from: commit:6408b385, dec:DEC-0310
---
core/salvage_solar_heat_path.py, the fifth salvage walkthrough. Its lessons quote solar_heat's 40-gallon batch heater rising about 40°F a clear summer day and 20°F in winter, and the 120°F scald line; tests/test_salvage_solar_heat_path.py ties those to solar_heat.rise_f and SCALD_F. The relief valve and the mixing valve are one check (relief_valve) in the last stage beside the counted rise, so a rise logged before the valves are fitted doesn't finish the build.
