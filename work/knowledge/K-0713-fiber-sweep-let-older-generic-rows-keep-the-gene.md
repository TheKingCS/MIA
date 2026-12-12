---
id: K-0713
kind: lesson
title: Fiber sweep: let older generic rows keep the general questions
status: confirmed
by: claude
created: 2026-12-12T10:14:09+00:00
concerns: core/craft_rules.py, tests/test_fiber_sweep.py
from: commit:41361034
---
In the fiber sweep, the general rows (carding, natural dyes, felting, a first basket, cordage, knitting, a granny square) already answered the broad questions, so FIBER only took the specific ones (onion skins, walnut hulls, indigo, needle felting, a willow basket, casting on) and the route sends the general ones on to the older rows. A shared safety constant (_DYEPOT) keeps every dye answer saying the same thing.
