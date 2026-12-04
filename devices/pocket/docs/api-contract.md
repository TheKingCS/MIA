# MIA Pocket API (v1)

*Phase 2 routes built and tested on the PC (DEC-0299, 2026-12-04: `server/app.py`, `core/pocket_pairing.py`,
`core/pocket_view.py`, `tests/test_pocket_api.py`). Missions, homestead and actions are still proposals (Phase 3).*

Served on the PC's home-network address by a second listener (`core/phone_server.start_pocket`, port 8766 by
default, on only when `pocket.enabled` is true), whose port answers nothing but `/api/pocket/v1/` (404 for
anything else: `pocket_listener_gate`). Every route but `/pair` takes `Authorization: Bearer <device key>`, a
linked device of kind "pocket" whose scope reaches only these routes (`core/linked_devices.allows`). Bodies are
JSON, UTF-8. Every answer carries `"v": 1`; a 3DS app that sees a higher major version says "update MIA Pocket".

## POST /api/pocket/v1/pair

Asks to pair. No key needed. Body: `{"device_id": "mia-pocket-01", "name": "MIA Pocket"}`.
Answer: `{"v": 1, "request": "<id>", "code": "482915", "expires_in": 300}`. MIA raises a notification with the
code; Zac approves it by telling MIA "pair the device 482915" on the PC or the phone, which proposes the action
`device.pair` (tier act_with_approval: a card only a person approves; the model can't). At most 3 requests wait
at once (then 429). Codes live in memory only and run out after 5 minutes.

## GET /api/pocket/v1/pair/{request}

Polled every 3 s by the 3DS while it shows the code. Answers `{"v": 1, "state": "waiting"}`, then once only
`{"v": 1, "state": "approved", "key": "<device key>", "profile": "<profile id>"}`; or `"declined"` / `"expired"`.
The PC keeps only the key's hash.

## GET /api/pocket/v1/status

The home screen in one small answer, polled every 15 s (every minute while MIA can't be reached):

```json
{"v": 1, "live": 18234, "name": "...", "today": "One thing due: pay the electric bill.",
 "notifications": [{"id": "n1", "title": "Frost tonight", "body": "Cover the tomatoes."}], "orb": "idle"}
```

`today` is the `get_today` tool's answer (facts from code), cut to 300 characters; `notifications` the newest 3
unread; `orb` "thinking" while MIA is busy, else "idle"; `live` is core/live.py's change counter.

## GET /api/pocket/v1/messages?after={id}

His conversation with MIA (the same one as the phone's), the newest 20 or those after `id`:
`{"v": 1, "messages": [{"id": "m7", "role": "user"|"mia", "text": "...", "at": "..."}]}`. Text is plain, under
600 characters a message; a longer one is cut at a sentence with "(more on your phone)".

## POST /api/pocket/v1/messages

Body: `{"text": "how many eggs this week?"}` (500 characters at most). Runs the same turn as the phone, on his
own view, waits for it (the 3DS gives up at 60 s and says so), and answers
`{"v": 1, "reply": {"role": "mia", "text": "..."}}`.

## Proposed for Phase 3

- `GET /api/pocket/v1/missions`, `GET /api/pocket/v1/homestead`: compact read-only projections of `/api/state`,
  each section with its REAL/DERIVED/SIMULATED status so the 3DS can mark simulated readings.
- `POST /api/pocket/v1/actions`: `{"proposal": "<id>", "decision": "approve"|"decline"}`, only for kinds whose
  grant tier lets a device approve; anything `never` or outward (email, money moved, the browser's commit)
  answers 403 "approve that on your phone or the PC".

## Errors

FastAPI's `{"detail": "plain words"}` with 400, 401 (key unknown: re-pair), 404 (not a Pocket route on the
Pocket port), 410 (device reported lost: the 3DS erases its key, as the phone does), 429.
