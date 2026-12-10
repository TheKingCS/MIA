---
id: K-0588
kind: debugging
title: _TEACH_ABOUT missed "I'd like to learn"
status: confirmed
by: claude
created: 2026-12-10T07:53:20+00:00
concerns: core/assistant_turn.py
from: commit:96289b01, dec:DEC-0310
---
assistant_turn._TEACH_ABOUT had 'i (?:want|would like|'d like)', which needs a space between i and 'd, so "I'd like to learn how to build a windmill" never started the course. Now 'i(?: want| would like|['’]d like)'. The teach-me handler in _own_tool_reply runs before _own_tool_for, which is why 'teach me how to build a water wheel' starts salvage_hydro rather than answering with rig_hydro.
