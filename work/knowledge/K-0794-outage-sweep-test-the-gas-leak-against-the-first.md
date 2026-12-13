---
id: K-0794
kind: lesson
title: Outage sweep: test the gas leak against the first-aid floor
status: confirmed
by: claude
created: 2026-12-13T13:22:07+00:00
concerns: core/fix_rules.py, core/first_aid_floor.py
from: commit:11f1e634
---
A gas leak is caught by core/first_aid_floor.detect, not safety_floor.detect_danger (that one is the crisis floor). Outage answers that touch heat or fuel start with a plain no and say your emergency number; OUTAGE is checked after RULES so older rows keep their questions.
