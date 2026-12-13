---
id: K-0754
kind: lesson
title: Write regex rows in raw strings, even inside a triple-quoted insert
status: confirmed
by: claude
created: 2026-12-13T01:07:24+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:bca3f995
---
The fourth bee sweep inserted rows through a Python triple-quoted string; one row lost its escaping and its first word boundary became a backspace, which the grep for a literal backspace caught. Also an ambiguous everyday word (smoker) is only claimed with its subject beside it, since a meat smoker shares it.
