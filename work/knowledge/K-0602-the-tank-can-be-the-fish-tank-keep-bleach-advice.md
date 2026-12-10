---
id: K-0602
kind: lesson
title: "The tank" can be the fish tank: keep bleach advice to water-storage words
status: confirmed
by: claude
created: 2026-12-10T13:45:15+00:00
concerns: core/offgrid_rules.py, core/assistant_turn.py
from: commit:c885fac4
---
In the water sweep, a route for cleaning or green water in "the tank" would have given bleach steps for what, on this homestead, can be the aquaponics fish tank (the everyday corpus already kept "how do I clean the water tank" out). The tank rules in core/offgrid_rules.py now need rain barrel, rain tank, storage tank, cistern or tote, and skip fish, aquaponics, aquarium, grow bed and sump. Also: broad noun keywords added to the gated offgrid_rule route broke regex-level sweep tests ("how much water do we keep in the rain barrels"); a second offgrid_rule route with each question's own shape fixed it.
