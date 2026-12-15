---
id: K-0894
kind: lesson
title: 'Came off the track' was a barn door for anything
status: confirmed
by: claude
created: 2026-12-15T13:22:03+00:00
concerns: core/shop_facts.py, core/craft_rules.py, core/assistant_turn.py
from: commit:899ed5717e19982c8cf8063faee4d9a24dac770f
---
Sweep 72 found 'the zipper came off the track' answered with how to rehang a barn door: shop_facts' barn door row had a bare 'came off the track' alternative that also took trains and conversations. It now needs a door, slider, gate or 'it' before it, and the zipper row hears 'off the track'. A bare verb phrase in an alternative reaches every noun.
