---
id: K-0723
kind: lesson
title: A new first-checked table can take over rows that already answered
status: confirmed
by: claude
created: 2026-12-12T13:52:27+00:00
concerns: core/land_rules.py, core/assistant_turn.py, core/crop_growing.py
from: commit:92dfa91d
---
The propagation sweep added PROPAGATE ahead of TREES in land_rules and a route ahead of grow_rule; two of its rows (growing microgreens, a tree from seed) duplicated answers crop_growing and TREES already gave, and the older sweeps caught it. Before adding a row, call every existing rule tool on the question (land_rule, making_rule, grow_rule, craft_rule...) and route to the one that answers; add a row only where none does, and widen an old pattern ("from (?:a )?seeds?") rather than writing a second answer.
