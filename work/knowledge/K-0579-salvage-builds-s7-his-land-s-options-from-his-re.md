---
id: K-0579
kind: implementation
title: Salvage builds S7: his land's options from his records
status: confirmed
by: claude
created: 2026-12-10T05:36:09+00:00
concerns: core/land_options.py, core/improvise.py, core/assistant_turn.py
from: commit:b0141091, dec:DEC-0310
---
core/land_options.land_options(records, roof) reuses the builds' sums rather than its own: water_sums.suction_limit and by_hand_gpm for the well, hydro_power.watts (half the creek, a tenth lost to the pipe) and water_sums.ram_pump (50 ft lift as the example) for the creek, wind_sums.month_kwh for a 6 ft rotor (nothing below 7 mph), water_sums.roof_gallons per inch, solar_heat.rise_f for the sun. say(context) reads improvise.land_records and water.roof_sqft. The route takes no words (flag False) and is anchored to whole questions about his land, so 'how many acres do I need' stays land_needed's.
