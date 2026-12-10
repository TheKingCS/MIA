---
id: K-0621
kind: lesson
title: Emergency floor round five: indirect speech is where misses live
status: confirmed
by: claude
created: 2026-12-10T21:16:11+00:00
concerns: core/first_aid_floor.py, tests/test_first_aid_floor_never_misses.py, tests/test_safety_floor.py
from: commit:844fcf97
---
Round four (textbook phrasings) found 4 of 40 misses; round five, the same emergencies said roundabout or half-said ('he's just staring and won't answer', 'mom's breathing is weird and gurgly', 'there's a guy lying in the road'), found 20 of 40. Probe with indirect speech. The additions sit as each kind's first alternative. Writing test lists from a script: use json.dumps for each line, not repr with a quote swap, or apostrophes break the file. A crisis line belongs in tests/test_safety_floor.py MUST_TRIGGER, not the first-aid never-misses list.
