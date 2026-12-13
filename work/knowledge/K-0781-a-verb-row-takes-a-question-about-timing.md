---
id: K-0781
kind: lesson
title: A verb row takes a question about timing
status: confirmed
by: claude
created: 2026-12-13T09:58:27+00:00
concerns: core/body_sums.py
from: commit:220ffb69
---
In core/body_sums.py the quitting-caffeine row matched any stop drinking coffee, so "when should I stop drinking coffee before bed?" (a timing question) got how to cut caffeine. The sleep sweep gave it a look-ahead skipping before bed, bedtime and at night. Inside the new SLEEP table, a general good-sleep row also took white noise until it skipped noise words; probe each new question through body_rule after adding the table, since rows inside one table compete too.
