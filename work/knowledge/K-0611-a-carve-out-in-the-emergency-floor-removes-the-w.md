---
id: K-0611
kind: lesson
title: A carve-out in the emergency floor removes the words it matched, so it must stand aside for trouble 
status: confirmed
by: claude
created: 2026-12-10T17:31:42+00:00
concerns: core/first_aid_floor.py, core/offgrid_rules.py, core/lesson_answer.py, tests/test_firewood_sweep.py
from: commit:4c71efa0
---
Firewood sweep 2026-12-10: 'how do I start a fire in the wood stove' got the house-fire floor. A _FIGURE carve-out for lighting a firebox on purpose fixed it, but because carve-outs remove their matched words, 'how do I start a fire in the wood stove its spreading to the floor' then went quiet (the word 'fire' was gone). Fix: the carve-out has a negative lookahead for trouble words (spread, smoke, flames, out of control, floor, help...), and a new fire pattern catches 'fire ... it's spreading' after any words. Always probe a carve-out with a real emergency said after it. Also: the bushcraft campfire lesson stands aside for a stove (NOT_ASKS), and offgrid_rules has the lighting row.
