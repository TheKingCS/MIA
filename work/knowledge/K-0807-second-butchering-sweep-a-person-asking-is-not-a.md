---
id: K-0807
kind: lesson
title: Second butchering sweep: a person asking is not a person hurt
status: confirmed
by: claude
created: 2026-12-13T19:20:53+00:00
concerns: core/first_aid_floor.py, core/kitchen_making.py
from: commit:a89536a4
---
The floor quiets an animal's emergency only when no person is named, and the I in how do I scald a pig counted as one, so a butchering how-to got the burn's first aid. The fix takes out only the scalding-work words (_SCALD_WORK: a carcass, milk, jars) and only in a question with nothing happening and no one hurt, so every scald said to have happened still reaches the floor; tests list the near cases (I got scalded scalding a pig, he scalded the chicken and himself). Never widen a floor exclusion past the exact words that were wrong.
