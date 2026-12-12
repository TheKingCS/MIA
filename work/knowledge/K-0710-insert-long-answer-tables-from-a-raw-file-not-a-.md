---
id: K-0710
kind: lesson
title: Insert long answer tables from a raw file, not a Python string
status: confirmed
by: claude
created: 2026-12-12T09:11:35+00:00
concerns: core/offgrid_rules.py, tests/test_radio_communication_sweep.py
from: commit:b2050930
---
In the radio sweep, a table written inside a non-raw triple-quoted Python string had its backslashes eaten and embedded quotes broken, leaving offgrid_rules unparseable. Writing the block to a file with a quoted bash heredoc and inserting it verbatim kept the source exact. Also: a general how-to row (talking on ham radio) caught a licence question; a lookahead for the other subject fixed it.
