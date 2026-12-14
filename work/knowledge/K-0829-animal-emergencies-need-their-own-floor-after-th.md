---
id: K-0829
kind: lesson
title: Animal emergencies need their own floor, after the person floor
status: confirmed
by: claude
created: 2026-12-14T05:18:10+00:00
concerns: core/animal_floor.py, core/first_aid_floor.py, core/talk_it_out.py
from: commit:82d00d70
---
A sweep of 30 animal emergencies said as they happen (2026-12-14) found 27 going to the model, and the person floor answering a llama's choking with Heimlich steps because llamas weren't in _ANIMAL. core/animal_floor.py now answers in fixed words (the vet first, then the kind's first steps), run in talk_it_out right after the person floor so a person hurt beside the animal is still theirs. Choking and bloat differ for a dog or cat and a grazer (_BY_ANIMAL). The animals' own say() answers are kept only for poison, bloat and quills (_OWN_KINDS): letting them stand in for every kind gave a down cow after calving the calving-signs answer. A 'now words' check dropped 'my dog ate grapes' and 'fell through the ice'; asked-ahead patterns ('what should I do if', 'if my horse...') keep questions quiet instead. 'help what do I do' before an animal had hidden the asker from _ASKER.
