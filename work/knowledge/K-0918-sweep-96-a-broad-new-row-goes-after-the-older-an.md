---
id: K-0918
kind: lesson
title: Sweep 96: a broad new row goes after the older answers it overlaps
status: confirmed
by: claude
created: 2026-12-16T01:02:24+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:9281993e12ebfec5453d4249c412580858febae5
---
Sheep, pig and cattle statements went to the model; new rows in core/animal_facts.py answer them. Rows for wool loss, flystrike, pinkeye, mastitis and pig diarrhea put first in STOCK_THREE took nine older questions (pinkeye in cattle, fly strike, a cow's mastitis, sheep maggots) from their own answers, and those sweeps' tests failed. They now sit at the top of PIGS_TWO, last in the chain, so they only answer what nothing older did. 'Ram' and 'pigs' also name a truck and guinea pigs.
