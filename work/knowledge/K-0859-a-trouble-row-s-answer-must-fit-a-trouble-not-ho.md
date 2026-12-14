---
id: K-0859
kind: lesson
title: A trouble row's answer must fit a trouble, not how to build the thing
status: confirmed
by: claude
created: 2026-12-14T22:25:39+00:00
concerns: core/shop_facts.py, core/assistant_turn.py
from: commit:ff2ac9de
---
Sweep 37 (2026-12-14): a leaning retaining wall, a clogged culvert and a rotting shed floor reached shop_facts' build answers (how to build a retaining wall, install a culvert, frame a shed floor), which read as answers but don't say what to do now. New OUTDOOR rows answer the trouble, with a leaning wall over 3 ft sent to an engineer. A cracked foundation was kept off the patch-a-crack row. Sweep 24's test had pinned the shed door's wrong (sliding barn door) answer; it now expects the shed door's own.
