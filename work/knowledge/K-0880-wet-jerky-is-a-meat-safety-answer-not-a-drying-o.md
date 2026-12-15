---
id: K-0880
kind: lesson
title: Wet jerky is a meat safety answer, not a drying one
status: confirmed
by: claude
created: 2026-12-15T07:01:27+00:00
concerns: core/kitchen_making.py, core/assistant_turn.py
from: commit:2f56cbf86754d4615369e5835855ae4eeea88803
---
Sweep 58: 'the jerky came out wet' would have matched the general chewy-dehydrated-food row, which says to dry at 125 to 135 F: right for fruit, unsafe for meat. A jerky row now comes first in MEAT and holds meat to 160 F inside (165 poultry) before drying. Also, the sauerkraut row's 'fermented \w+' took 'fermented pickles are soft' from the soft-pickle row; it now skips pickles. 'The wine smells like rotten eggs' meets first_aid_floor's gas leak answer; floors are only widened, so it waits on Zac.
