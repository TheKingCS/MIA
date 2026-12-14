---
id: K-0852
kind: lesson
title: A thing burning out isn't a fire, and a heater's first-run dust smell isn't either
status: confirmed
by: claude
created: 2026-12-14T19:25:12+00:00
concerns: core/first_aid_floor.py, core/house_fixes.py, core/assistant_turn.py
from: commit:306272df
---
Sweep 30 (2026-12-14): 'the light bulb keeps burning out' and 'the furnace smells like burning dust' got the fire floor's 'get out now'. The never-a-fire list in core/first_aid_floor.py now drops just a bulb or fuse burning out, and a heater's burning dust only when no smoke, flames, sparks, plastic or wires follow in the sentence (the exclusion removes the matched words, so without that lookahead 'burning dust and there is smoke' lost its alarm). Also: a broad 'pipes ... bang' alternative on the new boiler row took sweep 17's 'the pipes are banging'; the related run caught it and the alternative came out. Grep older sweeps' tests for a subject before widening a row.
