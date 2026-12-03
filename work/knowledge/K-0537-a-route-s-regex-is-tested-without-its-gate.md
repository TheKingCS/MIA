---
id: K-0537
kind: lesson
title: A route's regex is tested without its gate
status: confirmed
by: claude
created: 2026-12-03T16:09:23+00:00
concerns: routes, gates, testing
from: commit:1133b99e
---
Rounds 140-141 (commit 1133b99e) routed 'what should I charge for a birdhouse?' to product_margin, gated in _own_tool_for on product_named. The live turn was right ('charge for my time' names no product, so the gate sends it on), but tests/test_goods_price.py checks the first _OWN_TOOLS regex that matches, with no gate, and failed. So a new route that shares words with an older one also takes the older route's exclusions in its own regex (here price_my_goods' time/house/labor/job list), and a route about money names its subject ('how much tax should I set aside', never a bare 'how much should I put away', which test_third_sweep keeps with the model). Also: an invoice asked for by a person ('send an invoice to Sarah') finds her order by its customer's name in draft_invoice; it is only ever drafted.
