---
id: K-0787
kind: lesson
title: A word stem can swallow a longer word: roost took rooster
status: confirmed
by: claude
created: 2026-12-13T11:41:29+00:00
concerns: core/lesson_answer.py, core/animal_facts.py
from: commit:6abd8279
---
In the third chicken sweep the chickens space lesson pattern used \broost\w* and so answered "how do I tell a rooster from a hen?" with roost spacing. A negative lookbehind for rooster and roosters fixed it. The same sweep found eight HENS rows that already had the right answer but missed common phrasings (verb first, an apostrophe, "what can chickens not eat"); widening them beat adding rows.
