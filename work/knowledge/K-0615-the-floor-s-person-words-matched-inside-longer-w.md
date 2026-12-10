---
id: K-0615
kind: debugging
title: The floor's person words matched inside longer words: 'son' in 'poison'
status: confirmed
by: claude
created: 2026-12-10T19:00:59+00:00
concerns: core/first_aid_floor.py, core/animal_facts.py, core/assistant_turn.py, tests/test_pet_sweep.py
from: commit:257a81bb
---
Pet sweep 2026-12-10: 'my dog ate rat poison' got the person's poisoning reply (call the emergency number) because first_aid_floor._PERSON was _WHO + r'\b' with no leading boundary, and _WHO's bare people words (son, man, kid...) matched inside 'poison', 'skid' and so on, so the animal-and-no-person rule never fired. Fix: _PERSON = r'\b' + _WHO + r'\b|...'. A person named with the animal still gets the floor ('my dog and my son ate rat poison'). Pet emergencies now answer from animal_facts.PETS (vet now, animal poison control line, no country's number).
