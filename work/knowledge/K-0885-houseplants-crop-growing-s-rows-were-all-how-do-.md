---
id: K-0885
kind: lesson
title: Houseplants: crop_growing's rows were all 'how do I' and 'why won't'
status: confirmed
by: claude
created: 2026-12-15T09:17:30+00:00
concerns: core/crop_growing.py, core/assistant_turn.py
from: commit:48ec826d947f37603df3ee3e2ed6383320e55e3a
---
Sweep 63 found crop_growing's houseplant rows (a Christmas cactus, an orchid, a leggy succulent, an overwatered plant) only heard 'how do I...' or 'why won't my...', so 'the christmas cactus won't bloom' and 'the succulent is stretching' reached nothing; each widened for the plain statement. I wrote a stretching-succulent row before finding the old 'why is my succulent leggy' row (test_indoor_growing_sweep caught it) and removed mine.
