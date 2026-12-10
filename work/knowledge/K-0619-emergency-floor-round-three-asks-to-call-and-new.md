---
id: K-0619
kind: lesson
title: Emergency floor round three: asks to call, and new words meeting older kinds
status: confirmed
by: claude
created: 2026-12-10T20:35:13+00:00
concerns: core/first_aid_floor.py, tests/test_everyday_emergencies_sweep.py, tests/test_first_aid_floor_never_misses.py
from: commit:17c07988
---
A third probe of 40 everyday emergencies found 22 that reached nothing. Asking her to call ('call 911 for me', 'send help', 'I need an ambulance') became its own kind, call: she can't place a call, so she says so first and gives the number, with no CPR line. 'I think I'm dying' joined it, not of boredom. Watch new alternatives meeting older kinds: 'kicked by the horse' was added to injury and then took 'he got kicked by the horse and is not responding' away from unconscious, which an older test pinned; a lookahead lets not-responding words lead. Each new word got an everyday look-alike in the quiet list (he's dead tired, my arm is dead from sleeping, not moving out, dying to see it).
