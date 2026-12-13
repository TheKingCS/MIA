---
id: K-0766
kind: lesson
title: A power tool sweep: POWER_TOOLS first in craft_rules
status: confirmed
by: claude
created: 2026-12-13T05:06:58+00:00
concerns: core/craft_rules.py, core/assistant_turn.py
from: commit:08c0a537
---
Power tools sent 32 of 40 questions to the model. POWER_TOOLS is checked first in craft_rule. Two rows stole the joinery sweep answers (a broad cut-a-45 row took how do I cut a perfect 45 degree miter, and the planer row took a planer without snipe): narrowed to the exact 45 degree angle question and to exclude snipe. The safety in each answer is said up front: a grinder guard always on, a nail gun sequential trigger, a router fed against the spin.
