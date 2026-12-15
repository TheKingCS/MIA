---
id: K-0901
kind: lesson
title: Home dairy sweep: a broad old row can hide a new one, and shell quoting inside a raw string
status: confirmed
by: claude
created: 2026-12-15T16:50:59+00:00
concerns: core/kitchen_making.py, core/animal_facts.py, core/assistant_turn.py
from: commit:3a778646696e9bdfce099d581f34cc2e73cab804
---
Sweep 79's new 'milking machine losing suction' row never answered, because the older GOATS_TWO-era row matching any 'milking machine' is checked first in animal_facts.say; it got a negative lookahead for lost suction or vacuum instead of moving rows. The aging-cheese rind mold row went into kitchen_making's FOOD_SAFE, which is checked before DAIRY, so the store-cheese mold answer doesn't take it. A slip worth remembering: writing an apostrophe into a Python r-string from a quoted heredoc with the shell's '"'"' trick splits it into a non-raw string, turning every \b after it into a backspace; grep for a literal backspace after every regex edit caught it.
