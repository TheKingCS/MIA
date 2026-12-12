---
id: K-0738
kind: lesson
title: Shipping sweep: a word shared with canning and taxes needs a fence
status: confirmed
by: claude
created: 2026-12-12T19:57:25+00:00
concerns: core/money_rules.py, core/assistant_turn.py
from: commit:1ac090b7
---
A shipping sweep sent 39 of 40 questions to the model; processing time got the canning answer. A SHIPPING table in core/money_rules answers them, checked first. Returns had to exclude tax returns and processing time had to exclude canning words (jars, beans, pressure), or the new rows would have taken older answers. Carrier prices change, so none is said as fixed; USPS services go through _us_rule.
