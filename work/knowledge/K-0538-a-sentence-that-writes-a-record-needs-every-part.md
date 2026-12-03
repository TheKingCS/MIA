---
id: K-0538
kind: lesson
title: A sentence that writes a record needs every part of it read
status: confirmed
by: claude
created: 2026-12-03T17:03:34+00:00
concerns: routes, writes, orders
from: commit:bee0f298
---
Sweep 145 (18b058df) kept orders from his words; the review that followed (bee0f298) found nine ways the words wrote the wrong record: a lazy 'what' group swallowed 'yesterday' and 'from me' into the title; 'at $25' was taken as the whole price, not each; the count alternation tried 'a' before 'a dozen'; a two-word name group took 'Sarah tomorrow'; day_of drops 'next'; product_named's one-shared-word fallback priced a serving board as a cutting board; and 'Mike ordered lunch' passed because only the customer was gated. For any route that writes: give every trailing phrase (when, from whom, price each or total, the day) its own group outside the thing's name; put longer alternatives before their prefixes; match products and people by whole names only; gate on every noun being his (customer AND product), not one; and ask rather than write when a word reads two ways.
