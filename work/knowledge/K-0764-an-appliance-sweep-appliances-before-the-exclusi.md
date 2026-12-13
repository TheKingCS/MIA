---
id: K-0764
kind: lesson
title: An appliance sweep: APPLIANCES before the exclusion, with its own guard
status: confirmed
by: claude
created: 2026-12-13T04:57:00+00:00
concerns: core/house_fixes.py, core/assistant_turn.py
from: commit:254f893e
---
Kitchen and laundry appliances sent 24 of 40 questions to the model. house_fixes excludes fridge, oven, freezer, dishwasher and microwave words (_NOT_HOUSE) so the house rows never answer them, so APPLIANCES runs before that exclusion, like CLEANING, with its own guard (_NOT_APPLIANCE: hair, grain and blow dryers, campers, vehicles, mini and 12 V fridges). The repair-or-replace row first answered a roof: it now needs an appliance word. A warm or noisy fridge or freezer stays core/home_trouble, which runs earlier in the turn with the food-safety hours.
