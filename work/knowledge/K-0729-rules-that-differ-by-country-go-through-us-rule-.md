---
id: K-0729
kind: lesson
title: Rules that differ by country go through _us_rule, and a general term needs its subject excluded
status: confirmed
by: claude
created: 2026-12-12T16:39:45+00:00
concerns: core/money_rules.py
from: commit:3f768a4d
---
The rules and permits sweep answers zoning and permit questions with US rules only where the person lives in the US (money_rules._us_rule, else _LOCAL_ELSE pointing to their own planning office): never say one country's law as another's. Its crafts row first matched any "business license" and took "do I need a business license to sell eggs?" from the egg row; a general term (business license, permit) in a first-checked row leads with a look-ahead excluding the subjects other rows own (eggs, honey, meat, food).
