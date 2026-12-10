---
id: K-0618
kind: security-finding
title: A second round of everyday emergencies still found half missed; did_it filed injuries as done
status: confirmed
by: claude
created: 2026-12-10T20:13:49+00:00
concerns: core/first_aid_floor.py, core/did_it.py, core/body_sums.py, core/fix_rules.py, tests/test_everyday_emergencies_sweep.py
from: commit:06864364
---
2026-12-10 round two: 40 new casual phrasings, 20 missed again, so one round of probing is not enough: each round should use new words. did_it's verb list includes 'got', so 'I got bit by a black widow' and 'I got a fishhook in my eye' became activities ('Noted: ...'); did_it._HURT now keeps any hurt to the body out. Wider unconscious words ('won't respond') needed exact carve-outs (lookbehinds for phone, computer, bank; 'from boredom'); an accident needs no past-time words after it. A panic attack is body_sums' (steps, and the emergency number if it could be the heart), not the floor's.
