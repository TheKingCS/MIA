---
id: K-0581
kind: implementation
title: Salvaged parts that can kill say their dangers first
status: confirmed
by: claude
created: 2026-12-10T06:36:09+00:00
concerns: core/salvage_parts.py, core/assistant_turn.py
from: commit:32d3cad2, dec:DEC-0310
---
core/salvage_parts.card puts 'Careful first' right after what a part is when extras['danger_first'] is set (a microwave oven's transformer: 2,000 V, a capacitor that holds a lethal charge, beryllium in the magnetron; lithium cells: fire without a BMS). Solar panels got their own kind 'panel' so the wind, pedal and creek tools, which judge every 'generator' by its rpm, never judge a panel. 'starters?' alone matched a sourdough or fire starter, so only 'starter motor' or a car's starter is the part. A second salvage_part route takes questions that name the part first ('what can I use laptop batteries for?').
