---
id: K-0877
kind: lesson
title: Workshop troubles: shop_facts already had the grinder; route, don't duplicate
status: confirmed
by: claude
created: 2026-12-15T05:31:45+00:00
concerns: core/shop_facts.py, core/equipment_rules.py, core/assistant_turn.py
from: commit:a0b32ad2f1ce7c4cc5c7983ce5caefaf746b228f
---
Sweep 55 found 8 of 14 workshop misses already answered by shop_facts or equipment_rules (a slipping drill bit, a wobbling grinder, a sticking welding rod, a dead tool battery, a warped board, a flat wheelbarrow tire) and only needed routes. I first wrote a wobbling-grinder row in equipment_rules before seeing shop_facts' 'A grinder vibrating' row, and removed it. Stripped screws come in two kinds: a stripped head (the old row, on 'stripped') and a screw spinning in a stripped hole ('stripping out', 'won't bite'); the new rows keep them apart. 'The router is burning the edge' meets first_aid_floor's house fire answer; floors are only widened, so it waits on Zac.
