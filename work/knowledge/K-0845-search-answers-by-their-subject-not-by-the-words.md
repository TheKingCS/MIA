---
id: K-0845
kind: lesson
title: Search answers by their subject, not by the words of the question you tried
status: confirmed
by: claude
created: 2026-12-14T15:46:05+00:00
concerns: core/house_fixes.py, core/craft_rules.py
from: commit:37f4cb3a
---
Sweep twenty-three: a new 'clothes that shrank' row and route took 'my sweater shrank' from craft_rules' 'Unshrinking a wool sweater' row, which sweep eight pins; the related run caught it. A check of 'how do I unshrink a shirt' had found nothing because that row only hears sweaters and wool. Grep the answer tables for the subject's every word (shrank, shrunk, unshrink) before adding a row, and leave the narrower row its sentences. Also: a note on why a row is narrow belongs in a code comment, never in the answer text.
