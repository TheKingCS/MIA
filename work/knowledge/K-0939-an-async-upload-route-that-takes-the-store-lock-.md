---
id: K-0939
kind: debugging
title: An async upload route that takes the store lock freezes the whole server
status: confirmed
by: claude
created: 2026-12-22T12:27:51+00:00
concerns: server/app.py
from: commit:bd3b405
---
The phone's screens stopped loading during an MP3 upload (Zac, QA brief 2026-12-21). Cause: 15 routes in server/app.py were async def and called _screen(...) or `with app.state.turn_lock:` directly. An async route runs on uvicorn's single event loop, so while it waited for the store lock (a turn can hold it for seconds) or did a store's disk work (the music upload re-scans the whole library), no other request was served. Reproduced with tools/qa_acceptance.py's stall check: with the lock held 6 s and a 40 MB upload waiting, a request that needs no lock took 4.7 s instead of 0.02 s. Fix: read the body on the loop, then `await run_in_threadpool(_screen, ...)` or `await run_in_threadpool(_locked, work)` (a helper in create_app), the pattern /api/pocket/v1/voice and /api/backups already used. After: 0.01 to 0.02 s. tests/test_server_event_loop.py reads the syntax tree and fails on any async route that takes the lock on the loop.
