---
id: K-0879
kind: lesson
title: Tree troubles: older rows heard the tree first, people say the sign first
status: confirmed
by: claude
created: 2026-12-15T06:31:56+00:00
concerns: core/land_rules.py, core/assistant_turn.py
from: commit:0ecec1cb63da0bf531e831f55eedf40fc8041aab
---
Sweep 57 found the fungus-on-trees and sap rows only matched 'tree ... mushrooms' and 'tree ... oozing', while people say 'mushrooms growing on the tree trunk' and 'sap oozing from the tree'; both widened for the other order. The woodpecker row in house_fixes is about the house, so a tree's woodpecker holes got a land_rules row (sapsucker rows vs insect digging). 'The vine is choking the tree' meets first_aid_floor's choking answer; floors are only widened, so it waits on Zac.
