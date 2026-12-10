---
id: K-0573
kind: implementation
title: Build a windmill from salvage: a staged program on core/paths
status: confirmed
by: claude
created: 2026-12-10T04:53:27+00:00
concerns: core/salvage_wind_path.py, core/paths.py, core/self_reliance.py
from: commit:2c98af28, dec:DEC-0310
---
core/salvage_wind_path.py mirrors the water walkthrough: five Stages with Lessons (steps, why, watch-outs) and Checks, counted where a number proves it (average wind mph, generator volts per 1,000 rpm spun with a drill, first-charge amps) and said otherwise. What went wrong: paths.problems flags a lesson and a check sharing an id ('an id is used twice'), so lessons got their own names (wind_measure, balancing, first_run). 'build a windmill' is both a program trigger and rig_wind's; rig_wind's own-tool route is taken first for a question, the program when he starts a course.
