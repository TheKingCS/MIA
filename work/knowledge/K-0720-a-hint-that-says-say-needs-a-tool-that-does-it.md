---
id: K-0720
kind: lesson
title: A hint that says "say ..." needs a tool that does it
status: confirmed
by: claude
created: 2026-12-12T13:04:20+00:00
concerns: core/maker_spoken.py, core/maker_said.py, core/assistant_maker_extras.py, core/assistant_turn.py
from: commit:c20d93b0
---
The maker answers told him to say sentences ("the walnut bowl cures for 30 days") that only the screen could do; the parity measure did not see it because those action kinds had no tool at all. core/maker_spoken reads each suggested sentence in code and a tool runs the screen action kind. When writing a "Say ..." hint, add the tool and a reader in the same change, and test the hint sentence itself through route_for. Also: _COMMAND_FIRST sends any sentence opening with log/add/put/note to the model, so a command-shaped maker route has to be answered before that early return.
