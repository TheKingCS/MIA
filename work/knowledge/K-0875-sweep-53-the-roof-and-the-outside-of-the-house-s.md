---
id: K-0875
kind: lesson
title: Sweep 53: the roof and the outside of the house said as they are
status: confirmed
by: claude
created: 2026-12-15T05:01:53+00:00
concerns: core/house_fixes.py, core/shop_facts.py, core/assistant_turn.py
from: commit:e2fbc1cb342869470beee5a03a37e5b9f0964f3c
---
house_fixes checks SPRING_HOUSE before everything, so a broad row there catches far more than its sweep's sentences: a cracked window row first caught 'the car window is broken' and 'the window crank is broken', and a crumbling steps row caught a step stool. Each now needs the noun right before the trouble word and excludes vehicles, phones and parts. A garage door that won't open after a bang is a broken spring: the answer says not to touch it.
