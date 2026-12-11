---
id: K-0644
kind: lesson
title: Money sweep two: a tool's trigger phrase can catch a question a route should own
status: confirmed
by: claude
created: 2026-12-11T07:18:24+00:00
concerns: core/money_rules.py, core/assistant_turn.py, core/side_start.py
from: commit:0d0e31a6
---
26 of 40 money questions went to the model; money_rules got 25 rows at the end of RULES and a strict money_rule route. 'do I need to file taxes for my side business?' reached side_business_start through its trigger phrase 'side business'; a route (own tools run first) now sends it to money_rules' side_tax. US-only rules use _us_rule(text, elsewhere) so credit bureaus, IRAs, IRS deductions, IdentityTheft.gov and ag valuation are said only where region.country_of is US; the test monkeypatches country_of to GB. Example amounts carry no currency sign. Pricing questions were left alone because they belong to the business tools awaiting Zac's call on H-0104.
