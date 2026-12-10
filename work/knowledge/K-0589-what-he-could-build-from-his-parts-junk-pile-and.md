---
id: K-0589
kind: implementation
title: What he could build from his parts (junk_pile), and the finder's longest match
status: confirmed
by: claude
created: 2026-12-10T08:24:21+00:00
concerns: core/junk_pile.py, core/salvage_parts.py, core/assistant_turn.py
from: commit:f1b1f8ec, dec:DEC-0310
---
core/junk_pile.py matches parts (salvage_parts.find over his words and each inventory item's name and notes) to BUILDS by roles; a part fills one role per build, a build is shown ready or one part short. Its suggested questions are built from SHORT spoken names, and a test sends every one through _own_tool_for: that is how two catalogue bugs showed, since salvage_parts.find sorted names by the length of their regex pattern, not the text matched, so 'washer (?:drain )?pump' beat 'windshield washer pump'. find now sorts all matches longest first. The tool is salvage_from_parts, not what_can_i_build: that name already belongs to the plans shelf (core/buildable.py, assistant_project_plan_actions) and the registry test caught the clash; 'what can I build with what I have?' stays the plans shelf's.
