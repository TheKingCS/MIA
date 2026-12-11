---
id: K-0666
kind: lesson
title: A care question about an animal must never fall through to its gestation
status: confirmed
by: claude
created: 2026-12-11T16:31:44+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:1863457a
---
Forty pig and cattle questions went through whole turns; 27 went to the model. Called directly, say() answered most of them with the animal gestation (its last fallback), so routing them without rows would have given wrong answers. animal_facts.STOCK gained first rows, the sweep test asserts no care answer contains a gestation, and the route was built from the rows. Extracting rows from a block with a two-line comment needs the start after the comment.
