---
id: K-0846
kind: lesson
title: Try every rule table before writing a row, and skip a catch-all
status: confirmed
by: claude
created: 2026-12-14T16:30:10+00:00
concerns: core/land_rules.py, core/equipment_rules.py, core/house_fixes.py
from: commit:095aaf22
---
Sweep twenty-four: 18 of the 24 yard troubles the model got already had an answer in some table (land, equipment, shop, house, garden_trouble); only the routes were missing. A script that calls every core/*_rules and *_facts function on each sentence finds them, but animal_facts.say answers anything ('Which animal?') and must be left out of it. When two tables answer (a leaning tree: craft's felling, land's hazard), route to the one that fits the statement. A smoking engine keeps the fire floor: it can be a grass fire, so that's not a wrong-word case to narrow.
