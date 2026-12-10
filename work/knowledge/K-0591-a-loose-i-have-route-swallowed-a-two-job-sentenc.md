---
id: K-0591
kind: lesson
title: A loose 'I have…' route swallowed a two-job sentence
status: confirmed
by: claude
created: 2026-12-10T09:35:59+00:00
concerns: core/assistant_turn.py, tests/test_salvage_sweep.py
from: commit:93c3d602, dec:DEC-0310
---
The salvage sweep (2026-12-10) added a part-first route for 'I have a 275 gallon tote, what can I use it for?'. Its first form took any sentence starting 'I' or 'I have' that named a part, so 'I paid the electric bill, and put a note on the mower that it got a new battery' went to salvage_part instead of two jobs (test_job_steps caught it). A route that opens with a pronoun needs the question it answers inside it: 'I have…' now counts only with 'what can I use/do/make/build' after it. The sweep also found mid-sentence '?' defeats a one-sentence route: rig_water got a second pattern for two-sentence questions, still gated by improvise.rig_water.
