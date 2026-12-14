---
id: K-0822
kind: lesson
title: Look for an older row before writing a new one for a common question
status: confirmed
by: claude
created: 2026-12-14T02:06:41+00:00
concerns: core/woods_rules.py, core/assistant_turn.py
from: commit:cb3a881f
---
In the fourth mixed sweep (2026-12-14) 'how do I split a log with a maul?' went to the model, so I wrote a new maul row in woods_rules FALL_WOODS. FALL_WOODS is checked first, so it took 'what's the best way to split firewood?' from the older 'Splitting firewood' row, and the 146th sweep's test caught it. The older row only missed because it wanted 'split logs' with no article. The fix was one optional article, '(?:a |the |this |my )?', in the older row. Before adding a row, grep the module for the topic's key noun ('Splitting', 'maul') and try the miss's wording without its article.
