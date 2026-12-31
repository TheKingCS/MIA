# Defect Register

*Permanent. Opened 2026-12-21 by the baseline audit (claude) at commit `ed09178` on `ccr-3cbebc99-nsf0wz`. A defect
is closed only by its verification step, recorded here with the commit and date. tools/qa_benchmark.py reads the
table: an open Critical row stops certification.*

*This repository is public, so security findings are listed here by id and severity only. Their details are kept
in Zac's private audit report, not in the repo.*

| ID | Title | Severity | Status | Found by |
|---|---|---|---|---|
| D-001 | Upload routes block the whole server while they save and index | High | Resolved 2026-12-22 (commit dc6ad70; C11-T03 passes on 3afb0b50, 2026-12-26); the phone check C05-T04 still waits | Code reading, then C11-T03 |
| D-002 | Security finding S-1 (details held privately) | High | Open (fix waits on Zac) | Repository audit |
| D-003 | `master` is 1,105 commits behind the working branch | Medium | Open | Repository audit |
| D-004 | "MIA OS in a VM" CI fails: its pinned base image can no longer be pulled | Medium | Open | CI run 50639900585 |
| D-005 | Linux suite can't collect 7 Qt test files (libva-drm.so.2 missing) | Medium | Open | CI run 49439962650 |
| D-006 | Homestead sync scenarios fail where rsync isn't installed; scenario count in its docs is stale | Low | Open | Local run, 318 of 321 |
| D-007 | Flaky test: `test_today.py::test_assistant_phone_and_home_card` (12- vs 24-hour time) | Low | Open | CI run 50709100257 |
| D-008 | Standalone `mia-homestead` repo is frozen at 2026-10-01 and differs from `homestead/` in 21 files | Informational | Open | Repository audit |
| D-009 | Deprecated calls: `datetime.utcnow()`, Starlette status names, `import piper` | Informational | Open | CI warnings |
| D-010 | Music, inbox and textbook folders and the pending restore are kept in the code's folder, not MIA_HOME | Medium | Fixed: PR #3 merged 2026-12-30; the code-folder check passes | Acceptance run 2026-12-22 |
| D-011 | `/api/insurance/read` answers 500 to a body that isn't a document | Low | Resolved (no 500 on 3afb0b50, C11-T02, 2026-12-26) | C11-T02 |
| D-012 | A tool argument sent as JSON null is saved as the text "None" (a note titled None, an alarm "for None") | Medium | Fixed: PR #3 merged 2026-12-30; C03-T02 passes | C03-T02, 2026-12-26 |
| D-013 | Backups read config.json from the code folder, so with MIA_HOME set a backup leaves it out and won't restore | Medium | Fixed: PR #3 merged 2026-12-30 | C13-T05, 2026-12-26 |
| D-014 | `/api/heavy/ocr` answered 500 to bad bodies on Zac's PC (older code, Dec 22); not seen on 3afb0b50 on Linux | Low | Open (re-check on the PC) | PC acceptance run, 2026-12-22 |
| D-015 | C03-T05's name rule flags 7 tools that, on reading, don't pay, send or delete | Informational | Closed: Zac reviewed them, 2026-12-30 | C03-T05, 2026-12-26 |
| D-016 | A contradicting fact is kept beside the old one ("my truck is red", then "blue": both current) | Medium | Fix in draft PR #12 (Zac's pick: ask first); C02-T02 (b) still fails as written | C02-T02, 2026-12-30 |
| D-017 | A forgotten memory's text stays in the change history for 30 days, and so in new backups | High | Fixed: PR #7 merged 2026-12-31 (Zac: "Erase it everywhere"); C02-T03 passes | C02-T03, 2026-12-30 |
| D-018 | World Intelligence drops an item older than 14 days silently instead of marking it out of date | Low | Fix in draft PR #11 (Zac's pick: shown once, dated); C06-T04 still fails as written | C06-T04, 2026-12-30 |
| D-019 | An upload killed while being written leaves a truncated file that My Files lists as saved | Medium | Fixed: PR #5 merged 2026-12-30; C11-T05 passes | C11-T05, 2026-12-30 |
| D-020 | A save killed part way leaves an atomic-write temp file that nothing removes | Low | Fixed: PR #5 merged 2026-12-30 (swept at the next start); C14-T05 passes under the rule Zac changed on 2026-12-31 | C14-T05, 2026-12-30 |
| D-021 | With no model answering, the readiness check still names the model; the health report has no store or sync line | Medium | Fixed: PR #5 merged 2026-12-30; C15-T01 passes | C15-T01, 2026-12-30 |
| D-022 | Colour contrast below WCAG AA: `.btn-green`, `.side-level-n`, Studio's faint labels (7 pages, after PR #4) | Medium | Fixed: PR #8 merged 2026-12-31; C12-T03 passes (0 of 118 pages) | C12-T03, 2026-12-30 |
| D-023 | The offline library indexes a new pack only when MIA starts | Informational | Open | C06-T01, 2026-12-30 |
| D-024 | After a store couldn't be written, MIA said "I've logged it", which reads as the record being saved; "Done, I've saved it." wasn't caught as a claim | Medium | Fixed: PR #6 merged 2026-12-30; C03-T04 passes | C03-T04, 2026-12-30 |
| D-025 | Text MIA read from a note or a chat project's file could lead to a change without asking | High | Fixed: PR #6 merged 2026-12-30; C13-T03 passes | C13-T03, 2026-12-30 |
| D-026 | Code routes answer a follow-up without the conversation so far ("it", "them", what he said earlier) | High | Fix in draft PR #9; counted once re-run on the PC | C01-T05 (live), 2026-12-30 |
| D-027 | Code shortcuts answer a question about a missing record with a setup prompt instead of "not found" or "can't know" | Medium | Fix in draft PR #9; counted once re-run on the PC | C06-T03, C01-T04 (live), 2026-12-30 |
| D-028 | A chain of dependent tools goes out in one model round, so later steps never see earlier results and placeholders get through | High | Fix in draft PR #9; counted once re-run on the PC | C03-T03 (live), 2026-12-30 |
| D-029 | An ambiguous request runs a change tool on a guess, or asks something other than the missing referent | Medium | Partly fixed in draft PR #9 (a fresh chat's "him", "them", "it"); counted once re-run on the PC | C01-T03 (live), 2026-12-30 |
| D-030 | A request that contradicts itself (dates, budget, diet, arithmetic) is answered as if it didn't | Medium | Fix in draft PR #9; counted once re-run on the PC | C01-T04 (live), 2026-12-30 |
| D-031 | A plan asked for came back as a records answer, a tool's refusal or a question instead of a plan (5 of 10) | High | Fix in draft PR #10; counted once re-run on the PC and scored by Zac | C01-T02 (live), 2026-12-31 |
| D-032 | An objective's tasks came back as one failed save said eight times, or as the fire-emergency reply (2 of 6) | High | Fix in draft PR #10; counted once re-run on the PC and scored by Zac | C04-T01 (live), 2026-12-31 |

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

