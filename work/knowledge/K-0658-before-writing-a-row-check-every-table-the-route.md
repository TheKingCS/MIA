---
id: K-0658
kind: lesson
title: Before writing a row, check every table the routes reach, not only the one you are adding to
status: confirmed
by: claude
created: 2026-12-11T13:27:26+00:00
concerns: core/truck_facts.py, core/equipment_rules.py, core/assistant_turn.py
from: commit:d73380f7
---
A second vehicle sweep sent 16 of 40 car questions to the model. Checking only truck_rule for each question made five look missing that equipment_rules and offgrid_rules already answered (the check engine light, an oil change, a serpentine belt, a winter car kit, checking transmission fluid); duplicate rows were written and older sweep tests caught them shadowing. Probe first and only fill what the probe lists as going to the model; widen the existing row when its table already owns the topic.
