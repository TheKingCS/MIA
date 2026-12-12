---
id: K-0741
kind: lesson
title: Content sweep: a how-to beside an action of the same words
status: confirmed
by: claude
created: 2026-12-12T20:07:14+00:00
concerns: core/money_rules.py, core/assistant_turn.py
from: commit:ae9cf67e
---
A content sweep sent all 40 posting and video questions to the model. A CONTENT table in core/money_rules answers them. "How do I make a reel?" is a question, but "make a reel" is the draft_post action, so the route takes only the question forms; a test checks the action words still are not routed to the how-to. Engagement needed a look-ahead so an engagement ring stays out.
