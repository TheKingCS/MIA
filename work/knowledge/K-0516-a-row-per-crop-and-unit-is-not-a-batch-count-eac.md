---
id: K-0516
kind: lesson
title: A row per crop and unit is not a batch: count each record once; and the object of the question must 
status: confirmed
by: claude
created: 2026-12-01T21:53:17+00:00
concerns: core/harvest_log.py, core/food_plan.py, core/assistant_turn.py
from: file:core/harvest_log.py, review:2026-12-01-sweep-23
---
Sweep 2026-12-01 (fruit bearing, one crop put by, firewood price, layers, buy or grow). A fresh review found: harvest_log.year() gives every (crop, unit) row its batches full cost, so summing rows counted a batch harvested in two units twice and left out a failed batch: sum each grow-lab batch once (harvest_log.plantings_cost). food_plan.crop_row matched any crop word anywhere, so pea soup, carrot cake, pepper jelly and coffee beans became crops: when the question has the form jars of X / how much X should I, X itself must be the crop. A route making of firewood optional took phone cords and cable bundles. The canning shelf line matched by substring (peas in Peaches). A purchase date of just a year failed date.fromisoformat: read the year with a regex. Also: a test-run leak warning naming data/profiles/<id>/activity.json can be his running MIA (sealed with the real key), not a test: check the key before cleaning up.
