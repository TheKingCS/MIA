# Defect Register

*Permanent. Opened 2026-12-21 by the baseline audit (claude) at commit `ed09178` on `ccr-3cbebc99-nsf0wz`. A defect
is closed only by its verification step, recorded here with the commit and date. tools/qa_benchmark.py reads the
table: an open Critical row stops certification.*

*This repository is public, so security findings are listed here by id and severity only. Their details are kept
in Zac's private audit report, not in the repo.*

| ID | Title | Severity | Status | Found by |
|---|---|---|---|---|
| D-001 | Upload routes block the whole server while they save and index | High | Open (reproduced 2026-12-22; likely cause of the phone MP3 freeze) | Code reading, then C11-T03 |
| D-002 | Security finding S-1 (details held privately) | High | Open (fix waits on Zac) | Repository audit |
| D-003 | `master` is 1,105 commits behind the working branch | Medium | Open | Repository audit |
| D-004 | "MIA OS in a VM" CI fails: its pinned base image can no longer be pulled | Medium | Open | CI run 50639900585 |
| D-005 | Linux suite can't collect 7 Qt test files (libva-drm.so.2 missing) | Medium | Open | CI run 49439962650 |
| D-006 | Homestead sync scenarios fail where rsync isn't installed; scenario count in its docs is stale | Low | Open | Local run, 318 of 321 |
| D-007 | Flaky test: `test_today.py::test_assistant_phone_and_home_card` (12- vs 24-hour time) | Low | Open | CI run 50709100257 |
| D-008 | Standalone `mia-homestead` repo is frozen at 2026-10-01 and differs from `homestead/` in 21 files | Informational | Open | Repository audit |
| D-009 | Deprecated calls: `datetime.utcnow()`, Starlette status names, `import piper` | Informational | Open | CI warnings |
| D-010 | Music, inbox and textbook folders and the pending restore are kept in the code's folder, not MIA_HOME | Medium | Open | Acceptance run 2026-12-22 |
| D-011 | `/api/insurance/read` answers 500 to a body that isn't a document | Low | Open | C11-T02 |

## D-001: Upload routes block the whole server while they save and index

- **Severity:** High. Likely cause of the Android MP3 upload freeze in Zac's brief (screens stop loading until the app
  restarts). **Reproduced 2026-12-22** (C11-T03, tools/qa_acceptance.py): with the store lock held for 6 s, as a long
  turn holds it, a 40 MB song upload was sent; a route that needs no lock then took **4.7 s** instead of 0.02 s, and
  with the lock held but no upload it took 0.02 s. So while one upload waits, the whole server stops answering.
- **Root cause:** 15 routes in `server/app.py` are `async def` and call `_screen(...)` directly, which takes the store
  lock (`core/store_lock.py`) and then does disk work on the server's single event-loop thread. `/api/music/upload`
  holds the whole file in memory (up to 200 MB), writes it, then re-scans the entire music library. If a turn holds
  the store lock, the event loop waits on it, and nothing else is served. The codebase's own pattern elsewhere is
  `await run_in_threadpool(...)` (`/api/pocket/v1/voice`, `/api/backups`).
- **Affected:** the 15 routes listed in TEST_RESULTS.md, among them `/api/music/upload`, `/api/files/upload`,
  `/api/sync/blob` and `/api/backups`.
- **Reproduce:** `python -m tools.qa_acceptance --only stall`. On the phone: start a long Talk turn, then upload a
  100 MB MP3 while opening other screens.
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

## D-010: Some folders ignore MIA_HOME

- **Severity:** Medium. `core/data_root.py` says everything MIA writes goes under MIA_HOME (MIA OS, the Pi), but four
  defaults are still the code's folder: the music library (`core/music_manager.py`, `music_library/`), the inbox
  (`core/inbox_manager.py`, `inbox/`), textbooks (`core/textbook_manager.py`, `textbooks/`) and the pending restore
  (`core/backup_manager.py`, `restore_pending.zip`). The acceptance run with MIA_HOME set wrote songs and inbox items
  into the code's folder. On MIA OS's read-only image those writes fail, and the files sit apart from the rest of the
  person's data.
- **Proposed correction:** take each default from `core.data_root.home_dir(...)`; keep the old folder as a fallback
  read where it already has files, so nothing on the PC moves.
- **Verify:** the acceptance run's `home` check writes nothing into the code's folder.

## D-011: `/api/insurance/read` answers 500 to a body that isn't a document

- **Severity:** Low. Broken JSON or a JSON list sent as the file gives an Internal Server Error instead of "MIA couldn't
  read any text in that". The text reader raises on bytes that aren't a document.
- **Proposed correction:** catch the reader's error and answer 422 with the existing sentence. **Verify:** C11-T02.
