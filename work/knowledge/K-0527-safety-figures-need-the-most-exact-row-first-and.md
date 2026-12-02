---
id: K-0527
kind: lesson
title: Safety figures need the most exact row first and a refusal for every lookalike
status: confirmed
by: claude
created: 2026-12-02T09:28:08+00:00
concerns: core/kitchen_sums.py, core/canning_times.py, core/money_math.py, core/power_sums.py, core/assistant_turn.py
from: file:tests/test_review_of_the_kitchen_power_and_money.py, commit:6f552643
---
The fresh review of the kitchen, power and money sweeps (2026-12-02) found that a table of safety figures checked in the wrong order gives a wrong safe answer: ground poultry matched the ground-meat row (160 F, not 165), a stuffed chop the chop row (145, not 165), tuna steak the beef row. Order such a table most exact first (stuffed, ground poultry, organ meats, game before their kinds) and test each lookalike. A route on a safety figure must refuse the questions that share its words but ask another temperature: incubating, storing, thawing, a coop in winter, an oven's setting ('roasted at'). Canning: a 'water bath' question always says 'water', so a raw-pack exception keyed on the word 'water' never fired; key it on 'packed in water', and refuse a tested food mixed with anything else (tomatoes with peppers, roasted, diced). For sums: catch OverflowError and RecursionError and cap the length, refuse numbers that only look like sums (phone numbers, dates, 24/7, a 2x4), read 5k and 2% a month, count every load and every panel, and never compute an answer for a question about the past.
