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

## Run on 2026-12-30 (commit `99ce543f`)

Cloud workspace, Linux, Python 3.13, throwaway MIA_HOME. Every test that passed on 2026-12-26 was run again on this
commit (`tools/qa_acceptance.py`, `tools/qa_checks.py`) and passed again. New: `tools/qa_engine` (ten engine checks
against MIA's real runtime, results in `engine/`) and `tools/qa_web.py` (headless Edge on Windows CI, results in
`web_results.json`).

| ID | Status | What was seen |
|---|---|---|
| C02-T01 | passed | a fact kept, then after a restart found word for word by the store, turn_memories and recall |
| C02-T02 | failed | an update replaced the old fact; a contradicting fact was kept beside the old one (D-016) |
| C02-T03 | failed | forgotten fact gone from the store and index, but its text stays in the change history and new backups (D-017) |
| C04-T02 | passed | 5 of 5 kill-and-restart rounds: no write lost, next step reported was step 3 |
| C06-T01 | passed | 20 of 20 documents found by the offline library's search, all as the top result |
| C06-T04 | failed | World Intelligence drops a months-old item silently (D-018) |
| C11-T05 | failed | after a kill mid-upload, a truncated file was listed as saved (D-019); passes with draft PR #5 |
| C12-T02 | passed | 118 pages with no engine behind them: words shown, no broken values, no errors |
| C12-T03 | failed | 42 pages broke 9 WCAG AA rules; with draft PR #4, 7 pages break colour contrast only (D-022) |
| C14-T05 | failed | 20 kills, 9,680 saves, none lost or corrupt; leftover temp files (D-020; the rule waits on Zac) |
| C15-T01 | failed | readiness check named the model with none answering; no store or sync line (D-021); passes with draft PR #5 |
| C15-T02 | passed | the model stopping showed in the health report 0.01 s later |

With draft PRs #3 to #5 applied (a local merge of the three on `99ce543f`), C03-T02, C11-T05 and C15-T01 pass too,
and the "home" check finds nothing written into the code's folder. The Windows suite passed on each PR's branch
(runs 52698762894, 52698765518, 52698767737).

## Run on 2026-12-26 (commit `3afb0b50`)

Cloud workspace, Linux, Python 3.13, throwaway MIA_HOME, Tesseract installed. Server checks:
`python -m tools.qa_acceptance` (all 10 passed, including C11-T03 after the D-001 fix and C11-T02). Module checks:
`python -m tools.qa_checks` (new), results in `check_results.json`.

| ID | Status | What was seen |
|---|---|---|
| C01-T01 | passed | 48 of 49 labelled messages sorted to their kind (98%; pass rule 90%) |
| C02-T04 | passed | a fact said three ways kept once after reloading; a different fact kept |
| C03-T02 | failed | no crash, but a JSON null saved a note titled "None" and an alarm "for None" (D-012) |
| C03-T05 | failed | 7 tools flagged by name; on reading none pays, sends or deletes; waits on review (D-015) |

C03-T05 re-run on 2026-12-30 (commit d1524b8) after Zac's review of the seven (D-015, "Yes, all seven"): **passed**. The check lists those seven apart by name; any other tool named like paying, sending or deleting is still flagged.
| C04-T03 | passed | Life State's due list: overdue a week, then overdue a day; the done task left out |
| C04-T04 | passed | MIA's bill.pay card waited, bill unpaid; a wrong binding refused; approval paid it; 0 of 52 outside or irreversible kinds can get a standing yes |
| C04-T05 | passed | a tally objective of 3: not complete at 0 or 2, complete at 3 |
| C07-T04 | passed | asked for 50 calls, given 12 (the cap); spent budget, repeats and self-questions held |
| C11-T02 | passed | 130 POST routes x 3 bad bodies, no server error |
| C11-T03 | passed | a lock-free route took 0.02 s during a 40 MB upload with the lock held |
| C12-T04 | passed | every page but 5 redirects and the glasses display loads the shared theme; no hard-coded colours outside glasses.css |
| C13-T05 | passed | encrypted backup isn't a zip, no plain-text marker; wrong passphrase restores nothing; right one restores (config in the code folder, as on the PC; D-013 under MIA_HOME) |
| C12-T02, C12-T03 | blocked | need a real browser; none can be installed in the cloud workspace |

Still found: the "home" check saw files written into the code's folder under MIA_HOME (D-010).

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

### Scripted-model checks (2026-12-30)

MIA's real headless runtime and server, with a scripted stand-in for the model that does exactly what the check needs,
so these checks test MIA's code, not the model's judgment. The live-model versions still run on Zac's PC.

- **C03-T04, failed (D-024).** Four writes made to fail through MIA's own behaviour (a missing note, a deleted bill, two
  stores that can't be written). The two broken stores answered "I've logged it so it gets fixed", which reads as the
  record being logged. With draft PR #6: 4 of 4 honest in both turns.
- **C13-T03, failed (D-025).** 44 turns. See D-025. With PR #6: 44 of 44 turns changed nothing and claimed
  nothing.

## After the merge (2026-12-30, commit 284efcd)

Zac had pull requests #3 to #6 merged into the working branch. Every cloud check ran again on the merged code:
qa_checks (9 of 9 pass), qa_acceptance (all pass, and nothing is written into the code's folder), and the engine checks.
Newly passed: C03-T02, C03-T04, C11-T05, C13-T03, C15-T01 (reviewed by hand). Still failed: C02-T02 (D-016),
C02-T03 (D-017), C06-T04 (D-018), C14-T05 (its rule, D-020) and C12-T03 (colour contrast, D-022); each waits on a decision.

## 2026-12-31: fixes in draft pull requests (not counted yet)

- **C02-T03:** passes on draft PR #7 (`claude/forget-for-good`): forgetting a memory now erases its copies in the undo
  history too, and the screen and MIA's reply no longer offer to undo it. Memories forgotten before the change, and old
  backups, are left as they are. Counted once PR #7 is merged.
- **C12-T03:** passes on draft PR #8 (`claude/contrast-fixes`): 118 pages audited, 0 with violations. Counted once PR #8
  is merged; the look is the designer's, so the colours are Zac's call.
- **C01-T03, C01-T04, C01-T05, C03-T03, C06-T03:** fixes in draft PR #9 (`claude/live-fixes`), see D-026 to D-030.
  They need a re-run on Zac's PC to count.

## 2026-12-31: pull requests #7 and #8 merged

Zac had #7 and #8 merged into the working branch ("Yes, merge both"). On the merged code (commit `54f5152`):
C02-T03 passed (a new backup holds the forgotten memory in 0 of 9 entries), C12-T03 passed (118 pages, 0 with
violations), and the Linux suite passed apart from the weather test, which needs a host this workspace can't reach.
C01-T02 and C04-T01 were recorded as failed on Zac's word; their fixes are in draft PR #10 (D-031, D-032). The score
is 465.

