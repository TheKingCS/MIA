---
id: K-0908
kind: lesson
title: Read the old row's answer before writing a new one beside it
status: confirmed
by: claude
created: 2026-12-15T19:54:12+00:00
concerns: core/kitchen_making.py
from: commit:58b7003e06f68fb20e5924566f2e71af78f79bb9
---
Sweep 86 added a 'pie crust shrank' row, and sweep 8's test caught it taking 'why did my pie crust shrink?' from the old tough pie crust row, whose answer already explains shrinking. The new row was taken out and the old pattern widened for 'shrank' and 'shrunk'. Grepping for the noun finds the row; reading its answer shows whether it already covers the trouble.
