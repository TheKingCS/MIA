---
id: K-0753
kind: lesson
title: Where-is questions about the house are not inventory lookups
status: confirmed
by: claude
created: 2026-12-13T00:46:51+00:00
concerns: core/assistant_turn.py, core/house_fixes.py, core/water_system.py, core/stock_lookup.py
from: commit:6bba0e91
---
The plumbing sweep found where is my water shut off valve answered by stock_lookup.where_is as an item missing from his inventory, because _WHERE_IS matched any where is my X. A house part (shutoff, panel, meter, septic tank) is a fixed place, not a kept thing, so _WHERE_IS now steps aside for them and house_fix answers. Also: outdoor faucets and well tanks already lived in water_system, so their new rows went there rather than into house_fixes.
