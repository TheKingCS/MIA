---
id: K-0518
kind: lesson
title: A product word in a question is a good only as the head noun: check the word before and after it
status: confirmed
by: claude
created: 2026-12-01T22:25:44+00:00
concerns: core/farm_prices.py, core/log_scale.py, core/assistant_turn.py
from: file:core/farm_prices.py, review:2026-12-01-sweep-25
---
Sweep 2026-12-01 (log scale, sawmill, farm prices). farm_prices.named first matched any good word anywhere, so air fryer was a rabbit, cough syrup maple syrup, goat feed a goat, honey extractor honey, beef jerky beef hanging weight, Easter eggs a dozen farm eggs, and the verb does a dairy doe (caught before review). Now the word before must be an article, quantity, origin or modifier word (_BEFORE) and the words after must be the end or the price frame (_AFTER); a product name uses its own longest-word match (product_good) since a name has no sentence frame. Store names block a sale, but farm store and breeding stock must not. Also: putting a # comment after the first item of a line that continues a tuple comments the rest out; and a regex alternation like (?:i|we )? makes the space belong to we only.
