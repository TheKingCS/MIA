---
id: K-0784
kind: lesson
title: A question that names no known job can fall to the upkeep tool
status: confirmed
by: claude
created: 2026-12-13T11:27:25+00:00
concerns: core/equipment_rules.py, core/assistant_turn.py
from: commit:9c8b9196
---
In the second bike sweep, "how often should I service my bike?" had no route, so the model picked the upkeep tool, which asked back which job on which thing. A route to equipment_rule with a servicing row fixed it. Also: traffic advice must not assume a side of the road (no "right hook"), and answers that take a wheel off or touch the bars end with the brake test.
