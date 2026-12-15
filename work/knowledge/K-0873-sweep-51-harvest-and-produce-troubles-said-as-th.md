---
id: K-0873
kind: lesson
title: Sweep 51: harvest and produce troubles said as they are
status: confirmed
by: claude
created: 2026-12-15T04:32:58+00:00
concerns: core/garden_trouble.py, core/kitchen_making.py, core/first_aid_floor.py
from: commit:e879369f92d9a24d035aff02d61ed4c66f6f89f1
---
garden_trouble only answers when its _ASK gate hears the crop said as 'the ...', so new crops (sweet potatoes, herbs, basil) go into _ASK with their rows. first_aid_floor's unconscious pattern hears a bare 'went limp' anywhere, so 'the carrots went limp' gets the emergency answer before kitchen_making's limp vegetables row; narrowing a floor is Zac's call, so it was asked, not changed, and the sentence isn't routed.
