---
id: K-0607
kind: lesson
title: The everyday corpus can hold a question for another reason than "never code"
status: confirmed
by: claude
created: 2026-12-10T15:53:34+00:00
concerns: tests/test_code_routes_corpus.py, core/house_fixes.py
from: commit:5df44338
---
tests/test_code_routes_corpus.py listed "how do I bleed a radiator" to keep first aid's bleeding steps off it, not because no code may answer it. When a sweep gives such a question its proper answer, read the corpus line's neighbours and comment to learn its purpose, move the line, and keep the original guard (here tests/test_first_aid_drills.py) in place.
