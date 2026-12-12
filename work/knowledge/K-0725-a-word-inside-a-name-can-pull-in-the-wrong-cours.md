---
id: K-0725
kind: lesson
title: A word inside a name can pull in the wrong course lesson
status: confirmed
by: claude
created: 2026-12-12T14:38:20+00:00
concerns: core/lesson_answer.py, core/crop_growing.py, core/assistant_turn.py
from: commit:172e34ed
---
Fire cider got the bushcraft course's fire-making page because lesson_answer's fire pattern takes "make ... fire"; harvesting chamomile, echinacea and lavender got "which crop?" from harvest_when, whose crop list lacks herbs. Sweep routes go before harvest_when, and a name that holds another lesson's word (fire cider, sweet potato) goes into that lesson's NOT_ASKS. Herbal answers keep folk use as folk use, say the look-alikes, and carry the doctor line.