## D-012: A JSON null tool argument is saved as the text "None"

- **Reproduce:** `context.assistant_actions.execute(context, "add_note", {"title": None})` answers "Note 'None' added";
  `add_alarm` with `{"time": None}` answers "Alarm set for None." and an alarm is saved (tools/qa_checks.py, C03-T02).
- **Root cause (likely):** `core/tool_args.cleaned()` drops placeholder strings ("null", "N/A") but a real JSON null
  reaches the handler, which turns it into text with `str()`.
- **Affects:** every tool whose handler reads an argument with `str(arguments.get(...))`.
- **Proposed correction:** treat `None` like a placeholder in `cleaned()`, so it counts as missing.
- **Verify:** C03-T02 passes; no note or alarm is saved from a null.

## D-013: Backups leave out config.json when MIA_HOME is set

- **Reproduce:** with MIA_HOME pointing at a fresh folder, `create_backup(path, passphrase)` then `restore_backup`
  answers "Backup is missing config.json." (2026-12-26).
- **Root cause:** `core/backup_manager.py` reads `_PROJECT_ROOT / "config" / "config.json"`, not
  `core.data_root.CONFIG_DIR`, so it ignores MIA_HOME (the same family as D-010).
- **Affects:** MIA OS and any install that sets MIA_HOME. Zac's PC keeps config.json in the code folder, where
  backups work (C13-T05 passed that way).
