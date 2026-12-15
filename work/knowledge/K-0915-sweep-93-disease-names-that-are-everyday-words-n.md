---
id: K-0915
kind: lesson
title: Sweep 93: disease names that are everyday words need their crop or lawn word
status: confirmed
by: claude
created: 2026-12-15T23:21:18+00:00
concerns: core/land_rules.py, core/assistant_turn.py
from: commit:12e2bbe3831a39e9939687f79d02d476ce304ee4
---
Lawn and yard statements went to the model; new LAWN rows in core/land_rules.py answer them. The nearby check caught 'the sweater has a red thread loose' getting the red thread lawn disease answer. Red thread, dollar spot and fairy rings are also everyday phrases, so each row now needs lawn, grass, yard or turf in the sentence.
