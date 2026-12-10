---
id: K-0599
kind: lesson
title: The emergency floor must not take a trouble another module already owns
status: confirmed
by: claude
created: 2026-12-10T12:18:27+00:00
concerns: core/first_aid_floor.py, core/home_urgent.py
from: commit:ae3e8934
---
When widening core/first_aid_floor.py, check core/home_urgent.py first: home_urgent.kind_of defers when the floor detects something, so a floor pattern that catches "water is coming into the basement" silently takes the basement-flooding steps (shutoff, sump) away. The flood kind now needs creek, river or flood water rising into the house, home or trailer, or water rising into the car. Run tests/test_home_urgent.py with any floor change.
