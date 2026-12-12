---
id: K-0699
kind: lesson
title: Roofing sweep: one safety sentence shared by many answers
status: confirmed
by: claude
created: 2026-12-12T04:50:47+00:00
concerns: core/shop_facts.py
from: commit:b71efd7d
---
In shop_facts ROOF the fall and ladder warnings are module constants (_FALL, _LADDER) concatenated into each answer that puts him on a roof or a ladder, so the wording stays one and a test checks each carries it. Older rows that already answered (metal-roof overhang, rafter spacing, leaks, ice dams) were left in place; only the route was missing for the overhang.
