---
id: K-0547
kind: lesson
title: A schedule nobody has started never comes due: give it a starting day, not a false last done
status: confirmed
by: claude
created: 2026-12-30T23:46:55+00:00
concerns: core/asset_upkeep.py, core/upkeep_lookup.py, core/maintenance_manager.py
from: dec:DEC-0307
---
Maintenance tasks count from last_completed, so a schedule added to a new asset would sit at "never done" for ever. Tasks MIA finds carry starts_on (the day he got it) and, at the first odometer reading, starts_at_meter (the last mark the schedule already passed: a car at 95,000 miles has its 100,000-mile plugs due in 5,000). Neither is written as done. They share one odometer; a task he made doesn't join, because its readings may be miles since its last service. For the schedule itself, look for a source that publishes its data for programs before reaching for a search and the model: VehicleSymptoms.com gives the makers' tables by year, read in code with no number guessed. What went wrong first: taking the shortest interval over 30 years of tables said coolant every 20,000 miles, and a fluid level check was taken for a fluid change; the middle interval and a separate _check key fixed them.
