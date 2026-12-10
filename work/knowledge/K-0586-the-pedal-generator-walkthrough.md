---
id: K-0586
kind: implementation
title: The pedal generator walkthrough
status: confirmed
by: claude
created: 2026-12-10T07:24:52+00:00
concerns: core/salvage_pedal_path.py, core/pedal_power.py
from: commit:139d6dbd, dec:DEC-0310
---
core/salvage_pedal_path.py, the sixth salvage walkthrough. Lessons quote pedal_power's 75 W, 45 Wh an hour and three phone charges, and the 12 V battery's 14.4 V full; the test ties them to pedal_power.hour_wh, USES and wind_sums.CHARGE_VOLTS. Check ids are prefixed (pedal_volts, pedal_amps) so they never clash with the windmill's spin_volts or a lesson id.
