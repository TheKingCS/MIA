---
id: K-0726
kind: lesson
title: A broad first row steals the older sweeps' questions: run them all
status: confirmed
by: claude
created: 2026-12-12T15:01:04+00:00
concerns: core/kitchen_making.py
from: commit:85e7aee7
---
In the brewing sweep the new BREW rows for wild berry wine and an airlock took "how do I make blackberry wine?" and "why is my airlock not bubbling?" from older rows; only the full set of tests/test_*sweep*.py caught it. A row in a first-checked table needs the narrow words of its own question ("wild berries", "what is an airlock"), and every earlier sweep runs before the commit.
