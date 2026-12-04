---
id: K-0540
kind: security-finding
title: A device chat route reaches every tool and every waiting card
status: confirmed
by: claude
created: 2026-12-04T09:34:49+00:00
concerns: core/actions.py, server/app.py, core/pocket_pairing.py, core/spoken_approval.py
from: commit:b017c64a, dec:DEC-0299
---
MIA Pocket (DEC-0299): its key was scoped to /api/pocket/v1 at the route level, but /messages runs a full turn, and a turn hears "approve it" in code (core/spoken_approval): a paired 3DS approved another device pairing. A route scope is not a capability scope. Fixed with core/actions.waiting_cards_held() (a turn from such a device approves only cards proposed inside it), press-only kinds for letting a device in, no pairing code in the notification (the code must be read off the device, or it proves nothing), and private messages filtered as the phone history does. Any new device or channel that runs run_assistant_turn should wrap it the same way unless the person is present at a trusted screen.
