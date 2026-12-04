# MIA Pocket

An original Nintendo 3DS as a handheld for MIA: a lightweight client, never a second assistant. MIA on the PC
does the thinking, the memory and the tools; the 3DS shows her and takes his input on two screens.

*Old hardware. New purpose. One connected intelligence ecosystem.*

- `docs/architecture.md`: what MIA already has that Pocket reuses, where the brief's assumptions differ from the
  repo, the integration proposal (a narrow LAN bridge, pairing by a code), the feasibility table, and the
  decisions waiting on Zac.
- `docs/api-contract.md`: the proposed `/api/pocket/v1/` routes (a proposal: nothing on the PC is built yet).
- `docs/development.md`: the toolchain on Windows, building, running in an emulator and on the console.
- `docs/plan.md`: the phases, each with what "done" means.
- `docs/design/concept.png`: Zac's concept for the screens and MIA's avatar (2026-12-04).
- `firmware/`: the 3DS app (C, libctru, citro2d), built to `mia-pocket.3dsx`.

## Status

| Piece | Implemented | Compiled | Simulated | Tested on hardware | Integrated |
|---|---|---|---|---|---|
| Phase 1 app: two screens, five modules, tab bar and L/R, MIA's robot-cat companion (DEC-0303), clock, battery and Wi-Fi status | yes | yes (2026-12-03) | no | no | no |
| Pocket API on the PC (`/api/pocket/v1/`) | no (proposed) | - | - | - | - |
