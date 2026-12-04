# MIA Pocket API (v1)

*Phase 2 routes built and tested on the PC (DEC-0299, 2026-12-04: `server/app.py`, `core/pocket_pairing.py`,
`core/pocket_view.py`, `tests/test_pocket_api.py`). Missions and homestead built too (Phase 3's first cut); actions are still a proposal.*

Served on the PC's home-network address by a second listener (`core/phone_server.start_pocket`, port 8766 by
default, on only when `pocket.enabled` is true), whose port answers nothing but `/api/pocket/v1/` (404 for
anything else: `pocket_listener_gate`). Every route but `/pair` takes `Authorization: Bearer <device key>`, a
linked device of kind "pocket" whose scope reaches only these routes (`core/linked_devices.allows`). Bodies are
JSON, UTF-8. Every answer carries `"v": 1`; a 3DS app that sees a higher major version says "update MIA Pocket".

## POST /api/pocket/v1/pair

Asks to pair. No key needed. Body: `{"device_id": "mia-pocket-01", "name": "MIA Pocket"}`.
Answer: `{"v": 1, "request": "<id>", "code": "482915", "expires_in": 300}`. MIA raises a notification that a
device asks, never with the code: Zac reads the code off the 3DS's own screen and tells MIA "pair the device
482915" on the PC or the phone, which proposes the action `device.pair` (act_with_approval, and press-only: a card
pressed on a screen, never a spoken "approve it", never the model). One waiting request an address (asking again
replaces it), at most 3 in all (then 429). Codes live in memory only and run out after 5 minutes.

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
`{"v": 1, "reply": {"role": "mia", "text": "..."}}`. A turn from the 3DS never approves a card that was already
waiting ("approve it" there answers "approve that on your phone or the PC"); her own changes inside the turn run as
on the phone. Private and personal messages are never in `GET /messages`.

## GET /api/pocket/v1/missions

The quest journal, cut from the Missions screen's own cards (`core/web_progress.missions_page`):
`{"v": 1, "available": true, "active": [{"id", "name", "done", "total", "percent", "ready", "daily", "from_mia",
"objectives": [{"text", "progress", "target", "done"}]}], "completed": ["name"], "counts": {...}}`, at most 8
active missions and 4 objectives each.

## GET /api/pocket/v1/homestead

The greenhouse node, read only, as MIA last fetched it (`core/greenhouse_link`): `{"v": 1, "available": bool,
"as_of": "...", "line": "Greenhouse: ...", "readings": [{"cell", "type", "unit", "value", "stale"}], "alerts":
[{"severity", "message"}]}`. Not available: "I haven't heard from the greenhouse yet." The node's export doesn't
say whether a reading is real or simulated, so neither does this.

## Proposed

- `POST /api/pocket/v1/actions`: `{"proposal": "<id>", "decision": "approve"|"decline"}`, only for kinds whose
  grant tier lets a device approve; anything `never` or outward (email, money moved, the browser's commit)
  answers 403 "approve that on your phone or the PC".

## Errors

FastAPI's `{"detail": "plain words"}` with 400, 401 (key unknown: re-pair), 404 (not a Pocket route on the
Pocket port), 410 (device reported lost: the 3DS erases its key, as the phone does), 429.
