---
id: K-0655
kind: lesson
title: Orchard sweep two: land_rules rows first; probe files before probing
status: confirmed
by: claude
created: 2026-12-11T12:12:07+00:00
concerns: core/land_rules.py, core/assistant_turn.py
from: commit:e51f6d6c
---
Twenty-two rows at the top of land_rules.RULES with one strict land_rule route and a grow_rule route for a soil's pH. What went wrong: a first probe ran 30 minutes and was killed because a mistyped cat > path (outside the scratchpad, without its heredoc) waited on stdin and the probe file was never written; no MIA bug. Check the probe file exists before running turn_probe. A fig in winter stays offgrid_rules.WINTER's (the grow-figs row excludes winter words).
