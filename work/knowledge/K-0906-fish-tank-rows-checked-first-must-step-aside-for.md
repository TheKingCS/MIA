---
id: K-0906
kind: lesson
title: Fish tank rows checked first must step aside for the pond
status: confirmed
by: claude
created: 2026-12-15T18:49:31+00:00
concerns: core/land_rules.py
from: commit:bb403502ca248b44f7ddd6e5f563b8ee60ee9396
---
Sweep 84 put fish trouble rows at the top of land_rules' AQUA table, which is checked before POND, and two older pond tests broke: 'the fish are dying in the pond' and 'the pond fish aren't growing' got the tank answers. Fixed with ^(?!.*\bponds?\b) on every fish row. The first drafts would also have answered a basement sump pump, cooking trout, a pot's foam, soil pH, an air mattress pump and a gas can's siphon; each got a guard and a test.
