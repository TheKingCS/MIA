---
id: K-0517
kind: lesson
title: Match a record against another store item by item, never by subtracting totals; and guard every mone
status: confirmed
by: claude
created: 2026-12-01T22:09:33+00:00
concerns: core/egg_sales.py, core/assistant_turn.py, core/rent_collected.py, core/homestead_sums.py
from: file:core/egg_sales.py, review:2026-12-01-sweep-24
---
Sweep 2026-12-01 (extra eggs, egg profit, hay window, feed spend, rent owed). A fresh review found: Animals & Feed plus the flock book de-duplicated by max(0, flock total minus budget total), so a vet bill hid unlogged feed bags: match bag by bag (same amount within 3 days, each expense once; assistant_turn._flock_feed_not_in_budget). hens_for_profit divided by a clamped 0.01 margin when a price did not cover cost and answered 360000 hens: say the break-even instead. A 30-day feed cost a dozen in a molt month was 16 dollars: sanity-band it against the typical figure. A rental seen as owing must be still rented (not sold, vacant, for sale), and rent paid a few days early counts. A forecast answer must drop past days, say loading as loading, and respect the season. Also: Python heredocs through Bash still turn a backslash-b into a backspace; check for chr(8) after every patch, including inside test strings.
