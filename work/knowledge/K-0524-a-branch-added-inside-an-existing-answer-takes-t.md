---
id: K-0524
kind: lesson
title: A branch added inside an existing answer takes that answer's old questions too
status: confirmed
by: claude
created: 2026-12-02T02:52:12+00:00
concerns: core/butchering.py, core/firewood.py, core/garden_facts.py, core/solar_size.py, core/livestock_sums.py, core/homestead_estimates.py
from: commit:55fd6504, file:tests/test_review_of_sweeps_thirty_four_to_eight.py
---
The fresh review of sweeps 34 to 38 (2026-12-01) found nine answers taking questions they shouldn't, and most were one shape: a new branch put inside a tool that already answered something, keyed on one common word. smoke_time branched on 'wood', so 'how long do I smoke a pork butt with hickory wood?' lost its done temperature to the woods list; say_species on 'season', so 'a cord of seasoned oak' lost its weight; steer_cost on 'keep'; well_cost on 'how deep'; solar_size on 'sq ft', so 'solar for a 2000 sq ft house' asked for an array size. And a food-safety answer was keyed on 'eggs' with a short list of dishes left out, so yolks, cracked, raw and boiled eggs got fresh eggs' keeping. How to add one: key the branch on the question's whole shape ('what/which wood', 'how long ... season'), never one word the old questions also use; for a safety answer, list what must be true (eggs whole in the shell) and refuse the rest. Then run the old questions the tool already answered through it, not only the new ones (tests/test_review_of_sweeps_thirty_four_to_eight.py).
