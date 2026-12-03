---
id: K-0535
kind: lesson
title: A length of time in his words isn't always a length to swap
status: confirmed
by: claude
created: 2026-12-03T09:24:41+00:00
concerns: core/follow_through.py, core/assistant_turn.py, tests/live_model_check.py, core/assistant_plan_actions.py
from: commit:ad5966bf, commit:0c5afd38
---
A follow-up like "and a month?" swaps the question's one length of time (core/follow_through._span_swap). The suite and a fresh review found four places where a span isn't a length asked: a rate ("a dozen eggs a day", so a span said with "a" counts only after for, over, in or through), how often ("paid every 2 weeks"), an age ("a 6 month old pig") and a thing's size ("my 2 week vacation": a number with a singular unit before a noun). The same review found the bare word "oil" let a drain-clog lye question through to a soap recipe (a gate must want an amount of the thing, never the word), a size taken from another question or from lumber ("2x6 floor joists") for a shed's materials, and a nap ("I just slept 2 hours") overwriting last night's sleep, since the store replaces a night logged again. And: a reviewer's own script built the live-check context directly and wrote three entries to his real inventory usage log, because live_model_check redirected the items file but not its usage log. It now redirects both; whole-turn checks go through tools/turn_probe, which runs under a throwaway MIA_HOME.
