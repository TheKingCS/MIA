---
id: K-0519
kind: lesson
title: A new follow-up lead changes every conversation: narrow it to the words it is for
status: confirmed
by: claude
created: 2026-12-01T22:42:50+00:00
concerns: core/follow_through.py
from: file:core/follow_through.py, review:2026-12-01-sweep-26
---
Sweep 2026-12-01: follow-ups to the newer code answers (what about a cow? after goat milk; what about 20 inches? after a log; and jam? after honey; what if we use 900 kWh a month? and we already have a well? after the off-grid cost) went to the model. core/follow_through gained _unit_swap, _kind_swap and _HAS. Adding what if as a general lead made what if inflation? merge into spending, what if frost? into a planting question, and threads skip topic changes; _HAS tacked we have 6 goats onto the hay question, which then counted 10 goats. Fixed: what if leads only what he uses or has (_IF_LEAD); _HAS only after the off-grid cost question it is read by; a unit swap never guesses between two figures of one unit and a qualifier (long, wide) picks its figure; a farm good is swapped only in a price question; a merge equal to the question is no merge. Check every new merge against the code route that will answer it: a merged question the route misreads is worse than the model.
