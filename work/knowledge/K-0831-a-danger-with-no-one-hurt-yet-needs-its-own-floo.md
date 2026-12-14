---
id: K-0831
kind: lesson
title: A danger with no one hurt yet needs its own floor, not the person floor's call-now opening
status: confirmed
by: claude
created: 2026-12-14T06:32:49+00:00
concerns: core/shelter_floor.py, core/first_aid_floor.py, core/talk_it_out.py
from: commit:66a4064f
---
The person floor's reply always opens 'Call your emergency number now', which is wrong for a tornado warning or lightning close by, where the first thing is shelter. core/shelter_floor.py (2026-12-14) gives its own first steps, with the region's number only where calling is part of it. Its words need a person or a car as the subject ('my phone is stuck in the mud' stays quiet), a cold number for a cold house, and outdoor words for being lost ('lost in the menu', bare 'I'm lost' stay quiet). The person floor's fire kind heard 'can't get out' as 'can't get the fire out'; it now needs 'it', 'the fire' or 'the flames'.
