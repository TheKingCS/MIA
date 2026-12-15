---
id: K-0889
kind: lesson
title: Pond statements: a row that answers the noun can answer the wrong question
status: confirmed
by: claude
created: 2026-12-15T11:20:37+00:00
concerns: core/land_rules.py, core/assistant_turn.py
from: commit:62818653e8adb9a68d833d26b78f56ab30794440
---
Sweep 67 found 'the pond has duckweed on it' answered by land_rules' duckweed-as-feed row and 'the pond has mosquitoes' by woods_rules' repellent row: right noun, wrong need. The pond weed row was widened to hear duckweed after 'pond', and a pond mosquito row (Bti, fish, moving water) put ahead in POND. Read the answer a probe returns, not only whether one came back.
