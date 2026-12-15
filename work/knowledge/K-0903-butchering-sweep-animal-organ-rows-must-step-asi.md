---
id: K-0903
kind: lesson
title: Butchering sweep: animal organ rows must step aside for a person's
status: confirmed
by: claude
created: 2026-12-15T18:00:01+00:00
concerns: core/kitchen_making.py, core/assistant_turn.py
from: commit:281b258192666126310aeaafc1f7ca965bf5c5b0
---
Sweep 81's rows for a broken gall bladder and spots on a liver are about a butchered animal, but the same words said about oneself ('my gall bladder burst', 'my liver has spots') are a person's health; each row opens with a negative lookahead for my, his, her, I, surgery or pain so a person's words never get carcass advice. Tough chicken and liver spots went into FOOD_SAFE because its tough-meat row is checked before MEAT. Two patterns missed their own sentence until checked directly: 'knives?' doesn't match 'knife', and 'green spot on the liver' puts the color before the organ.
