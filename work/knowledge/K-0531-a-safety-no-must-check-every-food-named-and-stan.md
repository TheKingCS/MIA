---
id: K-0531
kind: lesson
title: A safety no must check every food named, and standing a lesson aside can drop its warnings
status: confirmed
by: claude
created: 2026-12-03T03:05:23+00:00
concerns: core/canning_times.py, core/lesson_answer.py, core/first_aid_floor.py
from: commit:739de3c6, commit:de2195cf
---
Canning (core/canning_times, core/lesson_answer, 2026-12-02). The first fix for "can I water bath green beans?" put a plain no first, but only for the food the matcher picked first: "tomatoes and green beans together" got the tomatoes' water-bath time, a botulism risk read as allowed. And making the course lessons stand aside for every low-acid word sent pumpkin, squash, soup and fish to a generic "use a tested recipe", dropping the lesson's own warnings (never pumpkin puree). The rule since: a safety refusal checks every item named, from the table's own words and a list of the other risky ones; it runs before any answer that could read as permission; it carries each item's own cautions; it never fires on the safe tested exceptions (vinegar recipes, ferments); and when a test makes an answer stand aside, check what the answer it hands over to says for each case it gave up. Have a second fresh review check a safety fix itself.
