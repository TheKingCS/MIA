---
id: K-0817
kind: lesson
title: Rare is a doneness, not raw; a mold row must not take a storage question
status: confirmed
by: claude
created: 2026-12-14T00:17:32+00:00
concerns: core/kitchen_sums.py, core/kitchen_making.py, tests/test_food_safety_sweep.py
from: commit:2e2551d2
---
In a food safety sweep, kitchen_sums.safe_temp's _RAW pattern held the word rare, so is rare venison safe got the eaten-raw answer. Rare or pink game now goes to kitchen_making's own venison row (USDA 145 F whole cuts, 160 ground, chronic wasting disease testing); raw venison still gets the raw answer. A new moldy-bread row took how do I store bread so it doesnt mold from the baking sweep; a leading lookahead keeps store, keep, prevent, stop, doesnt and from off it.
