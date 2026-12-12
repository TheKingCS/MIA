---
id: K-0719
kind: lesson
title: Bike rows need a bike, and rig_pedal takes any bike sentence
status: confirmed
by: claude
created: 2026-12-12T12:36:57+00:00
concerns: core/equipment_rules.py, core/assistant_turn.py, core/pedal_power.py
from: commit:c3887730
---
equipment_rule is checked for chainsaws, tractors and trucks too, so a bike row keyed on chain, brakes, rim or seat alone would answer a chainsaw chain or a truck brake. Each BIKE row names bike or bicycle (spokes and derailleurs excepted). rig_pedal routes any sentence with bike in it and returns None for repairs, so a bike route has to sit ahead of it, like the greenhouse-from-old-windows route sits ahead of the salvage routes.
