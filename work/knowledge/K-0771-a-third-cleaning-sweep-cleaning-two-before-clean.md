---
id: K-0771
kind: lesson
title: A third cleaning sweep: CLEANING_TWO before CLEANING
status: confirmed
by: claude
created: 2026-12-13T06:15:35+00:00
concerns: core/house_fixes.py, core/assistant_turn.py
from: commit:5ed3db25
---
Household cleaning sent 26 of 40 questions to the model; cleaning a ceiling fan got installing one and a kettle got the coffee maker. CLEANING_TWO runs before CLEANING. A pet odor row first took a skunk smell on a dog (now it needs pet, dog or cat directly before odor and excludes skunk), and a stove top row took a glass stove top (it excludes glass).
