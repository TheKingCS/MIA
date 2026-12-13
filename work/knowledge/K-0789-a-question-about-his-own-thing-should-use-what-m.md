---
id: K-0789
kind: lesson
title: A question about his own thing should use what MIA keeps of it
status: confirmed
by: claude
created: 2026-12-13T11:51:50+00:00
concerns: core/water_system.py, core/improvise.py
from: commit:e0149ee2
---
In the home water sweep an older test kept "how deep is my well?" unrouted. MIA keeps his well water level (land.well_depth_ft, via set_preparedness), so the answer now goes through water_system.answer, which says that level first (as the water level, not the well depth) and then the general advice. Check for a kept setting before giving a general answer to a my-question.
