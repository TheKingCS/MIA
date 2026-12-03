---
id: K-0536
kind: lesson
title: Answer from a record only when the record has it: an absence is never an answer
status: confirmed
by: claude
created: 2026-12-03T14:00:51+00:00
concerns: core/did_it.py, core/house_fixes.py
from: commit:23b11461, commit:dd2fb0a0
---
core/did_it.did_ask reads "did I feed the chickens today?" back from what he said he did. Its first version answered every "did I ...?" it couldn't match with "Not that you've told me", and a fresh review found that said about "did I lock the door?" and "did I leave the stove on?" (it reads as reassurance on a safety question she can't know), and about "did I get paid?" or "any emails?", which other records answer. Now it answers only when a matching activity is in his history, and returns None otherwise so the right record or the model takes it. The same review found the question itself kept as something done ("did I take my meds" was "Noted"), because did_it's activities() took "did" as an activity verb: a question is never an activity. And a rule that catches broad words ("plugs") keeps catching the same wrong thing (a sink's plug) each time a new rule reuses the word: exclude it in every row, not only the one a review names.
