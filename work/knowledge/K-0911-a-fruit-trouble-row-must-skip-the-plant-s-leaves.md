---
id: K-0911
kind: lesson
title: A fruit trouble row must skip the plant's leaves and vines
status: confirmed
by: claude
created: 2026-12-15T21:23:56+00:00
concerns: core/crop_growing.py, core/assistant_turn.py
from: commit:4be85bb58f94693780576924ccfa35bdad53af2b
---
Sweep 89's fruit rows ('cucumbers turned yellow', 'pumpkins are pale', 'zucchini is shriveling') first matched 'the cucumber leaves are yellow' and 'the pumpkin leaves have white powder', which are leaf troubles with other answers. Each now skips leaf, leaves, powder, mildew, vines, plants, flowers and stems, and the pale row skips pie, bread and latte. A new route also took 'rotting at the end' from sweep 35's blossom end rot route; only 'the tip' is routed now.
