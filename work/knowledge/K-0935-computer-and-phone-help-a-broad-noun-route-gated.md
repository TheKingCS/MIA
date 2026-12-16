---
id: K-0935
kind: lesson
title: Computer and phone help: a broad noun route gated by its table
status: confirmed
by: claude
created: 2026-12-16T13:04:03+00:00
concerns: core/tech_help.py, core/assistant_turn.py, core/calm_checks.py
from: commit:ea49c275, dec:DEC-0314
---
tech_help is a middle-of-sentence route (named in test_route_anchors PREFIX_ROUTES) that fires on any device noun, and falls through unless core/tech_help answers. Its words had to be narrowed: plain "charge" caught "what should I charge for my time", "printer" caught 3d printers, and "what can I print/make" belongs to the making routes. "Excel is not responding" had reached the unconscious-person floor; core/calm_checks now sends a program or device to FROZEN_PROGRAM, never a person.
