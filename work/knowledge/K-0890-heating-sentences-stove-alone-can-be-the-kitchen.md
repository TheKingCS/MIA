---
id: K-0890
kind: lesson
title: Heating sentences: 'stove' alone can be the kitchen range
status: confirmed
by: claude
created: 2026-12-15T11:27:01+00:00
concerns: core/offgrid_rules.py, core/assistant_turn.py
from: commit:3593b51a3568a5a1938358d5bd6f4a4401ce7b0f
---
Sweep 68 kept 'the stove is too hot' with the model and wrote the overfiring row for 'wood stove' only, and narrowed the cracked-firebox row from any 'stove' to firebox, fire bricks or wood stove, because 'the stove top is cracked' is a kitchen glass top. A plain 'stove' needs a wood word beside it before a wood stove answer fits.
