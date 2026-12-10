---
id: K-0598
kind: test-procedure
title: Probe the emergency floor directly with a list of real phrasings for the place
status: confirmed
by: claude
created: 2026-12-10T11:56:57+00:00
concerns: core/first_aid_floor.py, tests/test_first_aid_floor_never_misses.py
from: commit:771b533d
---
Two misses turned up by accident in whole-turn sweeps (gas hissing, a smoking battery), so I tried the floor directly: first_aid_floor.detect over 59 homestead emergencies and 27 everyday farm sentences. 31 real ones reached nothing; farm machinery, grain and pits, lightning, floods, livestock injuries, insulin and a third person's suicide threat had no words at all. The fix added kinds (trapped, lightning, flood, injury, diabetes, crisis_other) with steps from OSHA/extension farm rescue, NWS lightning and flood, Red Cross/AHA first aid and ADA low-sugar guidance; crisis_other fills {crisis} from the person's Region so its line is never a wrong number. Every phrasing went into tests/test_first_aid_floor_never_misses.py. Repeat this probe for any new kind of life MIA is used in (the business's workshop, the kitchen, the road): write the real phrasings first, then the everyday ones.
