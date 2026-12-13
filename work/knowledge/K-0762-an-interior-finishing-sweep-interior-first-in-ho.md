---
id: K-0762
kind: lesson
title: An interior finishing sweep: INTERIOR first in house_fixes, lead by country
status: confirmed
by: claude
created: 2026-12-13T04:45:35+00:00
concerns: core/house_fixes.py, core/assistant_turn.py
from: commit:21c61ef5
---
Walls, paint, floors and trim sent 25 of 40 questions to the model; paint kitchen cabinets got the paint-a-room answer and strip old paint got the furniture stripping answer, which says nothing about lead. INTERIOR in house_fixes is checked first after _NOT_HOUSE. _lead_paint gives the US 1978 ban only when country_of is US. The new window row first matched window screens and glass: a look-ahead keeps those on their older rows, and the stripping row leaves furniture to craft_rule.
