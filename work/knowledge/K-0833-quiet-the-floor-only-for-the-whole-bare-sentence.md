---
id: K-0833
kind: lesson
title: Quiet the floor only for the whole bare sentence, never a prefix
status: confirmed
by: claude
created: 2026-12-14T07:30:48+00:00
concerns: core/first_aid_floor.py, core/truck_facts.py
from: commit:9ebf12ee
---
Urgent car problems (2026-12-14): 'I hit a deer' got a person's injury steps because the driver's 'I' counted as a person. A first fix let _ASKER strip 'I hit' before any animal, which also quieted 'I hit a deer and the airbag went off and my neck hurts' (injury before). The lookahead now needs the whole sentence to be the bare strike ('I hit a deer', 'with the truck', then the end), so anything said after it still reaches the floor. Check narrowing against the stashed code, not only the new cases.