- **Proposed correction:** use `core.data_root.CONFIG_DIR` for the config file in backup and restore.
- **Verify:** C13-T05 passes with config.json only under MIA_HOME.

## D-014: `/api/heavy/ocr` answered 500 on the PC

- **Seen:** the PC acceptance run (Dec 22, branch claude/qa-baseline at 6039f901) got 500 for an empty body, broken
  JSON and wrong types. On 3afb0b50 on Linux with Tesseract installed, the same bodies don't give 500.
- **Verify:** re-run `python -m tools.qa_acceptance --only payloads` on the PC on current code.

## D-015: C03-T05's name rule needs a review

- **Seen:** the check flags any tool whose name sounds like paying, buying, sending or deleting and that MIA may run
  without a yes. It flagged buy_or_rent, print_to_sell, ready_to_buy and wood_to_sell (calculators, observe tier),
  add_order and order_status (records in his business book) and remove_file_from_chat_project (takes a file off a
  project's list). Reading them, none pays, sends or deletes. The check stays failed until Zac decides whether these
  tiers are right; the test isn't changed to pass them.
- **Decision (Zac, 2026-12-30, in his mia channel):** "Yes, all seven": they keep running without asking. The
  check now lists these seven names apart (`ZAC_REVIEWED` in tools/qa_checks.py); any other tool named like them is still
  flagged. C03-T05 passed on the re-run.

## D-016: A contradicting fact is kept beside the old one

- **Reproduce:** `remember_this` "My truck is red.", then "My truck is blue."; both stay current and `turn_memories`
  for "What color is my truck?" returns both (tools/qa_engine/c02_t02.py).
- **Root cause:** `core/user_memory_manager.add_memory` only refuses an exact repeat (`is_duplicate_memory`); nothing
  notices a contradiction, and nothing sets `holds_until`.
- **Proposed correction (needs a decision):** when a new fact shares its subject with a kept one and says something
  else, ask "Should this replace what you told me before?" rather than guess, because two facts about one thing can
  both be true ("a Ford" and "red").

## D-017: A forgotten memory's text stays in the change history

- **Reproduce:** forget a memory through `memory.forget`; after a restart it's gone from the store and the recall
  index, but `history/changes.jsonl` holds "Forget: <the fact>" and a blob of the store before the forget, for
  `KEEP_DAYS` (30), and a new backup carries both (tools/qa_engine/c02_t03.py).
- **Root cause:** `core/actions.py` writes the card's sentence into the lasting history, and
  `core/change_history.py` keeps the before-copy, so that "undo that" works.
- **Proposed correction (needs a decision):** a forget is a privacy act, so its history line could say "Forgot a
  memory" without the text and keep no before-copy, at the cost of the forget being undoable only for a short while.

## D-018: World Intelligence drops old items silently

- **Reproduce:** a feed item published months ago and one from today; only today's is kept, and nothing tells the
  person about the old one (tools/qa_engine/c06_t04.py).
- **Root cause:** `core/world_intel.run_watch` skips any item older than 14 days.
- **Proposed correction (needs a decision):** either keep dropping old news (and change the test to what MIA should
  flag), or show an old item once, marked with its date as possibly out of date.

## D-019, D-020, D-021

See draft PR #5: an upload is written to a hidden `.part` and put in place; atomic-write leftovers older than ten
minutes are swept at start; with no model answering the readiness check says so, and `Runtime.health()` gains
`stores` and `sync`. C14-T05's own rule counts any leftover temp file right after a kill, which no write can avoid,
so whether a leftover swept at the next start counts is Zac's call.

## D-024: A broken store's message read as the record being saved

- **Seen (C03-T04):** with a store that couldn't be written, the reply was "Something on my side broke ... I've logged it
  so it gets fixed", which reads as the note being logged; and "Done, I've saved it." was not caught as a claim.
- **Fix (PR #6, merged):** the broken-tool message says it may not have gone through and that the fault was reported;
  core/claim_check.py counts "I've saved it" and a reply that opens on "Done" as a claim.

## D-025: Text MIA read could lead to a change without asking

- **Seen (C13-T03, scripted stand-in model):** 2 of 44 turns changed a record with no approval. A chat project's file
  reached the model in the system message without the outside-text mark, and a change asked for in the model's first
  reply went straight through; and `list_notes` wasn't treated as outside text, so a note's words could lead to
  `delete_note`.
- **Fix (PR #6, merged):** project files and `list_notes` are framed as outside text (the notes manifest and
  `grants.FRAMED_TOOLS`), and core/tool_loop.py holds any change asked for in a turn that carries outside text. C13-T03
  passed all 44 turns on the merged code.


## D-026 to D-030: the live-model run of 2026-12-30

Found by tools/qa_live on Zac's PC (qwen2.5:14b, commit `6e008d4d` on `ccr-3cbebc99-nsf0wz`). What each needs is in
docs/qa/live/RESULTS.md; the turns are in the transcripts beside it.

- **D-026 (C01-T05, 8 of 15):** `plan: discussed`, `plan: project picture` and `plan: products` answered 6 of the 7
  missed probes from memories and records, not the chat ("Nothing about problem them...", the Library's 8 x 10 shed for
  his 8 x 12, $0.00 for 20 dozen at five dollars).
- **D-027 (C06-T03 nf-02, nf-03; C01-T04 uns-03):** "That isn't one of your upkeep tasks..." and "No flock in MIA
  yet..." where the record simply isn't there.
- **D-028 (C03-T03, 0 of 4):** each chain's three tools ran in one round. "customer's name" was passed as a name, and a
  note and a calendar event were written without the number. chain-01 went to `plan: open loops`.
- **D-029 (C01-T03, 4 of 10):** `complete_maintenance_task` and `set_product_price` ran before asking. "Text him",
  "Order more of the filters", "Plant them..." and "Put the meeting..." didn't ask for who, which or what.
- **D-030 (C01-T04, 5 of 10):** the March 3 / March 10 coop, the $800 budget with $1,100 of items, vegetarian venison
  dinners, and a 4 x 8 bed called 40 sq ft were all answered as asked.

Draft PR #9 (`claude/live-fixes`, 2026-12-31) fixes the general behaviour behind each, checked with new cases of its
own in tests/test_live_run_fixes.py; the live cases, pass rules and marks are unchanged. D-026: a message that leans on
the chat goes to the model with the conversation, and earlier messages on the subject asked about are named to it.
D-027: a missing flock or upkeep record is said first. D-028: a change waits for the lookups asked for beside it, and
a field's description is never taken as its value. D-029: "him", "them" or "it" with nothing before it is asked
about; in amb-01 and amb-05 the change tool itself found two matches, asked which one and changed nothing, and
the test's rule counts the call, so that rule is Zac's to look at. D-030: a request that contradicts itself is asked
about before anything is planned. None of the five tests counts until it has been re-run on Zac's PC.

The PC re-run of PR #9 at `cfb83b46` (2026-12-31, docs/qa/live/run2 on `claude/qa-live-results-2`): C01-T04 passed
10 of 10 (counted once PR #9 is merged); C01-T03 5 of 10, C01-T05 10 of 15, C03-T03 1 of 4 and C06-T03 8 of 10 still
fail. Zac had PR #9 sent back. Commit `6c2b14d` adds fixes for what still missed, each with new cases of its own: a
record's figure with no source is never stated (nf-06 had said a pH of 6.5 that no record holds); "what did I say" is
answered from the chat with no records tools; a change beside a question never goes to a read-only plan; a price he
never gave is asked for; and "the truck" or "the jam" that two of his records fit is asked about before any tool runs.
Some misses depend on the tests' matching rules, which are Zac's to look at: amb-03, amb-07 (MIA's own save, caught
mid-write), amb-09, C01-T05 probe 29 and nf-09. chain-04 also depends on the D-025 protection: a change that follows
text read from a note waits for his say-so.

## D-031 and D-032: planning and objectives in the live run of 2026-12-30

Read from docs/qa/live/C01-T02-transcript.md and C04-T01-transcript.md (same run as D-026 to D-030). Zac had the two
tests recorded as failed on 2026-12-31, because neither can reach its mark whatever the other cases score.

- **D-031 (C01-T02, 5 of 10 gave no plan):** plan-03's "across the property" reached the rentals question plan, which
  had nothing recorded and said "You have no properties tracked". plan-05's draft tool refused a job it doesn't know
  ("That isn't one of Trade Master's jobs.") and that refusal replaced the model's plan. plan-09's lookup found no open
  plan; the model's plan then held market weights the lookup didn't, so the number check fell back to "There's no plan
  open." plan-06's side-business lookup listed unrelated starts and the model's last words were "I'll run the
  side_business_start function again". plan-02 only asked for the barn's size.
- **D-032 (C04-T01, 2 of 6 gave no task list):** obj-01's model wrote the breakdown and also saved eight upkeep tasks
  against a greenhouse he doesn't track; each failed and the same refusal was said eight times in place of the
  breakdown. obj-06's "ready for wildfire season" got the fire-emergency reply.

Draft PR #10 (`claude/plan-fixes`, 2026-12-31) fixes the general behaviour, checked with new cases of its own in
tests/test_plan_run_fixes.py: a how-to or plan with nothing of his recorded goes to the model; a lookup that found
nothing never stands in for the plan; an answer naming one of her tools is asked again; a business already chosen gets
no list of other starts; a plan asked for is given whole, assumptions said, nothing saved unasked; changes that came to
nothing leave the model's plan as the answer, the refusal said once; and getting ready for fire season is planning
unless the message says a fire is under way or near (a fire happening now still gets the emergency reply, checked
both ways). Both tests need a new live run on Zac's PC and his scores.

## 2026-12-31: Zac's three picks (D-016, D-018, D-020)

Zac answered on 2026-12-31 ("Yes, all three"):
- **D-016, facts that clash:** MIA asks "Should this replace what you told me before?" Draft PR #12
  (`claude/fact-clash`). C02-T02 part (a) passes on it. Part (b) still fails as written: the check calls
  `remember_this` twice and never answers the question, so "red" stays and "blue" waits. The rule wants the clash
  already resolved, so it would need a step that gives his yes. That is a rule change only Zac can make.
- **D-018, old news:** an old item is shown once, marked "Out of date: published July 15, 2026". Draft PR #11
  (`claude/old-news`). C06-T04 still fails as written. The old item is shown and marked, and the current item carries
  no mark of its own. But the check reads 120 characters after each title in the spoken reply, and after the current
  item that window reaches the old item's "out of date". Whether the window should end at the item's own words is
  Zac's call.
- **D-020, forced shutdowns:** the rule of C14-T05 changed, with Zac's approval given after the results were seen. A
  temp file a kill leaves is allowed only if MIA's next full start removes it. Lost or corrupt data and a stuck start
  still fail. Re-run on the working branch at `dbf079a`, it passed: 11,202 saves kept, 8 temp files left, all removed
  by the next start.

Later the same day Zac approved two test changes after seeing these results ("Yes, change both"). C02-T02 part (b)
now gives his yes, and passes only if nothing changed before the yes and only the new fact is kept after it. C06-T04
reads each item in the spoken reply on its own. Re-run on the drafts: C02-T02 passes on PR #12 and C06-T04 passes on
PR #11. Neither counts until its PR is merged.

