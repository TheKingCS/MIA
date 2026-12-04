# MIA Pocket

An original Nintendo 3DS as a handheld for MIA: a lightweight client, never a second assistant. MIA on the PC
does the thinking, the memory and the tools; the 3DS shows her and takes his input on two screens.

*Old hardware. New purpose. One connected intelligence ecosystem.*

- `docs/architecture.md`: what MIA already has that Pocket reuses, where the brief's assumptions differ from the
  repo, the integration proposal (a narrow LAN bridge, pairing by a code), the feasibility table, and the
  decisions waiting on Zac.
- `docs/api-contract.md`: the `/api/pocket/v1/` routes (pairing, status, chat, missions and homestead built; actions proposed).
- `docs/development.md`: the toolchain on Windows, building, running in an emulator and on the console.
- `docs/plan.md`: the phases, each with what "done" means.
- `docs/design/concept.png`: Zac's concept for the screens and MIA's avatar (2026-12-04).
- `firmware/`: the 3DS app (C, libctru, citro2d), built to `mia-pocket.3dsx`.

## Status

| Piece | Implemented | Compiled | Simulated | Tested on hardware | Integrated |
|---|---|---|---|---|---|
| Phase 1 app: two screens, five modules, tab bar and L/R, MIA's robot-cat companion (DEC-0303), clock, battery and Wi-Fi status | yes | yes (2026-12-03) | no | no | no |
| Pocket API on the PC (`/api/pocket/v1/`: pairing by a code, status, messages; the pocket scope; its own listener) | yes (2026-12-04) | - | tested with FastAPI's test client (`tests/test_pocket_api.py`) | - | no |
| Phase 2 on the 3DS: the link (`net.c`, `json.c`, `store.c`, `link.c`): address entry, pairing, status on Home, Chat by the keyboard, unpair, 401/410 handling, offline backoff, all on the link's own thread (`worker.c`) | yes (2026-12-04) | yes (2026-12-04) | the link's C code built for the PC and run against MIA's real server over a socket: pair, status, chat, restart, erase when lost (`tests/test_pocket_client_sim.py`); the screens not yet (needs the emulator) | no | no |
| Phase 3, first cut: Missions (the quest journal) and Homestead (the greenhouse node, read only) on the PC and the 3DS | yes (2026-12-04) | yes (2026-12-04) | the 3DS's reading code against the real server (`tests/test_pocket_client_sim.py`); the screens not yet | no | no |
