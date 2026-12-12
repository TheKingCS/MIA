---
id: K-0727
kind: lesson
title: A bare plant-name row needs to step aside for cuttings and other verbs
status: confirmed
by: claude
created: 2026-12-12T15:26:48+00:00
concerns: core/land_rules.py
from: commit:82bbfe68
---
In the perennials sweep the catch-all rows for currants and gooseberries (just the plant's name) took "how do I take cuttings from a currant?" from the orchard sweep's row below them. A catch-all row placed ahead of older tables leads with a negative look-ahead for the verbs other tables own (^(?![^?]*\bcuttings?\b)[^?]*\bcurrants?\b), and the whole set of sweep tests runs before the commit.
