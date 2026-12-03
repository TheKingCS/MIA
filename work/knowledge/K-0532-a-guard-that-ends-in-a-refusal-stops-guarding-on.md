---
id: K-0532
kind: lesson
title: A guard that ends in a refusal stops guarding once the case is answered
status: confirmed
by: claude
created: 2026-12-03T04:47:05+00:00
concerns: core/assistant_plan_actions.py, core/build_calcs.py
from: commit:43854a0b
---
The materials reply refused barbed and electric fences (`_OTHER_FENCE` returned None), and that refusal had been doing a second job: it kept inventory, purchase and price questions about wire away from the list. When the farm fence calculator (core/build_calcs.farm_fence) began answering those fences, a new early branch for farm-fence wire returned its list before the older guards (`_NOT_MATERIALS`, the is-it-a-question check) ran, so 'how much barbed wire did I buy' and 'how many rolls do I have' got a material list. The fix put the same guards, plus wire-specific ones (`_NOT_FARM`: have, left, bought, price, charger), in front of the new branch. Lesson: when a case that used to be refused gets an answer, every early return added for it has to pass the guards the refusal sat behind; probe the past-tense, inventory and price forms of the question. Also: a length parser that takes the first 'N ft' reads a fence's height as its run; take the longest length, count mile fractions, and keep a spacing ('12 ft apart') out.
