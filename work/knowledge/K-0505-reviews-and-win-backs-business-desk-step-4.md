---
id: K-0505
kind: implementation
title: Reviews and win-backs (business desk step 4)
status: confirmed
by: claude
created: 2026-12-01T04:08:06+00:00
concerns: core/customer_care.py, core/web_business.py, web/business.js
from: commit:84d37ce3
---
core/customer_care.py: an order has no delivered date, so the daily check notes the day it first sees one Delivered (customer_care.json) and proposes a review request three days on; Etsy orders are skipped since Etsy asks its buyers itself. Regulars gone quiet come from best_customers.ranked and get one note in QUIET_DAYS. Both are action cards for his yes that only draft; he presses Send. Same pattern as quote_followups: register the topic in REASONS, CHECKS_THAT_ONLY_OFFER, at_rest PUBLIC, retention, loop_coverage, the manifest tiers and background list, and the DAILY_CHECKS count test. What went wrong: a heredoc turned regex backslash-b into a backspace in assistant_turn.py; patch scripts with regexes go through Write.
