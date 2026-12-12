---
id: K-0707
kind: lesson
title: Water sweep two: older reviews decide some questions stay the model
status: confirmed
by: claude
created: 2026-12-12T07:57:39+00:00
concerns: core/offgrid_rules.py, core/water_filter.py
from: commit:5eb162fa
---
The 2026-12-02 review decided rainwater for the garden is never offgrid_rule; a new WATER row broke that and a mosquito row dropped the older answer safety line about drinking water. Both rows were removed. Before adding a row, grep the tests for the question too, not only the modules.
