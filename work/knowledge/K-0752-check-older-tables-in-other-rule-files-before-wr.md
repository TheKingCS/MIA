---
id: K-0752
kind: lesson
title: Check older tables in other rule files before writing a new row
status: confirmed
by: claude
created: 2026-12-13T00:15:09+00:00
concerns: core/craft_rules.py, core/equipment_rules.py, core/assistant_turn.py
from: commit:82110071
---
The chainsaw sweep wrote rows for adjusting a carburetor and milling with a chainsaw that equipment_rules.ENGINE and an older craft_rules row already answered; the small engine and woodworking sweep tests caught it. Widen the older row or route the new phrasing to its tool instead of duplicating, and grep every core/*_rules.py for the topic first.
