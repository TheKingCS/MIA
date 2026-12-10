---
id: K-0597
kind: implementation
title: Trouble sweep round two: smoking batteries on the floor, six fixed answers
status: confirmed
by: claude
created: 2026-12-10T11:33:29+00:00
concerns: core/first_aid_floor.py, core/fix_rules.py, core/animal_facts.py
from: commit:39da0f43
---
The emergency floor's fire pattern listed outlets, chargers and appliances 'smoking' but not batteries or inverters; 'the battery is smoking' was silent. Added battery, battery bank, inverter, power station and e-bike battery, with the phrasings in the never-misses list. core/fix_rules gained a hot battery (dangers first: stay back if swelling, hissing or too hot to touch; never water on lithium), solar not charging (in order, ending with the disconnect order), an electric fence (charger, ground rods, shorts; charger off before touching), and a septic backing up. core/animal_facts gained the egg float test and a swarm. Routes were checked against readings ('my battery is at 80 percent', 'the batteries are full') so a status sentence never gets a trouble answer.
