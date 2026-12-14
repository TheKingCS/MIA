---
id: K-0853
kind: lesson
title: A tool trouble row should name the tool, not a word it shares
status: confirmed
by: claude
created: 2026-12-14T19:52:16+00:00
concerns: core/shop_facts.py, core/craft_rules.py, core/assistant_turn.py
from: commit:b44a5197
---
Sweep 31 (2026-12-14): the welding row first heard any 'rod ... stuck', which took 'my fishing rod is stuck'; it now needs a welder, a welding rod or an electrode. Seven of the seventeen misses already had answers in shop_facts or craft_rules that no route reached, so check every table before writing a row. A hot extension cord gets the shop answer; a smoking one stays the fire floor's.
