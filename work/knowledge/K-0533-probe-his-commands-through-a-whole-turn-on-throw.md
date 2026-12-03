---
id: K-0533
kind: lesson
title: Probe his commands through a whole turn on throwaway data, not route by route
status: confirmed
by: claude
created: 2026-12-03T07:24:03+00:00
concerns: core/assistant_turn.py, core/reminders_view.py, core/did_it.py, tools/turn_probe.py
from: commit:f5829098
---
A route-by-route probe (assistant_turn._own_tool_for with an empty context) can only see own-tool routes, so it showed everyday commands as gaps it could not judge and missed real bugs. Running each sentence through run_assistant_turn on tests/live_model_check's throwaway context, with the model stubbed to refuse (tools/turn_probe.py), showed which sentences really reach code: it found "remind me to feed the chickens at 6pm" and "add eggs to my shopping list" going to the model, "... at 6 tonight" making an 8 pm event titled "Feed the chickens at 6", and "put eggs on my shopping list" kept by did_it as a thing done. Use tools/turn_probe for command and his-own-records sweeps; a model line may still be a question plan, so read the sentence before building. A fresh review of the fix then found a day said inside the task ("pay rent on the 5th at 9") becoming an alarm today: a time-with-no-day path must refuse any date said anywhere.
