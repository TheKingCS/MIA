---
id: K-0823
kind: lesson
title: A guard checked before the specific table can take its questions
status: confirmed
by: claude
created: 2026-12-14T02:33:34+00:00
concerns: core/animal_facts.py
from: commit:762dedf3
---
In the fifth mixed sweep (2026-12-14) 'how do I keep bees from swarming?' went to the model, and animal_facts.say gave BEES_SWARM (what to do with a swarm that's out) because say's swarm check runs before bee_answer, whose BEES_HOW holds the preventing-swarms row. 'How do I prevent a swarm?' only worked because it names no bees or hive. The fix: the swarm check skips prevent/stop/keep ... swarm, and the preventing row hears 'keep'. When a question gets a near-miss answer from a general check, look for an earlier guard in the function, not just the table.
