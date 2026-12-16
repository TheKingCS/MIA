---
id: K-0936
kind: decision
title: The Echo speaks through MIA Pocket routes, not a new device kind
status: confirmed
by: claude
created: 2026-12-16T13:57:04+00:00
concerns: server/app.py, devices/speaker/mia_speaker.py, core/pocket_pairing.py
from: commit:9af3401f, dec:DEC-0316
---
Instead of a new key scope and pairing flow, the Echo pairs exactly like the 3DS (core/pocket_pairing.py) and gets a POCKET-scoped key, so it reaches only /api/pocket/v1, sits behind the Pocket listener gate and access switch, and its turns run under waiting_cards_held (a shared device in the house never approves his waiting cards). The one new route is /api/pocket/v1/voice: WAV in, the 3DS-style turn, reply words plus her voice out. The program (devices/speaker/mia_speaker.py) uses only the standard library plus arecord/aplay because which Linux the Echo ends up on depends on its model.
