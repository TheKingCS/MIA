---
id: K-0874
kind: lesson
title: Sweep 52: solar, battery and generator troubles said as they are
status: confirmed
by: claude
created: 2026-12-15T04:40:03+00:00
concerns: core/offgrid_rules.py, core/truck_facts.py, core/assistant_turn.py
from: commit:7d49e59adc4c4f560d09d08b7d275a74d8312023
---
A dirty solar panel row I added duplicated POWER's 'Cleaning solar panels' row: my grep for clean...panels used a regex the source's own escaping didn't match, so an older test caught it. Grep the plain noun ('solar panels') and read every row it finds. A panel shade row must say 'solar' or 'panels are shaded', or fence panels in the shade get a solar answer. Chewed solar wire is shut down (panels covered, PV off first) before it's touched.
