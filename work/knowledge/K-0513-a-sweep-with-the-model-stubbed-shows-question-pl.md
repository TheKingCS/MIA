---
id: K-0513
kind: lesson
title: A sweep with the model stubbed shows question plans matched by meaning as the model: check question_
status: confirmed
by: claude
created: 2026-12-01T19:46:22+00:00
concerns: core/question_plans.py, core/week_fit.py
from: commit:3df7af7f
---
On 2026-12-01 a stubbed-model sweep (the live harness with run_loop stubbed) reported "what should I do this weekend on the homestead?" as going to the model, so a weekend answer was built in code (core/week_fit.weekend). A fresh review found that in the real app the question plan "weekend" (core/question_plans._weekend: each day forecast, wet-day advice, the garden week, learning and projects) answered it, and the new route had replaced that richer answer for six phrasings; it was taken back out before committing. Plans match by meaning (core/meaning.nearest, with embeddings) and by their words; with the model stubbed, the meaning match never fires. Before building a code answer for a sweep miss: grep core/question_plans.py PLANS for the question (its examples and its regex), and run python -c with question_plans.match_scored on the words, besides K-0507 grep of core/.
