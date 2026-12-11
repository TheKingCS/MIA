---
id: K-0667
kind: lesson
title: Goat and sheep care in code; check whole turns for lookalikes
status: confirmed
by: claude
created: 2026-12-11T17:33:27+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:a2dfb29c
---
Forty goat and sheep questions went through whole turns; 22 went to the model and most would have fallen to a gestation in say(). STOCK gained first rows. Checking lookalikes through whole turns found the pig sweep shot row answering a goat with a cow; its answer now covers cows, goats and sheep. A raw wool route took washing a wool sweater from the house answers (caught by cleaning sweep two); it now needs raw wool or fleece. Also: a cat with a redirect and no heredoc waits on stdin and hung a probe for 30 minutes.
