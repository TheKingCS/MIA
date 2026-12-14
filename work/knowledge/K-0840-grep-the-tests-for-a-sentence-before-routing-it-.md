---
id: K-0840
kind: lesson
title: Grep the tests for a sentence before routing it, and read a run's lines for failed
status: confirmed
by: claude
created: 2026-12-14T13:37:29+00:00
concerns: core/animal_care.py, core/animal_facts.py, core/assistant_turn.py
from: commit:910967d3
---
Sweep eighteen: a new foot rot row duplicated animal_facts' own (it only heard 'my sheep'), and a route for 'the goats got out again' broke tests/test_code_routes_corpus.py, which keeps it as everyday news for the model. Grep tests/ and core/ for the sentence and its key words before writing a row or a route. Sweep seventeen also showed a run filtered with grep -v 'passed in' hides '1 failed, 2 passed in': match failed|error instead. animal_facts.say still answers an animal's gestation for any trouble its tables lack.
