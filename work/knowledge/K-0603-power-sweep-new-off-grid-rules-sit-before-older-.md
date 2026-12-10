---
id: K-0603
kind: implementation
title: Power sweep: new off-grid rules sit before older ones, so check their overlap
status: confirmed
by: claude
created: 2026-12-10T14:04:37+00:00
concerns: core/offgrid_rules.py
from: commit:f4faef31
---
The power rules went into core/offgrid_rules.RULES ahead of the gasoline-storage rule; the first draft of the generator-fuel rule (gas ... generator) took "how should I store gasoline for my generator". It now needs a burn question (how much gas ... use/burn). A new rule early in RULES needs a test that the older rules after it still answer their own questions. The inverter battery answer is worked out in _inverter_bank: watts over 12/24/48 V at 90% efficiency, and 100 Ah lithium batteries at 100 A BMS each.
