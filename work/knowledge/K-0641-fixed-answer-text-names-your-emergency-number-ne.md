---
id: K-0641
kind: decision
title: Fixed answer text names 'your emergency number', never 911
status: confirmed
by: claude
created: 2026-12-11T06:06:41+00:00
concerns: core/house_fixes.py, core/home_urgent.py, core/body_sums.py, core/animal_care.py, core/trade_jobs.py, core/trades.py
from: commit:916ff1d8
---
Static answer strings in core (house_fixes.HOT_ELECTRIC, home_urgent, body_sums, animal_care, trade_jobs, trades) said 'call 911'. MIA's emergency numbers follow the person's country (core/region.py), and the first-aid and safety floors format the region's own number; fixed strings can't, so they say 'your emergency number'. Where a function has the context, pass region_for(context).emergency instead (outdoor_work.judge already takes it). Tests that asserted '911' now assert the phrase.
