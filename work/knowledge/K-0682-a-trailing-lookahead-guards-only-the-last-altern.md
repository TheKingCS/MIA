---
id: K-0682
kind: lesson
title: A trailing lookahead guards only the last alternative
status: confirmed
by: claude
created: 2026-12-11T23:36:35+00:00
concerns: core/house_fixes.py
from: commit:10805873
---
Heating and cooling sweep: widening the drafty-window row in house_fixes by appending an alternative after its last one moved the row-final lookahead (?! the letter) off the drafts alternative, so "my window to draft the letter" matched. New alternatives go before the one a trailing lookahead guards. Also: two new rows duplicated older window-draft and weatherstrip rows (test_seventy_sixth_sweep, test_repair_sweep caught it); removed and the old rows widened.
