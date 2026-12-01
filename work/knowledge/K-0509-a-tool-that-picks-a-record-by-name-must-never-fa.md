---
id: K-0509
kind: lesson
title: A tool that picks a record by name must never fall back to another one when the name finds nothing
status: confirmed
by: claude
created: 2026-12-01T17:26:49+00:00
concerns: core/calendar_move.py
from: commit:c0adefdb
---
On 2026-12-01 the nineteenth live sweep said "move the oil change to Saturday" and MIA moved the Doctor Appointment. core/calendar_move.which took the newest event whenever the words named none: meant for "make it Sunday" (no title, so the one just made), it also fired for a title that simply was not on the calendar (the oil change is a maintenance task). A wrong record changed is worse than any wrong answer. Fixed: the newest only when no title is said; a title is matched by its words (possessives as their noun, days, times and filler like on/at/event left out), then by one event sharing a word, else nothing moves and she says so (naming an upkeep task as upkeep, with how to put it on the calendar). A sweep of other by-name tools found the invoice and the rest already refuse an unknown name. When adding a tool that changes a record chosen by name: no match is a question, never a guess.
