---
id: K-0815
kind: lesson
title: A prevention question is no emergency, unless anything is under way
status: confirmed
by: claude
created: 2026-12-13T23:27:42+00:00
concerns: core/first_aid_floor.py, core/fix_rules.py, tests/test_homestead_summer_sweep.py
from: commit:69537c63
---
A summer sweep found how do I prevent heat stroke working outside and how do I stop my hay from catching fire getting the emergency floor's steps. The floor's learning-question check (_ABOUT) only knew how to prevent, and never applies to the home kinds (fire, gas, carbon monoxide). The fix, _PREVENT_ASKED, quiets only a prevention opening asked alone: nothing after a comma or question mark, no word of one under way (_UNDER_WAY: on fire, spreading, smoke, flames, can not breathe, collapsed, confused, an alarm), nothing happening or hurt. Testing without punctuation mattered: voice transcripts drop commas, and how do I prevent the fire from spreading the kitchen is on fire got through the punctuation check alone. teach() also returns None for prevention so its own row answers rather than the treatment steps.
