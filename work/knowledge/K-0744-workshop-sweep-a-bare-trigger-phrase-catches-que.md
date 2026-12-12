---
id: K-0744
kind: lesson
title: Workshop sweep: a bare trigger phrase catches questions it was never for
status: confirmed
by: claude
created: 2026-12-12T21:08:50+00:00
concerns: core/craft_rules.py, core/assistant_requirement_actions.py, core/assistant_turn.py
from: commit:e5607caf
---
A workshop sweep sent 34 of 40 questions to the model. what_is_worth_buying had the trigger "should i buy", so "what tools should I buy first for woodworking?" got "Nothing I have found meets one of your projects needs yet." Trigger phrases are matched anywhere in a sentence: keep them as specific as the tool ("should i buy it"). A WORKSHOP table in core/craft_rules answers the setup questions.
