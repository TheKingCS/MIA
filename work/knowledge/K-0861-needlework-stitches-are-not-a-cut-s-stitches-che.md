---
id: K-0861
kind: lesson
title: Needlework stitches are not a cut's stitches; check older rows before adding one
status: confirmed
by: claude
created: 2026-12-15T00:11:27+00:00
concerns: core/fix_rules.py, core/craft_rules.py, core/assistant_turn.py
from: commit:391ebf59
---
A thirty-ninth mixed sweep found 'I dropped a stitch' answered by fix_rules' row for a cut that needs stitches. The row now starts with an exclusion for knitting, crochet, sewing, quilting and embroidery words, and tests keep 'I need stitches' answered. Two new craft rows duplicated older ones (soft soap, and a spoon's crack from the woodturning sweep): older sweep tests caught both. The soft soap row was widened instead, and the carving row dropped 'spoon'. Grep the module for the trouble's noun before adding a row.
