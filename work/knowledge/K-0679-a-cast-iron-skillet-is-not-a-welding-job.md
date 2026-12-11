---
id: K-0679
kind: lesson
title: A cast iron skillet is not a welding job
status: confirmed
by: claude
created: 2026-12-11T22:39:41+00:00
concerns: core/shop_facts.py
from: commit:c91b6f29
---
Metalwork sweep: a new cast-iron welding row in shop_facts took "how do I weld a crack in a cast iron skillet", which test_hundred_twenty_seventh_sweep keeps away from shop answers (cookware has its own). Fix: a lookahead excluding skillets, pans, pots, dutch ovens, griddles and cookware. Also: galvanized warns of zinc fume fever, and cleaning before welding warns never to use brake cleaner (phosgene).
