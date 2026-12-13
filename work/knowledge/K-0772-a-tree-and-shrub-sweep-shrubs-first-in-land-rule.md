---
id: K-0772
kind: lesson
title: A tree and shrub sweep: SHRUBS first in land_rules, routed before prune_when
status: confirmed
by: claude
created: 2026-12-13T06:42:12+00:00
concerns: core/land_rules.py, core/assistant_turn.py
from: commit:1bcbaaf7
---
Yard trees and shrubs sent 26 of 40 questions to the model, and when should I prune shrubs or hydrangeas reached orchard.prune_when, which asked which fruit. SHRUBS in land_rules is checked first and its route sits before prune_when (fruit trees stay there). Two rows first stole older answers: a planting-time row took when to plant trees and when to graft (now shrubs, bushes and hedges only), and a feeding row took fertilizing fruit trees (now excludes fruit words).
