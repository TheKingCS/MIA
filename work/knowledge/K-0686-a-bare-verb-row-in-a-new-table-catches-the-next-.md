---
id: K-0686
kind: lesson
title: A bare verb row in a new table catches the next sweep
status: confirmed
by: claude
created: 2026-12-12T00:47:28+00:00
concerns: core/land_rules.py
from: commit:d967de43
---
Pond sweep: the lawn sweep's aerating row in land_rules was just \baerat\w*\b, so "how do I aerate a pond" got the lawn answer; the pond probe found it. A new table's row on a bare verb needs its subject or an exclusion of the other subjects that verb has (ponds, tanks, compost, wine). Also: "how do I dig a pond" stays routed to shop_rule (building sweep two).
