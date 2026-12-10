---
id: K-0601
kind: lesson
title: Two programs may not share a word: outscore by nesting phrases instead
status: confirmed
by: claude
created: 2026-12-10T13:21:35+00:00
concerns: core/salvage_rain_path.py, core/paths.py
from: commit:05f247ac
---
Correcting the earlier rainwater entry: giving salvage_rain the plain word "rainwater" broke tests/test_hobby_programs.py (no word may start two programs; it was in Off-grid too). find_program counts every word found, so a phrase and a longer phrase inside it ("drink rainwater" and "drink rain", "rainwater safe" and "rainwater safe to drink") both score, beating Off-grid's single "rainwater". Run tests/test_hobby_programs.py with any new program.
