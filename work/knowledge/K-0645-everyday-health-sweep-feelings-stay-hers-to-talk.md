---
id: K-0645
kind: lesson
title: Everyday-health sweep: feelings stay hers to talk through, and every row says its red flags
status: confirmed
by: claude
created: 2026-12-11T07:42:39+00:00
concerns: core/body_sums.py, core/assistant_turn.py
from: commit:621dec99
---
22 of 40 everyday health questions went to the model; core/body_sums got 18 rows at the end of RULES and a strict body_rule route. 'How do I deal with stress' and 'how do I stop overthinking' were deliberately left out of any table: they can be someone wanting to talk, which is her conversation's (talk-it-out), not a tip list. Each row names when it's a doctor's and when it's the emergency number (back pain with groin numbness or bladder loss, BP 180/120 with symptoms, a hot swollen calf as a possible clot, trouble breathing after a tick bite). The test checks real emergencies in the same words still reach first_aid_floor.detect, and a dog's tick stays away.
