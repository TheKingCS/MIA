---
id: K-0838
kind: lesson
title: A table's own ask gate can hide rows it already has
status: confirmed
by: claude
created: 2026-12-14T11:22:25+00:00
concerns: core/garden_trouble.py, core/did_it.py
from: commit:1935a434
---
Sweep sixteen: garden_trouble had rows for blossom end rot, deer, slugs, powdery mildew and hornworms, but its _ASK gate only let through a sentence opening 'my' or a question, so 'there are slugs everywhere' and 'the deer ate my beans' went to the model. Before writing a new row, test the table's patterns and its gate separately. The gate now also hears 'there are', 'the <pest>', 'something dug/is eating' and 'I planted'; nearby everyday sentences with those openings are checked to stay None.
