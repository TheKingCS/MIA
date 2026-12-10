---
id: K-0572
kind: implementation
title: Salvage builds S4: his land fills the numbers his words leave out
status: confirmed
by: claude
created: 2026-12-10T04:51:28+00:00
concerns: core/improvise.py, core/assistant_today_actions.py
from: commit:d31f45e6, dec:DEC-0310
---
core/improvise.land_records(context) reads land.well_depth_ft, land.creek_fall_ft, land.average_wind_mph and power.battery_volts from his own settings (set through set_preparedness, each range-checked; the bank only 12, 24 or 48 V) and his town's elevation from the forecast already kept by core/weather.card (never fetched for this). rig_water and rig_wind take them as an optional records dict, so they stay pure logic for the route gate; _from_records fills only fields his words left None and the answer says 'From your records: ...' so he can correct a stale figure. A well's depth fills only a well job, a creek's fall only a creek job. Roof area was already kept (water.roof_sqft); sun is for S5's solar heating.
