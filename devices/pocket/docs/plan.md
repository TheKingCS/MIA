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

- [x] On the PC (2026-12-04): the Pocket routes in `server/app.py` on a second listener whose port serves
  nothing else (`core/phone_server.start_pocket`, `pocket.enabled`), the `pocket` scope in
  `core/linked_devices.py`, pairing (`core/pocket_pairing.py`: the `device.pair` action, approved by a person
  from "pair the device <code>"), the status and messages (`core/pocket_view.py`); `tests/test_pocket_api.py`
  covers pairing, the scope's refusals, the listener's gate and a message answered. Tested with the test
  client only, not over the network.
- [x] On the 3DS (2026-12-04, compiled, not yet run): `net.c`, `json.c`, `store.c`, `link.c`; the address by
  the number pad, pairing (show the code, poll), status on Home, Chat by the keyboard, unpair on Tools, offline
  and reconnect (a minute between tries), 401 (pair again) and 410 (key erased).
  The link's C files are also built for the PC (`firmware/host`) and run against MIA's real server in
  `tests/test_pocket_client_sim.py`: the whole flow passes over a real socket; the screens wait on the emulator.
- [ ] Fully integrated: a message typed on the 3DS answered by MIA on the PC and shown.

## Phase 3: the modules

Zac's concept (docs/design/concept.png, 2026-12-04) sets the shape: a home dashboard with MIA's avatar, the
time, the weather and today's overview above, and an icon grid below (Calendar, Planner, Bills & Finances,
Notepad, Camera, Missions, MIA Assistant, Homestead, Settings); each module a top view and a bottom control
panel with tabs (Month/Week/Day, Tasks/Goals/Projects, Summary/History/Budgets, Active/Completed/Rewards,
Sensors/Projects/Inventory); Chat with MIA's avatar beside her messages and "tap to speak".

Home, Chat (history, scrolling, the keyboard, quick replies), Missions (a quest journal), Homestead (read only,
simulated readings marked), Tools (only approved devices, each change a card for his yes).

- [x] Missions and Homestead, first cut (2026-12-04, compiled, the reading code simulated against the real
  server): `GET /missions` (the Missions screen's own cards, cut), `GET /homestead` (the greenhouse node's latest
  readings and open alerts, read only); on the 3DS the journal's list (D-pad or touch to pick) with the picked
  mission's progress and objectives, and the greenhouse's line, readings and alerts; each read once a visit and
  again with A. The node's export doesn't say whether a reading is real or simulated, so nothing is marked yet:
  that needs the node to say it (homestead/).
- [ ] The concept's icon grid on Home, Chat history scrolling, Tools, `POST /actions`.

## Phase 4: personality and the device's own features

The companion's moods from `/status`'s `orb`, the microphone to `/api/voice/turn`, sounds, the camera, motion, 3D.

## Phase 5: polish and reliability

Startup, the icon, offline cache, settings on the SD card, TLS with a pinned certificate (mbedTLS), diagnostics,
install and update notes.
