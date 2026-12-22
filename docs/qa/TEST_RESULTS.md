# Test Results

*Baseline, 2026-12-21. Tested commit `ed0917803296dd04e3f0e298045f0017e7caca8e` (branch `ccr-3cbebc99-nsf0wz`).*

## Existing automated suites

| Suite | Where | Result | Evidence |
|---|---|---|---|
| MIA test suite (pytest, 1,568 test files) | Windows CI, Python 3.12, real libraries | **23,596 passed, 14 skipped, 1 deselected, 0 failed** (27 min) | run 50746984834, commit fe261d1e (one commit before the tested one; the run on ed09178 was still going) |
| Same suite, the run before | Windows CI | 1 failed (D-007, flaky), 23,575 passed | run 50709100257 |
| Web front end in a real browser (tools.web_check, tools.page_check) | Windows CI | passed: browser start 282 ms, page load 250 ms, 52 fps, 286 MB added | run 50746984834 |
| Server routes on the phone's libraries (phone-libraries job) | Windows CI | passed | run 50746984834 |
| Installer, home-PC setup dry run, readiness check | Windows CI | passed | run 50746984834 |
| Linux suite (MIA OS proofs of concept) | Ubuntu CI | **failed to collect 7 files** (D-005) | run 49439962650, master |
| MIA OS in a VM | CI | **failed before testing** (D-004) | run 50639900585, master |
| Homestead scenario suite | This audit, Linux, Python 3.13 | **318 passed, 3 failed** (rsync missing, D-006) | local run 2026-12-21 |

The deselected test is the sun and moon check, which needs network data on CI. The 14 skips are tests marked for
hardware or libraries CI lacks.

## What these suites do and don't show

- They run against fake stores and stand-in models. No test in CI talks to a live language model, a microphone, the
  phone, the glasses or the Pi. So they show Level 1 and, for pure logic and the server's routes, Level 2.
- There is no coverage measurement configured, so which lines run is unknown. Adding `pytest-cov` to CI is a
  roadmap item.
- Counts drifted from the brief's historical figures (3,227 tests, 33 modules, 114 core files): today it is 23,611
  collected tests, 35 module folders and 973 core files.

## Acceptance run against the real server (2026-12-22)

`python -m tools.qa_acceptance` (Zac's yes to installing MIA's packages in the cloud, 2026-12-22). A throwaway MIA
folder, the real core context and `server/app.py` served by uvicorn on 127.0.0.1, two signed-in people, every check a
real HTTP request. Commit c71ee1c (application code as ed09178), Linux, Python 3.13, FastAPI 0.168, PySide6 6.12. Raw
results: `acceptance_results.json`.

| ID | Result | What was seen |
|---|---|---|
| C11-T01 | passed | 357 routes asked with no token. 8 answered, each checked by hand and meant to be open: sign-out, the setup check, unlinking the caller's own key, the push key, a 3DS pairing poll, and three sign-in callbacks guarded by their state value |
| C13-T01 | passed | No route served a made-up or a signed-out token |
| C11-T02 | failed | 130 POST routes x 3 bad bodies: `/api/insurance/read` answered 500 twice (D-011); 3 routes said plainly that a service isn't set up here (OCR, speech, sync), which is right |
| C13-T02 | passed | `../`, `..\`, absolute and doubled-dot names on the music and file uploads all stayed in their upload folders, stripped to a plain name |
| C02-T05 | passed | A memory kept by one person showed on their screens and on none of the other person's 150 screens |
| C13-T06 | passed | Same check |
| C05-T05 | passed | Oversized song 413, wrong type 400, corrupt song accepted without a crash, the music screen still 200 |
| C11-T03 | failed | With the store lock held for 6 s, a lock-free route took 4.7 s during a 40 MB upload, 0.02 s without the upload (D-001, reproduced) |
| C11-T04 | passed | No password, tried or set, reached the logs |
| C14-T02 | passed | 1,000 requests over 4 screens: 0 errors, median 21 ms, 95th percentile 32 ms, no memory growth |
| (extra) | failed | With MIA_HOME set, songs and inbox items were still written into the code's folder (D-010) |

## Benchmark tests run in this baseline

| ID | Status | Evidence |
|---|---|---|
| C12-T01 | passed | Windows CI run 50746984834: web_check and page_check |
| 10 more | 8 passed, 2 failed | The acceptance run above |
| C13-T04 | failed | Security finding S-1, details held privately (D-002) |
| C05-T04 | blocked | Needs Zac's phone; the MP3 freeze isn't recorded in the repo; suspected cause D-001 |
| C07-T01 | blocked | Codex and Copilot wait on Zac's sign-in (work/tasks/T-0006) |
| the other 59 | not run | See TEST_INVENTORY.md for where each runs |

## Routes found doing blocking work on the event loop (D-001)

Found by reading `server/app.py`, corrected 2026-12-22 (the first count of 19 wrongly included 5 routes that already
hand their work to a thread): these 14 routes are `async def` and call `_screen(...)` directly (and a 15th, `/api/insurance/read`, takes
the lock briefly the same way before handing its reading to a thread), so the store lock
and the disk work run on the server's event loop: `/api/assets/{asset_id}/documents`,
`/api/kitchen/recipe/{recipe_id}/photo`, `/api/garage/asset/{asset_id}/photo`,
`/api/real-estate/property/{property_id}/photo`, `/api/maker/content/upload`, `/api/music/upload`,
`/api/workshop/builds/{job_id}/media`, `/api/expeditions/{expedition_id}/media`, `/api/files/upload`,
`/api/wallet/{card_id}/photo/{side}`, `/api/trail-maps/upload`, `/api/sync/blob`,
`/api/closet/piece/{piece_id}/photo` and `/api/talk/projects/{project_id}/files`. `/api/pocket/v1/voice`,
`/api/backups`, `/api/classroom/textbook`, `/api/journal/captures/check`, `/api/missions/idea` and
`/api/insurance/read` show the safe pattern: their work runs in `run_in_threadpool`.
