---
id: K-0502
kind: implementation
title: Furniture plans with lettered parts and an exploded drawing
status: confirmed
by: claude
created: 2026-11-29T17:21:45+00:00
concerns: core/wood_plans.py, core/plan_library.py, web/knowledge.js
from: commit:8f8f8f92
---
core/wood_plans.py: ten plans by room, each part a box formula of width, depth and height, so one description gives the lettered parts, the cut list, what to buy (sheets by sheets_for, boards by buy_boards), steps by letter and an isometric exploded drawing worked out in core as polygons the Library page only draws. On the plans shelf as wood:<id>. A new plan is a new PLANS entry; tests/test_wood_plans.py checks it at every least/default/most size mix. Went wrong: default depths wider than their boards (depths set to actual board widths, and a part wider than its board said as edge-glued and bought that way); the spice rack top rail stood above the sides (found by the whole-range test).
