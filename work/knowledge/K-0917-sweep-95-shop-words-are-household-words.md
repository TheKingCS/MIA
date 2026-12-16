---
id: K-0917
kind: lesson
title: Sweep 95: shop words are household words
status: confirmed
by: claude
created: 2026-12-16T00:23:14+00:00
concerns: core/craft_rules.py, core/assistant_turn.py
from: commit:2294aa834b510d3223faf7605960ad1b32ff3cd8
---
Forge, welding and metalwork statements went to the model; new rows in core/craft_rules.py answer them. The nearby check caught a kitchen tap, a punch bowl, a plot twist, a computer file and barbecue tongs getting forge answers. Tap, punch, file, twist and tongs are household words too, so those rows need a metal word (steel, stock, hole, anvil, hot) or exclude the kitchen and story words.
