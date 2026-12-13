---
id: K-0769
kind: lesson
title: A wildlife sweep: CRITTERS before the exclusion, and run the route corpus with the sweeps
status: confirmed
by: claude
created: 2026-12-13T05:22:11+00:00
concerns: core/house_fixes.py, tests/test_code_routes_corpus.py, core/assistant_turn.py
from: commit:b1e8135f
---
Critters in and around the house sent 26 of 40 questions to the model; fire ants and carpenter ants got the ants-inside answer. CRITTERS in house_fixes runs before _NOT_HOUSE (car and cat words) and fences its own words: snake excludes drains, plants and cameras; bat excludes baseball. Windows run 49069505143 failed on tests/test_code_routes_corpus.py: its EVERYDAY list said how do I build a fire pit must reach no code route, and the outdoor building sweep had routed it. That test was not in the sweeps run here: run it with every sweep.
