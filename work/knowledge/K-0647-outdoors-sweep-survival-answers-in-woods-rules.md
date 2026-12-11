---
id: K-0647
kind: lesson
title: Outdoors sweep: survival answers in woods_rules
status: confirmed
by: claude
created: 2026-12-11T08:26:03+00:00
concerns: core/woods_rules.py, core/assistant_turn.py
from: commit:26fa5700
---
Fourteen outdoors questions got rows at the top of woods_rules.RULES and a strict woods_rule route. What went wrong: a negative lookahead without ^ did nothing under re.search (it just matched later, past the excluded word), so "keep from getting lost" got the lost answer and "ticks off my dog" the human one; anchoring as ^(?!...)[^?]*? fixed both. Bear, mountain lion and stranded answers say your emergency number, never 911.
