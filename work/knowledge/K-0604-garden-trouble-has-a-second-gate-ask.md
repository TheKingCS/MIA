---
id: K-0604
kind: debugging
title: garden_trouble has a second gate: _ASK
status: confirmed
by: claude
created: 2026-12-10T14:27:25+00:00
concerns: core/garden_trouble.py
from: commit:b58ef0aa
---
A garden trouble said as a statement ("my squash plants are wilting") passed its route and matched its row but trouble() still returned None, because core/garden_trouble._ASK requires asking words (get rid of, why are, what is eating...). The fix added "(are|is|keep) wilting" to _ASK. When a row matches and the route matches but the answer is None, look for a module-level ask gate.
