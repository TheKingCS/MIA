---
id: K-0642
kind: lesson
title: Woodworking sweep: the craft's words collide with first aid and with older rows
status: confirmed
by: claude
created: 2026-12-11T06:33:53+00:00
concerns: core/craft_rules.py, core/first_aid_floor.py, core/assistant_turn.py
from: commit:c76445cc
---
29 of 40 woodworking questions went to the model; core/craft_rules.WOOD_HOW (checked before RULES) answers them with a strict craft_rule route. RULES' spoon-carving row took 'how do I make spoon butter?', so spoon butter is a WOOD_HOW row. first_aid_floor.teach answered 'how do I burn a design into wood?' with burn first aid; woodburning and pyrography joined _NOT_FIRST_AID (which only quiets how-tos, and _INJURED still brings a hurt person back), and detect() is unchanged, so a burn injury on the pen still reaches the floor. Answers name the shop's real dangers: oily rags self-igniting, a lathe's line of fire, kickback, toxic smoke from treated wood, spalted wood's spores, a nut allergy with walnut oil.
