---
id: K-0892
kind: lesson
title: Fall garden sentences: most of the fall was unanswered, and the normal ones need saying
status: confirmed
by: claude
created: 2026-12-15T12:34:22+00:00
concerns: core/crop_growing.py, core/kitchen_making.py, core/assistant_turn.py
from: commit:d442c313c7931e10e18f07131b413ce62baa21ec
---
Sweep 70 found 24 of 30 fall garden and storage statements went to the model; crop_growing's rows were mostly spring and summer. Several fall troubles are normal (garlic up in fall, brown asparagus ferns, rhubarb and herbs dying back, sinking raised beds), so each answer opens by saying so. Sweet potatoes are excluded from crop_growing (its RULES has a None row for them), so their storage row went to kitchen_making's STORAGE.
