---
id: K-0515
kind: lesson
title: A route whose every qualifier is optional takes a bare follow-up; match a thing by whole words
status: confirmed
by: claude
created: 2026-12-01T21:35:42+00:00
concerns: core/assistant_turn.py, core/money_periods.py, core/preparedness.py
from: file:core/money_periods.py, review:2026-12-01-sweep-22
---
Sweep 2026-12-01 (meat chickens, money from one thing, food storage, milk, compost, fall garden, cistern). A fresh review found: (1) the broiler_cost route made both "to raise meat chickens" and "than buying" optional after "is it cheaper|worth it", so a bare "is it worth it?" after any talk was answered with chicken costs: when the subject is a pronoun, require the part that names the thing. (2) money_periods matched a sold thing by prefix after stripping s/es, so "eggs" counted Eggplant sales and "bees" Beef: match whole words with an optional s/es (money_periods.says_thing). (3) a negative lookahead placed after an optional article never fires (the article is eaten first): put it before the article. (4) "for 1 year" read as one person: a count before "year" is no head count. (5) quoted words inside an f-string written through a patch script broke the module: compile each changed file before running tests.
