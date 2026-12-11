---
id: K-0631
kind: lesson
title: Shop sweep: small engines, tractors, metal and mending
status: confirmed
by: claude
created: 2026-12-11T02:32:59+00:00
concerns: core/equipment_rules.py, core/shop_facts.py, core/first_aid_floor.py, core/assistant_turn.py
from: commit:8e6b04d9
---
25 of 40 shop questions missed code. Rows were added to core/equipment_rules and core/shop_facts with strict routes. Three traps: new rows put first in shop_facts.RULES shadowed older ones ("what welding rod for mild steel" got the welding basics), so new rows go last unless they must win; the greasing row caught "what grease do I use", fixed with a lookahead; and test_code_routes_corpus keeps "bleed air out of the fuel line" off code routes (a car, a furnace?), so the bleeding route names a diesel. The emergency floor took "why is my small engine smoking?" as a house fire; a why-question about a small engine's smoke now stands aside in _FIGURE unless fire, flames or burning is said.
