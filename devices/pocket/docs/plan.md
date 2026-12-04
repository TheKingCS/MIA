# MIA Pocket: plan

Each step says what "done" means, in the five words of docs/architecture.md (implemented, compiled, simulated,
tested on hardware, fully integrated).

## Phase 0: discovery (done 2026-12-03)

- [x] The repo read: linked devices, the phone server, the turn, the state, actions and grants (docs/architecture.md).
- [x] Where the brief differs from the repo: the PC is the engine (not the Pi), the server is loopback only, the
  homestead repo is merged, linking takes a password.
- [x] The proposal: a narrow LAN bridge, pairing by a code, plain HTTP at home first (docs/api-contract.md).
- [x] The toolchain installed and building (docs/development.md).

## Phase 1: the app's foundation

- [x] Implemented and compiled (2026-12-03): two screens, the five modules, the tab bar and L/R, MIA's companion
  (the robot cat from Zac's concept, DEC-0303, 2026-12-04), the clock, battery and Wi-Fi status, the Aquatic look. `mia-pocket.3dsx`, no compiler warnings.
- [ ] Simulated: run in Azahar (Zac installs it: it asks Windows for permission).
- [ ] Tested on hardware: Zac installs Luma3DS by the guide and copies the `.3dsx` to `/3ds/`.

## Phase 2: connectivity (approved: DEC-0299, 2026-12-04)

- [ ] On the PC: `core/pocket_bridge.py` (the LAN listener, Pocket routes only), the `pocket` scope in
  `core/linked_devices.py`, the `device.pair` action and the Sign-ins page's approve card; tests for each route,
  the scope's refusals and pairing's expiry.
- [ ] On the 3DS: `net.c`, `json.c`, `store.c`; pairing (show the code, poll), status, chat send and receive,
  offline and reconnect states.
- [ ] Fully integrated: a message typed on the 3DS answered by MIA on the PC and shown.

## Phase 3: the modules

Zac's concept (docs/design/concept.png, 2026-12-04) sets the shape: a home dashboard with MIA's avatar, the
time, the weather and today's overview above, and an icon grid below (Calendar, Planner, Bills & Finances,
Notepad, Camera, Missions, MIA Assistant, Homestead, Settings); each module a top view and a bottom control
panel with tabs (Month/Week/Day, Tasks/Goals/Projects, Summary/History/Budgets, Active/Completed/Rewards,
Sensors/Projects/Inventory); Chat with MIA's avatar beside her messages and "tap to speak".

Home, Chat (history, scrolling, the keyboard, quick replies), Missions (a quest journal), Homestead (read only,
simulated readings marked), Tools (only approved devices, each change a card for his yes).

## Phase 4: personality and the device's own features

The companion's moods from `/status`'s `orb`, the microphone to `/api/voice/turn`, sounds, the camera, motion, 3D.

## Phase 5: polish and reliability

Startup, the icon, offline cache, settings on the SD card, TLS with a pinned certificate (mbedTLS), diagnostics,
install and update notes.
