---
id: K-0925
kind: lesson
title: A canning safety answer that's checked first wins; don't duplicate it
status: confirmed
by: claude
created: 2026-12-16T05:22:52+00:00
concerns: core/kitchen_making.py
from: commit:1d69b3e824f3251480681f5ed4b04af5d0c18e3d
---
Sweep 103: 'the green beans in the jars look cloudy' already reached FOOD_SAFE's spoilage answer, which kitchen_making checks before CANNING; a softer CANNING row about starch would never fire, so it was dropped and the safe answer kept. Lid and frozen rows needed guards: a trash can lid that popped off and frozen pizza matched until the rows named canning lids and vegetables.
