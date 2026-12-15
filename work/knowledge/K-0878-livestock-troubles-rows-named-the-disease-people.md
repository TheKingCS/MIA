---
id: K-0878
kind: lesson
title: Livestock troubles: rows named the disease, people say the sign
status: confirmed
by: claude
created: 2026-12-15T05:54:08+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:095cb8257a0d4d6a3b46e2772dfdb46617a344df
---
Sweep 56 found the goat and cow mastitis rows only heard 'mastitis', while people say 'the udder is hard and hot' or 'the milk is clumpy'; widened both to hear the signs. The horse trailer row needed 'won't load'. A word that is also a person ('the kid is weak and won't stand') is left with the model rather than given an animal answer. 'The lamb's tail band fell off' meets the animal emergency floor; floors are only widened, so it waits on Zac.
