---
id: K-0883
kind: lesson
title: An old sweep's 'None' is a snapshot, not a rule
status: confirmed
by: claude
created: 2026-12-15T08:03:48+00:00
concerns: core/equipment_rules.py, tests/test_mixed_day_sweep_twelve.py
from: commit:3b244f52c1a8b9b85ca9d6bf9196a1ed37406ed3
---
Sweep 61 added a baler-knots row and sweep twelve's test failed: it listed "my baler won't tie" as None among 'nearby questions keep the answers they had'. That was the state then, not a decision to leave balers unanswered, so the snapshot now expects the new answer, marked with the sweep that changed it. A snapshot that says an answer must stay a particular other answer is different: read why before changing it. Also: 'the trailer brakes aren't working' had reached truck_facts' failing-brakes-while-driving answer; equipment_rules now answers it first.
