---
id: K-0530
kind: lesson
title: A follow-on that acts works from its question's answer, worked out again in code
status: confirmed
by: claude
created: 2026-12-02T22:57:09+00:00
concerns: core/follow_on.py, core/assistant_turn.py
from: commit:4f56371e, commit:dbad207a, commit:1dee65f6
---
Four follow-ons that turn an answer into an action (maintenance schedule, planting reminder, shopping list, savings goal: core/follow_on.py, core/assistant_turn._then_reply) each had the same bugs in fresh review. Reading 'her last message' broke as soon as anything came between (her own 'which of your things?' made the suggested retry fail). Reading the first number in an answer took a unit's price (a bale's $15, a cage's $120) for the whole. So: find the question 'that' means (his last non-follow-on question), get its answer again in code (maintenance_said.typical, cost_reply, follow_on.cost), and take only a figure the answer marks as the whole (with contingency, installed, to start, a total after 'each'); otherwise ask. Say back where the figure came from, since 'that' may have been answered in pounds or watts. A figure the model said never becomes a record. Check each new phrase pattern against the follow-on kinds before it in kind(): 'add it to my grocery list' was taken by the schedule's pattern as a machine named 'grocery list'.
