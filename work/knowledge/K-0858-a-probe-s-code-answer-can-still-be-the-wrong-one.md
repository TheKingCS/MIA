---
id: K-0858
kind: lesson
title: A probe's 'code' answer can still be the wrong one: read it
status: confirmed
by: claude
created: 2026-12-14T21:56:34+00:00
concerns: core/house_fixes.py, core/assistant_turn.py
from: commit:9e8a4362
---
Sweep 36 (2026-12-14): two of the 22 answered in code were another trouble's answer: 'the toilet seat is loose' got the rocking toilet's floor bolts, and 'the outside faucet is leaking' the sink faucet's cartridge. Reading each code answer's opening caught them; new FIXTURES rows ahead of PLUMBING and RULES fixed both. The sink sprayer row names the sink or kitchen, so a paint or garden sprayer never gets it.
