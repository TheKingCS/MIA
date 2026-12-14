---
id: K-0856
kind: lesson
title: A bare 'stove' can be the kitchen's: wood heat rows say wood stove
status: confirmed
by: claude
created: 2026-12-14T21:06:44+00:00
concerns: core/offgrid_rules.py, core/assistant_turn.py
from: commit:4ae9dd0c
---
Sweep 34 (2026-12-14): the stove smell row first heard any 'stove ... smells', which a kitchen stove shares, so it now needs a wood stove, fireplace or chimney and never gas. Wet and hissing wood already had woods_rules' answer and a stuck maul only craft_rules' general maul row: route each to the table whose answer fits, checked with the tool itself. A stove burning too hot and smoke smelled in the house were left with the fire floor on purpose.
