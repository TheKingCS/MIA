---
id: K-0731
kind: lesson
title: A course lesson answering a specific how-to gives one step, not the how-to
status: confirmed
by: claude
created: 2026-12-12T17:24:39+00:00
concerns: core/lesson_answer.py, core/craft_rules.py, core/soap_said.py, core/money_rules.py
from: commit:e795e247
---
The soap sweep found "how do I make cold process soap?" answered by the crafts course lesson "Lye, safely", whose best-matching step was the first-aid line for lye on the skin, while craft_rules had a full cold-process answer that was never reached because lesson_answer.find runs before the routes. A specific kind of a thing (cold or hot process, goat milk, melt-and-pour, beeswax or tallow candles) now goes to its own row through NOT_ASKS, and the plain "how do I make soap" stays the lesson. When a sweep shows a lesson line that does not answer the question, check NOT_ASKS before adding a row. Also: a starter recipe chosen by default must still name the fat the person said (soap_said called a tallow bar lard).
