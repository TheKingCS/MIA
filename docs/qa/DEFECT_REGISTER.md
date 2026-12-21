# Defect Register

*Permanent. Opened 2026-12-21 by the baseline audit (claude) at commit `ed09178` on `ccr-3cbebc99-nsf0wz`. A defect
is closed only by its verification step, recorded here with the commit and date. tools/qa_benchmark.py reads the
table: an open Critical row stops certification.*

*This repository is public, so security findings are listed here by id and severity only. Their details are kept
in Zac's private audit report, not in the repo.*

| ID | Title | Severity | Status | Found by |
|---|---|---|---|---|
| D-001 | Upload routes block the whole server while they save and index | High | Open (suspected cause of the phone MP3 freeze, not yet reproduced) | Code reading |
| D-002 | Security finding S-1 (details held privately) | High | Open (fix waits on Zac) | Repository audit |
| D-003 | `master` is 1,105 commits behind the working branch | Medium | Open | Repository audit |
| D-004 | "MIA OS in a VM" CI fails: its pinned base image can no longer be pulled | Medium | Open | CI run 50639900585 |
| D-005 | Linux suite can't collect 7 Qt test files (libva-drm.so.2 missing) | Medium | Open | CI run 49439962650 |
| D-006 | Homestead sync scenarios fail where rsync isn't installed; scenario count in its docs is stale | Low | Open | Local run, 318 of 321 |
| D-007 | Flaky test: `test_today.py::test_assistant_phone_and_home_card` (12- vs 24-hour time) | Low | Open | CI run 50709100257 |
| D-008 | Standalone `mia-homestead` repo is frozen at 2026-10-01 and differs from `homestead/` in 21 files | Informational | Open | Repository audit |
| D-009 | Deprecated calls: `datetime.utcnow()`, Starlette status names, `import piper` | Informational | Open | CI warnings |

## D-001: Upload routes block the whole server while they save and index

- **Severity:** High. Candidate root cause for the Android MP3 upload freeze in Zac's brief (screens stop loading
  until the app restarts). The freeze itself is not recorded anywhere in the repo and has not been reproduced.
- **Root cause (suspected, from reading the code):** 19 routes in `server/app.py` are `async def` and call
  `_screen(...)` directly, which takes the store lock (`core/store_lock.py`) and then does disk work on the server's
  single event-loop thread. `/api/music/upload` holds the whole file in memory (up to 200 MB), writes it, then
  re-scans the entire music library (`core/music_manager.scan_library`). While that runs no other request is served,
  and if a turn in a worker thread holds the store lock, the event loop waits on it too. The codebase's own pattern
  elsewhere is `await run_in_threadpool(...)` (`/api/pocket/v1/voice`).
- **Affected:** the 19 routes listed in TEST_RESULTS.md, among them `/api/music/upload`, `/api/files/upload`,
  `/api/sync/blob` and `/api/backups`.
- **Reproduce:** start a long Talk turn, then upload a 100 MB MP3 from the phone while opening other screens, timing
  each. Automated: C11-T03 (10 concurrent requests including an upload during a turn).
- **Proposed correction (needs Zac's approval):** run each upload's `_screen` call through `run_in_threadpool`, and
  index only the new file instead of re-scanning the library.
- **Verify:** C11-T03 and C05-T04 pass; a screen opened during a 100 MB upload loads in under 2 seconds.

## D-002: Security finding S-1

- **Severity:** High. Details are in Zac's private audit report.
- **Verify:** C13-T04 passes.

## D-003: `master` is 1,105 commits behind the working branch

- **Severity:** Medium. Everything since 2026-12-12 lives only on `ccr-3cbebc99-nsf0wz`, and `master` has 2 commits
  the working branch lacks (586cf546, 80a9d717: the backup fix and K-0543). The phone build, Pages preview and the
  MIA OS workflows run from `master`, so they test old code, and a lost branch would lose 9 days of work.
- **Proposed correction:** Zac decides when to merge; bring master's 2 commits into the working branch first.
- **Verify:** `compare/master...ccr-3cbebc99-nsf0wz` shows 0 behind.

## D-004: "MIA OS in a VM" CI fails

- **Severity:** Medium. Run 50639900585 (2026-12-20) stops at `creating build container: unable to copy from source
  docker://quay.io/fedora-ostree-desktops/kinoite@sha256:7733...`: the pinned image digest is gone from the registry.
- **Proposed correction:** re-pin to a current Kinoite digest and re-run D9. **Verify:** the workflow passes.

## D-005: Linux suite can't collect 7 Qt test files

- **Severity:** Medium. "MIA OS proofs of concept", job suite-linux (run 49439962650): `ImportError: libva-drm.so.2`
  for test_main_window, test_home_dashboard and 5 more. Linux (MIA OS, the Pi) loses those tests.
- **Proposed correction:** install `libva-drm2` in that job. **Verify:** the job collects and passes them.

## D-006: Homestead sync scenarios need rsync

- **Severity:** Low. Local run 2026-12-21: 318 passed, 3 failed, all in `mia_home_sync_pushes_via_rsync`, because rsync
  isn't installed (known for Windows in CLAUDE.md). Its docs still say 245 scenarios; there are 321 checks.
- **Proposed correction:** skip with a clear reason when rsync is missing; update the count.
- **Verify:** 321 run where rsync exists with 0 failures; 3 skipped where it doesn't.

## D-007: Flaky time-format test

- **Severity:** Low. Failed once (run 50709100257: `'14:00 Dentist'` vs `'Today: 2 PM Dentist.'`), passed on the next
  runs with no change. The test depends on a clock style set elsewhere. **Verify:** 20 repeated runs pass.

## D-008: Standalone `mia-homestead` repo is stale

- **Severity:** Informational. Merged into `homestead/` on 2026-11-08 (DEC-0145); the standalone repo stopped at
  6e2fc85 (2026-10-01) and now differs in 21 files. Zac may want to archive it so no one builds on the old copy.

## D-009: Deprecated calls

- **Severity:** Informational. `datetime.utcnow()` (core/greenhouse_adjust.py, homestead/core/command_auth.py, the
  homestead simulator), Starlette's `HTTP_422_UNPROCESSABLE_ENTITY` and `HTTP_413_REQUEST_ENTITY_TOO_LARGE`, and
  `import piper`. Each breaks on a future library or Python version.
