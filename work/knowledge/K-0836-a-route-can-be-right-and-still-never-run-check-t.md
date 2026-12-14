---
id: K-0836
kind: lesson
title: A route can be right and still never run: check the gates before it
status: confirmed
by: claude
created: 2026-12-14T09:41:36+00:00
concerns: core/assistant_turn.py, core/did_it.py, core/fix_rules.py
from: commit:1bd9b17a
---
A fourteenth mixed sweep (2026-12-14): new routes for 'I got stung by a bee' passed _own_tool_for but never ran in a whole turn, because _own_tool_reply's _COMMAND_FIRST check takes any 'I got ...' as a command and returns only the maker's commands. The whole-turn probe showed it; a unit test on _own_tool_for alone would not have. A hurt (did_it._HURT) now passes that check. did_it had also kept 'I got a nosebleed that won't stop' as something done ('Noted'); _HURT now holds the minor injuries, but not 'a cold' (it caught 'I got a cold drink').
