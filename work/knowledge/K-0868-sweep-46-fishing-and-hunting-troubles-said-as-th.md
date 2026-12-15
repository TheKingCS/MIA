---
id: K-0868
kind: lesson
title: Sweep 46: fishing and hunting troubles said as they are
status: confirmed
by: claude
created: 2026-12-15T01:58:29+00:00
concerns: core/woods_rules.py, core/kitchen_making.py, core/assistant_turn.py
from: commit:9ab4444aadf6f97b7b7acc4b5eabec9a7f11c51b
---
Five of 29 misses already had answers in kitchen_making or truck_facts and only needed routes; the rest became woods_rules FISH rows and kitchen_making MEAT rows. Bare sentences like 'the fish are biting' or 'the meat is in the cooler' stay with the model, so each route names the trouble words (not biting, went bad, too dry). A row about meat spoiled in a cooler says to throw it out, not trim it.
