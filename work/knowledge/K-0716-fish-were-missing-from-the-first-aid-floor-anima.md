---
id: K-0716
kind: lesson
title: Fish were missing from the first-aid floor animal list
status: confirmed
by: claude
created: 2026-12-12T11:30:10+00:00
concerns: core/first_aid_floor.py, core/outage_plan.py, core/land_rules.py, tests/test_aquaponics_sweep.py
from: commit:1daae5f2
---
In the aquaponics sweep, "why are my fish gasping at the surface?" got the person emergency floor, because first_aid_floor._ANIMAL (an animal and no person is the vet) had no fish. Adding fish keeps the floor whole for people: anything naming a person (my son fell in the fish pond and is gasping; I am gasping) still trips it, and the test pins those. Also outage_plan._NOT now leaves aquaponics and fish tanks to the fish oxygen answer, and pond questions keep the pond sweep rows.
