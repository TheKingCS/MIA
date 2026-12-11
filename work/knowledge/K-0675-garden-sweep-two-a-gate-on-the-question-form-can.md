---
id: K-0675
kind: lesson
title: Garden sweep two: a gate on the question form can hide good rows
status: confirmed
by: claude
created: 2026-12-11T21:09:01+00:00
concerns: core/garden_trouble.py
from: commit:06cf387d
---
garden_trouble only answers when _ASK hears a do-something or why question, so "what is blossom end rot?" got nothing though its row existed. _ASK now hears what-is followed by a trouble word (rot, bugs, borers, beetles, worms, blight, mildew, bolting), and a test checks a variety or crop rotation is never taken for a trouble.
