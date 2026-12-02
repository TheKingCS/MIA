---
id: K-0529
kind: lesson
title: An exception added to the emergency floor's _FIGURE removes words: make it narrow, or real fires go 
status: confirmed
by: claude
created: 2026-12-02T20:05:24+00:00
concerns: core/first_aid_floor.py
from: commit:366c2cf5, commit:61712881
---
To stop "how do I build a fire in the rain?" getting the fire emergency's "get out now", a _FIGURE alternative (build/start/light/keep a fire, its context optional) was added (commit 366c2cf5). kinds() removes _FIGURE's matched words and re-checks the rest, so the bare verb + "fire" came out of real emergencies too: "the kids are trying to light a fire in the garage" and "keep the fire in the fireplace, it's spreading to the rug" went quiet, and teach()/topic_kinds() (which reject the whole text on any _FIGURE match) lost burn first aid for "a burn I got building a fire". A fresh review caught it; fixed in 61712881 by requiring a how-to question AND an outdoor or weather context. Rule: any new _FIGURE alternative must be anchored on both sides (the question's opening and a safe context), and its test must list real emergencies said with the same words.
