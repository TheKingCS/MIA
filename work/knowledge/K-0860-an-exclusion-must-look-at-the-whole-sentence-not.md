---
id: K-0860
kind: lesson
title: An exclusion must look at the whole sentence, not only what follows
status: confirmed
by: claude
created: 2026-12-14T23:17:10+00:00
concerns: core/kitchen_making.py, core/house_fixes.py, core/assistant_turn.py
from: commit:682feaea
---
Sweep 38 (2026-12-14): the soft apples row excluded cooking words with a lookahead after 'soft', so 'the apples are baked soft' still got the storage answer. Exclusions for words that may come first now sit at the start: '^(?![^?]*\b(?:baked|boiled|...)\b)'. Also, a new jar row heard bulging and popped lids, which the thirteenth and twenty-seventh sweeps already answer with the botulism signs; it now hears only a seal lost on the shelf. A storage trouble that touches food safety follows USDA guidance in the answer itself.
