---
id: K-0827
kind: lesson
title: Probe statements against the floor too: the emergency words were all verb-first
status: confirmed
by: claude
created: 2026-12-14T03:57:50+00:00
concerns: core/first_aid_floor.py
from: commit:8cd78350
---
A ninth mixed sweep (2026-12-14) found 'my propane smells' and 'my propane tank smells' reached nothing, while 'I smell propane' got the floor's gas answer. Every gas alternative put the smelling first ('smell ... gas', 'gas smell', 'leaking gas'); none had the gas as the subject followed by the verb. The fix adds (gas|propane)( tank| line| stove| ... | grill)? (smells|stinks|reeks), widening only, and its test pairs it with what must stay quiet (propane's price, a gas station, filling a tank). When sweeping problems said as statements, put a few of the floor's own kinds in subject-verb form through the probe as well.
