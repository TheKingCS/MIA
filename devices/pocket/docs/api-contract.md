# MIA Pocket API: proposed contract (v1)

*A proposal for Zac's approval (docs/architecture.md, "Decisions to ask Zac for"). None of these routes exist yet.*

Served by the Pocket bridge (`core/pocket_bridge.py`, to be built) on the PC's LAN address, port 8766, and nothing
else is served there. Every route but `/pair` takes `Authorization: Bearer <device key>`, a linked device of kind
"pocket" whose scope reaches only these routes (`core/linked_devices.allows`). Bodies are JSON, UTF-8, under 8 KB.
Every answer carries `"v": 1`; a 3DS app that sees a higher major version says "update MIA Pocket".

## POST /api/pocket/v1/pair

Asks to pair. No key needed. Body: `{"device_id": "mia-pocket-01", "name": "Zac's 3DS"}`.
Answer: `{"v": 1, "request": "<id>", "code": "482915", "expires_in": 300}`. The 3DS shows the code; Zac approves
it on the PC or the phone (Sign-ins page: an action, `device.pair`, approved only by a person). At most 3 open
requests at once; 5 a minute from one address, then 429.

## GET /api/pocket/v1/pair/{request}

Polled every 3 s by the 3DS while it shows the code. Answers `{"v": 1, "state": "waiting"}`, then once only
`{"v": 1, "state": "approved", "key": "<device key>", "profile": "Zac"}`; or `"declined"` / `"expired"`. The PC
keeps only the key's hash.

## GET /api/pocket/v1/status

The home screen in one small answer (under 2 KB), polled every 15 s:

```json
{"v": 1, "live": 18234, "now": "2026-12-03T14:05:00", "name": "Zac",
 "briefing": "One thing due: pay the electric bill.",
 "notifications": [{"id": "n1", "title": "Frost tonight", "body": "Cover the tomatoes."}],
 "weather": "38 F, clear; low 24 tonight", "orb": "idle"}
```

`live` is core/live.py's change counter: when it moves, the 3DS re-reads the screen it's on. Every line is MIA's
own words from code (the today plan, the weather, the notifications), never the model's.

## GET /api/pocket/v1/messages?after={id}

His Pocket conversation's messages after `id` (the newest 20 when none): `{"v": 1, "messages": [{"id": "m7",
"role": "user"|"mia", "text": "...", "at": "..."}]}`. Text is plain, under 600 characters a message; a longer
reply is cut at a sentence with "(more on your phone)".

## POST /api/pocket/v1/messages

Body: `{"text": "how many eggs this week?"}`. Runs the same turn as the phone (`server/app.py` `respond`, on his
own view), waits for it (the 3DS times out at 60 s and says so), and answers `{"v": 1, "reply": {"id": "m8",
"role": "mia", "text": "..."}, "actions": [...]}`. An action MIA proposes comes back as a card the 3DS can show;
approving it is `/actions`.

## GET /api/pocket/v1/missions, GET /api/pocket/v1/homestead

Compact read-only projections of `/api/state` (life_state v2): missions with progress, the homestead's sensors
and projects, each section with its REAL/DERIVED/SIMULATED status so the 3DS can mark simulated readings.

## POST /api/pocket/v1/actions

Body: `{"proposal": "<id>", "decision": "approve"|"decline"}`. Only proposals MIA made for this person, and only
kinds whose grant tier allows a device to approve (`core/grants.py`); anything `never` or outward (email, money
moved, the browser's commit) answers 403 "approve that on your phone or the PC".

## Errors

`{"v": 1, "error": "plain words", "retry": true|false}` with 400, 401 (key unknown: re-pair), 403, 410 (device
reported lost: the 3DS erases its key and settings, as the phone does), 429, 503 (MIA busy or starting).
