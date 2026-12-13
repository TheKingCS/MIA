---
id: K-0799
kind: lesson
title: Garden pest sweep: the question gate hid answers that existed
status: confirmed
by: claude
created: 2026-12-13T15:38:02+00:00
concerns: core/garden_trouble.py
from: commit:da8f3ede
---
garden_trouble.trouble returns None unless _ASK matches the question form, so neem, DE, beneficial insects and squash pollination answers were missed for "is neem oil safe", "should I use", "what are good bugs" and "what is wrong with". Widen _ASK before writing new rows.
