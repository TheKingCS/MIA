---
id: K-0904
kind: lesson
title: A heavy-feelings detector must skip things that burn out or drain
status: confirmed
by: claude
created: 2026-12-15T18:32:23+00:00
concerns: core/support_choice.py, core/house_fixes.py, core/offgrid_rules.py
from: commit:5628aef8cebb6e10c570064d3914e2cea6252c24
---
Sweep 82 found 'the UV light on the filter burned out' and 'the battery is drained' getting the 'do you want me to just listen' menu, because core/support_choice's _HEAVY matches 'burned out' and 'drained' anywhere. Fixed by taking out a thing spent first (_THING_SPENT: the/our + a noun phrase with no person word, or my + a named device) before the search, so 'I'm burned out', 'the kids have me drained' and 'the nurses are burned out' still sound heavy. Sanitation rows also needed a negative lookahead on the musty basement row, which took sewage smells.
