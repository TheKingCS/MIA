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

## Benchmark tests run in this baseline

| ID | Status | Evidence |
|---|---|---|
| C12-T01 | passed | Windows CI run 50746984834: web_check and page_check |
| C13-T04 | failed | Security finding S-1, details held privately (D-002) |
| C05-T04 | blocked | Needs Zac's phone; the MP3 freeze isn't recorded in the repo; suspected cause D-001 |
| C07-T01 | blocked | Codex and Copilot wait on Zac's sign-in (work/tasks/T-0006) |
| all others | not run | See TEST_INVENTORY.md for where each runs |

## Routes found doing blocking work on the event loop (D-001)

Found by reading `server/app.py`: these 19 routes are `async def` and call `_screen(...)` directly, so their store
lock and disk work run on the server's event loop: `/api/backups`, `/api/classroom/textbook`,
`/api/assets/{asset_id}/documents`, `/api/kitchen/recipe/{recipe_id}/photo`, `/api/garage/asset/{asset_id}/photo`,
`/api/real-estate/property/{property_id}/photo`, `/api/journal/captures/check`, `/api/maker/content/upload`,
`/api/music/upload`, `/api/workshop/builds/{job_id}/media`, `/api/expeditions/{expedition_id}/media`,
`/api/files/upload`, `/api/wallet/{card_id}/photo/{side}`, `/api/trail-maps/upload`, `/api/missions/idea`,
`/api/sync/blob`, `/api/closet/piece/{piece_id}/photo`, `/api/insurance/read` and
`/api/talk/projects/{project_id}/files`. `/api/pocket/v1/voice` shows the safe pattern: its turn runs in
`run_in_threadpool`.
