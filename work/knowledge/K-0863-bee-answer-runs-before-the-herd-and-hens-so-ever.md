---
id: K-0863
kind: lesson
title: bee_answer runs before the herd and hens, so every bee row needs a bee word
status: confirmed
by: claude
created: 2026-12-15T00:22:30+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:09f31397
---
A forty-first mixed sweep added bee rows. animal_facts.say calls bee_answer before stock_answer and hen_answer, with no gate, so a row matching 'the wax is dirty', 'the box is too heavy' or 'my smoker keeps going out' would answer candle wax, a moving box or a meat smoker as bees. Each new row needs bees, hive, colony, honey, beeswax, a super or 'bee smoker'; a test checks those everyday sentences get no bee answer.
