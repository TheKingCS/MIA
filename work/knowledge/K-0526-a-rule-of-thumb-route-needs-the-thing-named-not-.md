---
id: K-0526
kind: lesson
title: A rule of thumb route needs the thing named, not just a shared word
status: confirmed
by: claude
created: 2026-12-02T08:43:31+00:00
concerns: core/house_sums.py, core/maintenance_said.py, core/shop_sums.py, core/more_sums.py, core/assistant_turn.py
from: file:tests/test_review_of_the_house_and_land_sweeps.py, commit:a82557f4
---
The fresh review of the house and land sweeps (2026-12-02) found that a route or table keyed on one shared word catches other things that use it: "mix ratio" sent epoxy, hummingbird nectar and concrete to two-stroke oil; "air filter" sent a car's and a mower's to the furnace answer; "oil" sent olive oil to a car's interval; "gravel" sent a fish tank to a driveway; "wire for 30 amps" sent a car fuse to house wiring; "trees per acre" meant only an orchard. How to build one: require the thing the rule is about (an engine, a furnace, a house circuit, fruit) in the words, list the lookalikes it must refuse in a negative lookahead, and order a table most exact first (replacing before servicing, bar oil and gear oil before engine oil). Numbers too: drop thousands commas before reading ('1,000 foot' had been 0), read a quote mark as inches, a depth in feet, a width and length said in words, 'N walls' as a count, a foundation's footprint as its perimeter of wall, and fractions of an acre.
