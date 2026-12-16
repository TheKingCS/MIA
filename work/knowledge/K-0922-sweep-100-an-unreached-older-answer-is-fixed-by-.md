---
id: K-0922
kind: lesson
title: Sweep 100: an unreached older answer is fixed by unblocking it, not by a duplicate
status: confirmed
by: claude
created: 2026-12-16T03:49:35+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:83ff0968ef7aa7f71a20d16077643813ebd879ff
---
Fowl statements went to the model; new FOWL_TWO rows in core/animal_facts.py answer them. 'The turkey poults are dying' got the general sick turkey answer, and my new poults row duplicated an older 'Poults dying' answer that row was hiding; an earlier test caught the duplicate. The fix was a lookahead keeping poults out of the sick turkey row. 'Tom' also names a tomcat and a person.
