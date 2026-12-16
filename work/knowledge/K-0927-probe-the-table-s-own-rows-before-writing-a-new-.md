---
id: K-0927
kind: lesson
title: Probe the table's own rows before writing a new one
status: confirmed
by: claude
created: 2026-12-16T06:42:11+00:00
concerns: core/water_system.py
from: commit:a394fc287de1a49acf8887f2daae6b9e7e27057d
---
Sweep 105: a new sand-in-well-water row duplicated an older WELL_THREE answer that only missed 'the well water has sand in it'; an earlier sweep's test caught it, and the old row was widened instead. Grep the answer table for the topic word, not only the tool's reply to the exact sentence, before writing a row.
