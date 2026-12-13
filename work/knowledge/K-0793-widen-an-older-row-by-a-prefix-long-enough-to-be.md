---
id: K-0793
kind: lesson
title: Widen an older row by a prefix long enough to be unique
status: confirmed
by: claude
created: 2026-12-13T12:55:05+00:00
concerns: core/animal_facts.py
from: commit:437409c5
---
In the cattle sweep, widening STOCK rows by finding their pattern in the source failed once because the first 60 characters of a pattern were shared by two rows (the how do I tell if a cow... phrasings). Matching 90 characters found it, and the edit script asserted the match was unique before writing, so nothing half-applied. A broad worm word would also take worms in manure, so the worming row needs deworm, worming or a wormer.
