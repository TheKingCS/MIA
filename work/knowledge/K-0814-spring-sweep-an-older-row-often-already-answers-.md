---
id: K-0814
kind: lesson
title: Spring sweep: an older row often already answers, so check before adding
status: confirmed
by: claude
created: 2026-12-13T22:57:26+00:00
concerns: core/animal_facts.py, core/equipment_rules.py, core/house_fixes.py, core/land_rules.py, core/crop_growing.py, core/assistant_turn.py
from: commit:366f82f6
---
A homestead spring sweep added SPRING_* tables in five modules, each checked first. Two of the new rows (honey supers, kidding prep) took questions older sweeps had already answered, and the run-all caught it; they were dropped and the older rows kept, with the kidding row widened to hear what do I need for kidding. Checking a miss against every candidate table first finds rows that only lack a route (a cold frame, dividing perennials, gutters, the coop, fertilizing fruit trees). Prep rows for a birth must not take a labor question: the what do I need for lambing and kidding alternatives exclude stuck, help, now, labor and pushing.
