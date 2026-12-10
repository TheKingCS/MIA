---
id: K-0574
kind: implementation
title: Salvage builds S5: a solar water heater from an old tank, judged in degrees
status: confirmed
by: claude
created: 2026-12-10T04:56:44+00:00
concerns: core/solar_heat.py, core/salvage_parts.py, core/improvise.py
from: commit:e7b53bf3, dec:DEC-0310
---
core/solar_heat.rise_f: glass sq ft / 10.764 x clear-day kWh/m2 (6 summer, 3 winter) x what the collector keeps (0.45 batch heater in a glazed insulated box with reflectors, 0.30 bare drum or glazed radiator) x 3412 BTU, over gallons x 8.34 lb. A 40 gal tank under 16 sq ft rises about 41F on a clear summer day, matching what batch heaters report. Safety stops in code: T&P relief valve (never seal a heated tank), scald above 120F with a mixing valve, weight for his gallons, frost, tempered glass. What went wrong: sp.find read 'solar water heater' as the water_heater_tank part, so HEAT's phrase is removed before finding parts; and 'is solar water heating worth it' was taken until improvise.RIGGING was required.
