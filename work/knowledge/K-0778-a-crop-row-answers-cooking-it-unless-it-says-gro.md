---
id: K-0778
kind: lesson
title: A crop row answers cooking it unless it says growing
status: confirmed
by: claude
created: 2026-12-13T08:38:39+00:00
concerns: core/kitchen_making.py
from: commit:353c929e
---
In core/kitchen_making.py the GRAIN table had a bare quinoa row about growing it, so "how do I cook quinoa?" got sowing depth and spacing. The third cooking sweep gave it a look-ahead that skips cook, make, boil and rinse, and put a cooking row in COOKING (checked last). The same sweep found an older test that keeps vegetable broth with the model: a stock row must name chicken or turkey, not any broth. Run all sweep tests, not just the new one: older sweeps carry the negative cases.
