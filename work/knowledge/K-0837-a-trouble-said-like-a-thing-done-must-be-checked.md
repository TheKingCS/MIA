---
id: K-0837
kind: lesson
title: A trouble said like a thing done must be checked only after a verb that doesn't mend it
status: confirmed
by: claude
created: 2026-12-14T10:21:44+00:00
concerns: core/did_it.py, core/assistant_turn.py, core/shelter_floor.py
from: commit:f708545c
---
Sweep fifteen: 'I put diesel in my gas truck' was logged as done by did_it. A bare list of trouble words (won't, leaking, sick, wrong) also stopped 'I fixed the leaking faucet' and 'I picked up the sick goat's medicine' being kept, because the trouble word described the thing mended. _TROUBLE now applies only after _TROUBLE_LEAD (put/added/bought/did/packed/got/mixed/used/poured/need to get|know|stop), and the same pair lets the sentence past _COMMAND_FIRST so its route runs. Check did_it against the stashed code with a list of everyday sentences before and after.
