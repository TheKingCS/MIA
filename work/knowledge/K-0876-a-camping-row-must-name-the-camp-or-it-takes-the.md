---
id: K-0876
kind: lesson
title: A camping row must name the camp, or it takes the house's fire
status: confirmed
by: claude
created: 2026-12-15T05:25:00+00:00
concerns: core/woods_rules.py, core/assistant_turn.py
from: commit:1c4f4e20967125d4dc04e241d0fd1fe3e75fbff3
---
Sweep 54 added a CAMP row and route for a campfire that won't stay lit. Both first said (campfire|camp fire|fire), and the bare 'fire' took 'the fire won't stay lit', which sweep 34 sends to offgrid_rules' wood stove answer, because the new route block sits ahead of the older one. Narrowed both to campfire. Lesson: when a new outdoor row shares a plain noun with a house row (fire, stove, roof, water), make it name the outdoor thing; the related-test run catches it, but only if it is run before committing. Also: 'the bear got into the food' meets first_aid_floor's animal attack answer; floors are only widened, so it waits on Zac.
