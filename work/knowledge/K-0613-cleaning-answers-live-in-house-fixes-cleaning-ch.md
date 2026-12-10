---
id: K-0613
kind: implementation
title: Cleaning answers live in house_fixes.CLEANING, checked before _NOT_HOUSE
status: confirmed
by: claude
created: 2026-12-10T18:11:55+00:00
concerns: core/house_fixes.py, core/first_aid_floor.py, core/assistant_turn.py, tests/test_cleaning_sweep.py
from: commit:e61feaa2
---
Cleaning sweep 2026-12-10: 13 cleaning rows plus the bleach no. house_fix excludes vehicles and animals (_NOT_HOUSE), but sap off a truck or skunk on a dog is cleaning, so CLEANING is checked first (after the hot-electric line). The bleach row names chlorine gas, chloramine and chloroform and what to do if already mixed. Probing the exposure side found 'I mixed bleach and vinegar and I feel sick and dizzy' quiet at the floor; the poison kind now takes mixed chemicals or breathed-in fumes with a symptom, and its reply starts with fresh air. Asking about mixing stays a plain question, never the floor.
