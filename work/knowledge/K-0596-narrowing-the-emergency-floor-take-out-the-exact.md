---
id: K-0596
kind: lesson
title: Narrowing the emergency floor: take out the exact everyday phrase, and look for misses while there
status: confirmed
by: claude
created: 2026-12-10T11:11:24+00:00
concerns: core/first_aid_floor.py, core/fix_rules.py, core/animal_care.py, core/assistant_turn.py
from: commit:5b974f88
---
The trouble sweep (2026-12-10) found 'my well water smells like rotten eggs' answered with the gas-leak 'leave now'. The floor's rule is that a miss is worse than a false alarm, so the fix only takes the water's own phrase out through _FIGURE ('[well|hot|tap...] water smells/tastes like rotten eggs|sulfur'); everything else in the sentence is still checked, and 'the water heater smells like rotten eggs' (a gas appliance) and a room's smell still alarm. Testing the narrowing turned up a real miss: 'the stove is hissing gas' / 'I hear gas hissing' had no words, now added to the gas pattern and to tests/test_first_aid_floor_never_misses.py. Second lesson: a broad gated route ('any sentence with an animal, gated by care_rule') took requests ('remind me to vaccinate the goats') and broke four regex-level sweep tests; routes must say their question's own shape, one alternative per phrasing.
