---
id: K-0693
kind: lesson
title: Land and starting sweep: US dollar figures in rule tables
status: confirmed
by: claude
created: 2026-12-12T02:36:32+00:00
concerns: core/land_rules.py, core/money_rules.py
from: commit:9c981476
---
A rule table answer with dollar figures must not show a dollar sign as the person own currency abroad. core/land_rules.py wraps such answers in _us_dollars (US: as written; elsewhere: US$ and a note), and land_rule now calls a callable answer with the context. US-only legal rules in core/money_rules.py use _us_rule with _FARM_ELSE pointing to the country own offices. Answers without a need for a figure drop it instead.
