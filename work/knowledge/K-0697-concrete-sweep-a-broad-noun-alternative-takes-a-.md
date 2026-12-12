---
id: K-0697
kind: lesson
title: Concrete sweep: a broad noun alternative takes a more specific question
status: confirmed
by: claude
created: 2026-12-12T04:06:31+00:00
concerns: core/shop_facts.py
from: commit:292ccd65
---
In shop_facts CONCRETE the laying-block row matched any "block wall", so "how do I waterproof a block wall" got block-laying steps; a negative lookahead only looks forward, and the verb came before. Fixed by placing the waterproofing row first. Check every question in a sweep against the answer head, not only that something answered.
