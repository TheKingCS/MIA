---
id: K-0847
kind: lesson
title: A tool's last-resort answer should need the words that ask for it
status: confirmed
by: claude
created: 2026-12-14T16:59:46+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:e27d8572
---
Sweep twenty-five: animal_facts.say ended by giving the gestation of any animal named, so 'the dog keeps shaking his head', 'the dog has diarrhea' and a dozen more got 'A dog carries about 63 days' whenever anything reached it. Now the gestation needs _ASKS_CARRYING (pregnant, carry, due, bred, kidding...), an animal named without it gives '' (the turn's own-tool check and the animal floor both treat that as no answer), and 'which animal?' stays for none named, which bee_sweep_five pins. 'Litter' had the same trouble (cat litter read as kittens). Two new rows reached too far and the run caught them: 'won't use the litter box' and 'dog smell in the house' keep their older rows, so a new row for a statement should name the subject as the statement says it.
