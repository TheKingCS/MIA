---
id: K-0635
kind: lesson
title: Home-systems sweep
status: confirmed
by: claude
created: 2026-12-11T04:00:31+00:00
concerns: core/house_fixes.py, core/assistant_turn.py
from: commit:ceba206b
---
20 of 40 house questions missed code, mostly for want of a route (the mice, window and faucet rows existed but needed "keep mice out", "seal windows" and "running faucet" in their patterns). New rows went at the end of core/house_fixes.RULES. Electrical rows say the breaker off and tested dead and name the electrician for odd wiring; the septic row warns that tank gases kill.
