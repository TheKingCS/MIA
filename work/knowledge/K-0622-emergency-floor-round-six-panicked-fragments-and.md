---
id: K-0622
kind: lesson
title: Emergency floor round six: panicked fragments, and quieting with lookaheads
status: confirmed
by: claude
created: 2026-12-10T21:37:29+00:00
concerns: core/first_aid_floor.py, tests/test_first_aid_floor_never_misses.py, tests/test_everyday_emergencies_sweep.py
from: commit:2c4d1b63
---
Panicked fragments ('emergency', 'blood wont stop', 'dad down in the barn', 'we crashed') missed 14 of 40. A bare 'emergency' is the call kind, anchored to the whole utterance so an emergency kit or fund stays quiet. Each fragment's look-alike was quieted with a lookahead, not by narrowing the words: help my son WITH homework, crashed ON the couch or YESTERDAY BUT he's fine, can't talk RIGHT NOW, grey-HAIRED. An older 'can't talk right' had been catching 'can't talk right now'; it now has (?! now).
