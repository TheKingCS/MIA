---
id: K-0882
kind: lesson
title: Pets: 'guinea' named a fowl, and the chewing row already existed
status: confirmed
by: claude
created: 2026-12-15T07:56:26+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:8f3f723479931a9d204adbf613474563d242c54c
---
Sweep 60: 'the guinea pig isn't eating' reached animal_facts' guinea fowl answer through say(); a guinea pig row in PETS_THREE now answers first (urgent, GI stasis, vitamin C). I wrote a chewed-couch row before finding 'A dog chewing everything' (sweep 25's test caught it) and widened that instead. A dog-and-cat row had to keep out of the cats-fighting row's 'cat(s) don't get along'. Grep for the plain noun (chew, cat, guinea) in animal_facts first.
