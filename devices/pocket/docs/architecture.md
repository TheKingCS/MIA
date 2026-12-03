# MIA Pocket: architecture and feasibility (Phase 0)

*2026-12-03, Claude (engine). A proposal: nothing here is decided until Zac approves it (docs/DECISIONS.md).*

## What MIA already has that Pocket reuses

| Need | Already in MIA | Where |
|---|---|---|
| A device that isn't the PC talking to MIA | The phone server: FastAPI on port 8765, every `/api/*` route run as the signed-in person (`view_for`) | `server/app.py`, `core/phone_server.py` |
| A device's identity and revocation | **Linked devices**: a device key handed out once, only its SHA-256 kept (`home_link.devices` in config), a `kind`, a `scope` that limits the routes it may reach (`allows`), unlink, "report lost" with a proved erase | `core/linked_devices.py`, `core/home_link.py` |
| Sending MIA a message and getting her answer | `POST /api/voice/text` (`respond`): the same whole turn the phone and the desktop use, facts in code, the model only phrases | `server/app.py`, `core/assistant_turn.py` |
| Knowing when to re-read | `GET /api/live` (a change counter, and the orb's state) | `core/live.py` |
| Today, missions, the homestead, money | `GET /api/state` (life_state v2, with a REAL/DERIVED/SIMULATED status per section), `/api/today` | `core/context_assembler.py` |
| Changing anything | `POST /api/actions`: Propose, then Approve, then Execute, then Record, then Undo; grant tiers per tool (DEC-0156) | `core/actions.py`, `core/grants.py` |
| Voice | Vosk speech-to-text and Piper speech on the PC: `POST /api/voice/turn` | `core/web_voice.py` |

Pocket is one more linked device. **No second assistant, no second store, no second pairing system.**

## Where the brief's assumptions differ from the repo

1. **The engine runs on the PC now, not the Pi.** DEC-0015 (2026-10-05) orders the devices: the new computer, the
   phone, the glasses, and the Pi later. The backend Pocket talks to is MIA on the PC. When the Pi becomes the
   engine, nothing in Pocket changes but the address.
2. **The server listens on loopback only** (`server.host` = 127.0.0.1). The phone reaches it through `tailscale
   serve`, which adds HTTPS with a Let's Encrypt certificate. The 3DS can't run Tailscale, and its own SSL service
   (`httpc`) has an old root store and old ciphers: it can't verify that certificate. **So the 3DS can't reach MIA
   today**, and pointing `server.host` at the LAN would open the whole API, unencrypted, to the network: no.
3. **`mia-homestead` is no longer separate.** It was merged into this repo as `homestead/` (DEC-0145). Pocket reads
   it through MIA's own state, never directly.
4. **Linking a device today takes the person's password** (`/api/model/link`). Typing a password on the 3DS's
   keyboard is slow, and sending it over plain HTTP would be worse. Pocket should pair with a code instead.

## The proposal

### A narrow LAN bridge, not an open server

`core/pocket_bridge.py` (new, small): a second listener the phone server starts only when Pocket is switched on,
bound to the PC's LAN address on its own port (proposed **8766**). It serves **only** `/api/pocket/v1/*`, and each
of those routes calls the same functions the main server's routes do (the turn, the state, the actions); the full
API stays on loopback. Its key is a linked device of `kind` "pocket" with a new `scope` "pocket" that `allows()`
only the Pocket routes, so a stolen Pocket key can read his day and talk to MIA, and nothing more: no settings, no
email, no wallet, no browser, no money moved.

### Pairing with a code shown on the 3DS (no password on the device)

1. The 3DS asks `POST /api/pocket/v1/pair` with its device id (`mia-pocket-01`). The bridge answers a pairing
   request id and a 6-digit code, good for 5 minutes, and the 3DS shows the code.
2. Zac approves it on the PC or the phone (the Sign-ins page): he sees the device's name and the same code, and
   presses Approve. That's an action (`device.pair`, act_with_approval: only a person, never MIA).
3. The 3DS polls `GET /api/pocket/v1/pair/{id}` and, once approved, receives its device key **once**. The PC keeps
   only the hash, as for a phone. Unlink and "report lost" work unchanged.

### Transport

- Phase 2: **plain HTTP on the home Wi-Fi only.** The key travels in the clear on his own network, limited by the
  scope above, revocable from the Sign-ins page. Acceptable for a first build on a trusted LAN; **Zac's call**.
- Phase 5: TLS with the PC's own self-signed certificate, **pinned at pairing** (the 3DS stores its fingerprint),
  using mbedTLS built into the app (devkitPro ships it as a portlib) rather than the 3DS's own SSL service.
- Away from home: not in scope. The 3DS can't join the tailnet; a later option is the phone as the relay.

### Polling, not a socket

The 3DS polls `GET /status` every 15 s while awake (cheap: one small JSON), and re-reads a screen only when the
status's change counter (from `core/live.py`) moves. A chat message is a plain POST that waits for the answer,
with a 60 s timeout and a spinner.

## Feasibility on the original 3DS

| Concern | Finding | Risk |
|---|---|---|
| CPU and RAM | ARM11 at 268 MHz, 64 MB for the app on an old 3DS. A citro2d UI and small JSON fit easily. All AI stays on the PC. | Low |
| Graphics | citro2d draws rounded panels, text and sprites with alpha, so the "glass" look works as flat translucent panels; no blur. | Low |
| Text | The system font (`C2D_FontLoadSystem`) covers Latin; a custom font is a later polish. | Low |
| Typing | `swkbd` (the system keyboard) for chat; quick replies as buttons. | Low |
| Networking | `soc:U` sockets with plain HTTP, or libctru's `httpc`. Hand-rolled HTTP/1.1 over sockets is small and avoids httpc's TLS limits. | Low |
| TLS | httpc can't verify modern certificates; mbedTLS in the app can, at roughly 200 KB of code and a slow handshake. Phase 5. | Medium |
| JSON | A small parser in C (jsmn, MIT, one header) rather than a full library. | Low |
| Microphone | `MICU` records 16-bit PCM at up to 32 kHz. Sending a few seconds to `/api/voice/turn` is feasible. Phase 4. | Medium |
| Wi-Fi | 802.11b/g, WEP/WPA2 only: a WPA3-only network won't work. Check his router's mode. | Medium |
| Custom firmware | Luma3DS via the 3ds.hacks.guide method for his firmware version. Zac does this himself: Claude doesn't touch the console. | Process |

## Status vocabulary (used in every report)

- **Implemented**: the code is written.
- **Compiled**: it built with devkitARM into a `.3dsx`.
- **Simulated**: it ran in an emulator (Azahar, the Citra successor) on the PC.
- **Tested on hardware**: it ran on Zac's 3DS.
- **Fully integrated**: it talked to MIA on the PC and the answer was right.

## Decisions to ask Zac for

1. The LAN bridge on port 8766, Pocket routes only (point 2 above).
2. Pairing by a code approved on the PC or phone.
3. Plain HTTP on the home Wi-Fi for Phase 2; TLS with a pinned certificate in Phase 5.
4. `devices/pocket/` as the home of the 3DS app and its docs (beside `android-phone/`).
