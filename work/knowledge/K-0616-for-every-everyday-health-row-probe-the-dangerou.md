---
id: K-0616
kind: test-procedure
title: For every everyday-health row, probe the dangerous version against the floor
status: confirmed
by: claude
created: 2026-12-10T19:23:24+00:00
concerns: core/body_sums.py, core/first_aid_floor.py, tests/test_illness_sweep.py
from: commit:5552ff79
---
Illness sweep 2026-12-10: writing rows for headaches and Tylenol, a probe of their dangerous versions found 'I have the worst headache of my life' (a possible brain bleed) and 'I took too much tylenol' (an overdose that feels fine for a day) quiet at the floor. The stroke kind now takes a worst-ever, thunderclap or sudden severe headache (typed 'ive' too); the poison kind takes too much of a named medicine. Asking 'how much tylenol is too much' stays a question. Each health row ends with when it's a doctor's, medicines as the label says, and 'your emergency number', never a country's.
