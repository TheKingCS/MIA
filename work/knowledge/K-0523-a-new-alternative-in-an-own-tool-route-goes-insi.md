---
id: K-0523
kind: lesson
title: A new alternative in an own-tool route goes inside the route's group, never after it
status: confirmed
by: claude
created: 2026-12-02T02:38:02+00:00
concerns: core/assistant_turn.py
from: commit:3219d172, file:core/assistant_turn.py, file:tests/test_more_sums.py
---
Three times in the sweeps of 2026-12-01 a route in core/assistant_turn._OWN_TOOLS was widened by appending '|new words' where it broke the pattern. Appended after the route's last group, the old alternative lost its '\s*[?.!]*\s*$' end anchor and matched any sentence that merely started with its words ('how much compost should I add to my pile' reached compost_needed; caught by tests/test_more_sums.py), or the closing parenthesis no longer balanced and the module failed to import (hives_for_honey, planting_depth). How to add one: find the group that holds the alternatives, '(?:hey mia,? )?(?:A|B)', put '|new' inside it before its ')', and keep the end anchor outside; or, when the route has no such group, wrap the old pattern in one first. Then compile and check a sentence the old alternative must refuse, not only the new one it must take. tests/test_route_anchors.py now fails on any route an alternative of which stops short of the end (it found homestead_paying's first two, loose since 8c63471c); the four routes that match a sentence's start by design are named there, each with why.
