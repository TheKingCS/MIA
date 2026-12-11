---
id: K-0656
kind: lesson
title: Pest sweep: garden_trouble needs _ASK as well as a row
status: confirmed
by: claude
created: 2026-12-11T12:34:25+00:00
concerns: core/garden_trouble.py, core/assistant_turn.py
from: commit:83696c03
---
Twenty-one TROUBLES rows went first, with a small route for remedies. garden_trouble.trouble returns None unless _ASK hears a question about dealing with a trouble, so "what is damping off", "is diatomaceous earth safe" and "why won't my squash set fruit" needed _ASK widened as well as their rows; a row also has to cover the word order people use ("won't my squash set fruit", not only "squash won't set fruit").
