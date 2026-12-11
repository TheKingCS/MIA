---
id: K-0678
kind: lesson
title: A battery bank in the cold is not a drawer of AAs
status: confirmed
by: claude
created: 2026-12-11T22:12:31+00:00
concerns: core/offgrid_rules.py
from: commit:02363442
---
Off-grid power sweep two: "how do I keep batteries warm in winter" was answered by PREPARE row on storing household batteries. Fix: a POWER table in offgrid_rules checked before WINTER and PREPARE, with its cold-battery row excluding car, truck, phone and AA so those keep their own answers. Backfeeding is refused with the safe ways named; LiFePO4 is never charged below freezing.
