---
id: K-0739
kind: lesson
title: Online shop sweep: order rows from narrow to broad
status: confirmed
by: claude
created: 2026-12-12T20:00:53+00:00
concerns: core/money_rules.py, core/assistant_turn.py
from: commit:d4ec1a2d
---
An online shop sweep sent 38 of 40 Etsy questions to the model. An ONLINE table in core/money_rules answers them. The custom-orders row first took "price custom work" and "deposit for a custom order": the narrower rows must come before it. A bare deposit row would have taken security and bank deposits, so it needs custom work or an order. Platform rules (Star Seller, fees) change, so they are said as checkable, figures through money().
