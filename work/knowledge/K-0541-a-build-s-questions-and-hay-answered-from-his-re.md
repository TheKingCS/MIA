---
id: K-0541
kind: implementation
title: A build's questions and hay answered from his records (sweep 165's misses)
status: confirmed
by: claude
created: 2026-12-07T09:25:04+00:00
concerns: core/build_questions.py, core/hay_said.py, core/money_periods.py
from: commit:2dead54
---
core/build_questions.said answers a build's materials, lumber, tools and progress from that project's requirement lines, and says plainly when no project has the name (only for build nouns, so 'how's my run going?' passes). core/hay_said sums hay from the inventory and works out how long it lasts only at a rate he said. Both are asked last, beside core/pantry_said, after every other route. money_periods.sold_in lists a period's sales and is routed before the shop's totals, so 'what did I sell this month?' lists what sold instead of only the sum. What went wrong: the first regex said 'sold?' (matching 'sol'/'sold', never 'sell'); the probe caught it.
