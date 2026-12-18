---
id: K-0938
kind: lesson
title: A plan said in passing is offered for the calendar, never added on its own
status: confirmed
by: claude
created: 2026-12-18T04:09:57+00:00
concerns: core/plan_mentions.py, core/talk_it_out.py, core/assistant_turn.py
from: dec:DEC-0054, task:sweep-167
---
core/plan_mentions.py (mixed sweep 167, 2026-12-18): 30 of 30 plans said with a day ("I have a dentist appointment Thursday at 2", "I need to call the plumber tomorrow") went to the model and nothing was kept. Now noticed() reads a few first-person shapes in code, offer_after asks once after her reply (never in private, never with another offer this turn, never when the calendar already has a match that day), and only "add it" adds it through event.add as the person, undoable. Why "add it" and not a bare yes: her reply may itself end in a question, so a yes could answer that instead (life_notes' "keep it" for the same reason). What went wrong on the way: "I have to mail a package" read as "I have <a thing>" until the need-to shape went first; "the 22nd" read "the" as a month; calendar_move.day_of reads "next Friday" on a Friday as today, so _day moves it a week. The turn probe's stand-in model raises, so the offer can only be seen in tests/test_plan_mentions.py's whole-turn test, with a stand-in reply.
