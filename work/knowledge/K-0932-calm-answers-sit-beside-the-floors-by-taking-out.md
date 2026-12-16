---
id: K-0932
kind: lesson
title: Calm answers sit beside the floors by taking out only their own words
status: confirmed
by: claude
created: 2026-12-16T09:30:38+00:00
concerns: core/calm_checks.py, core/safety_floor.py, core/first_aid_floor.py, core/animal_floor.py, core/shelter_floor.py
from: commit:f7cc9ecd, dec:DEC-0314
---
DEC-0314: everyday sentences that only sounded like emergencies (a smoking mower, a chirping smoke alarm, limp carrots, a small kitchen cut) get a calm answer from core/calm_checks.py. The floors call calm_checks.without() first, which removes only each phrase's own words, so anything said beside it is still checked. Exclusions are checked on the whole sentence, not as a lookahead after the phrase: my first try missed 'the propane tank smells like rotten eggs' because 'propane' came before the matched words, and the gas leak lost its floor. The calm answer also steps aside whenever any floor answers. Carbon monoxide alarms stay on the floor (an older test caught that), and a kitchen cut said to be bad, deep or not stopping keeps the crisis words (test_talk_it_out caught it).
