---
id: K-0844
kind: lesson
title: A safety floor's word can mean something harmless in another trade
status: confirmed
by: claude
created: 2026-12-14T15:22:51+00:00
concerns: core/first_aid_floor.py, core/truck_facts.py, core/assistant_turn.py
from: commit:7829e926
---
Sweep twenty-two: 'the car is burning oil' got the fire floor's get-out answer, because 'is burning' counts as a fire. An engine burning oil is wear, not a fire. Only those exact words were narrowed ('burning oil' after is/are or a plural), and the floor was widened at the same time for oil or a pan burning on the stove. Each side is pinned by a test: an engine burning oil, and 'how much oil burning is normal?', stay quiet; a burning car, pan, oil, and 'burning oil and there are flames' stay loud. Widening to bare 'oil burning' caught engine-smell sentences, so it needs the stove or a pan. Bare 'the door won't lock' is likely a house door: car routes need a vehicle word.
