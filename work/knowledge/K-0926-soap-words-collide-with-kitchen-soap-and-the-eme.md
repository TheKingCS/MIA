---
id: K-0926
kind: lesson
title: Soap words collide with kitchen soap and the emergency floor
status: confirmed
by: claude
created: 2026-12-16T05:58:19+00:00
concerns: core/craft_rules.py, core/assistant_turn.py
from: commit:9c391f277c488d086cb474c922b64bc52f921eb2
---
Sweep 104: the new soap-making rows carry a lookahead that skips dish, hand and liquid soap (and soap dishes, dispensers and operas), so a person's kitchen soap never gets lye advice. Rows that tell someone to touch or rebatch lye end with craft_rules.LYE, and a test holds that. 'The candle wick keeps drowning' reaches the drowning emergency floor; floors only widen without the owner, so it was listed for him and the sweep uses 'the wick is too small'.
