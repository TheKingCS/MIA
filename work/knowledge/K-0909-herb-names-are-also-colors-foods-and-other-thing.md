---
id: K-0909
kind: lesson
title: Herb names are also colors, foods and other things
status: confirmed
by: claude
created: 2026-12-15T20:22:26+00:00
concerns: core/crop_growing.py
from: commit:55ccc01eb112e53992cadf92179bc6ce7c4352bd
---
Sweep 87's herb rows needed guards where the herb's name means something else: 'bay' is a horse's color and a window, and 'scale' a bathroom scale, so the scale-on-bay row skips horse, window and weighing words. Nearby checks also tried mint ice cream, dill pickles, rosemary bread, tarragon vinegar and chamomile tea; the rows key on a trouble word (rust, bolting, woody, flopping) so the foods pass by.
