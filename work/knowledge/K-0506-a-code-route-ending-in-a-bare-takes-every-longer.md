---
id: K-0506
kind: lesson
title: A code route ending in a bare .*$ takes every longer sentence that starts the same way
status: confirmed
by: claude
created: 2026-12-01T10:16:37+00:00
concerns: core/assistant_turn.py, core/assistant_plan_actions.py, core/crop_rotation.py, core/production.py, core/food_plan.py
from: commit:a92b6f4d
---
A fresh review of the 2026-12-01 routing work found that routes ending in \b.*$ answered questions they were never for: "how much should I grow my business" got the food plan, "is the farm worth it if I lose my job" got the money figures with its second half dropped, and "how much would it cost to repair a 10x12 deck" got a new deck priced. The fix: end a route with the question whole (\s*[?.!]*\s*$) or with a lookahead naming what may follow (food_plan: to feed, for a year, for N people), and give a price route a guard for what isn't building (_NOT_BUILDING). A gate beside a pattern (a brainstorm only with blocks, an invention only when named) lives in one place, _own_tool_for, so "why?" asks the same gate that answered and never gives code reasons for an answer the model gave. Also: a crop rule takes the crop before "where" as the one moved, and food sold through the ledger counts once, at what it sold for, not again as food he kept. Ask a fresh reviewer to try everyday sentences against each new route: the tests only held the phrasings the route was written for.
