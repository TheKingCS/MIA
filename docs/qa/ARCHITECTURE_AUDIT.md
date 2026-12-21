# Architecture Audit and Feature Inventory

*Phases 1 to 3 of the certification brief. Commit `ed09178` on `ccr-3cbebc99-nsf0wz`, 2026-12-21. Levels are the
brief's four (1 code exists, 2 works normally, 3 survives failure, 4 ready for daily use); a level is given only with
evidence, and "1" means the code and its unit tests exist but nothing has driven the real thing.*

## Repositories

| | TheKingCS/MIA | TheKingCS/mia-homestead |
|---|---|---|
| Visibility | public | private |
| Branches | `master` (3,254 commits), `ccr-3cbebc99-nsf0wz` (4,357; the live working branch), `claude/design-standards` | `master` only |
| Last change | 2026-12-21 (working branch); `master` 2026-12-12 | 2026-10-01 |
| State | working branch 1,105 ahead, 2 behind `master` (D-003) | merged into MIA's `homestead/` on 2026-11-08 (DEC-0145); now stale (D-008) |
| Size | 5,625 tracked files; core 973 Python files (334k lines); 35 modules; 123 web pages; 358 API routes; 1,568 test files; 315 decisions | |

One cloud session ("MIA") pushes to the working branch many times a day; anything built for certification should go on
its own branch to avoid collisions.

## Dependencies

Python 3.12 on the PC (3.13 in MIA OS). `requirements.txt` pins: PySide6 (desktop UI), cryptography (sealed stores,
backups), FastAPI, uvicorn and pywebpush (the server and push), libzim (offline library), Pillow, Vosk, Piper and
Kokoro (offline speech), sounddevice and numpy, mutagen (music tags), psutil, astral, pyserial, plaid-python,
playwright (her browser), comtypes on Windows. Local models through Ollama (qwen2.5:14b for Talk, on the RX 7900 XTX);
llama.cpp on the phone. MIA OS installs a hash-locked copy (`os/requirements.lock`). Homestead needs only PyYAML.

## How the parts talk

```
 phone app (android-phone/, its own Python + llama.cpp)   glasses   3DS (devices/pocket)   Echo (devices/speaker)
        \                                                    |            |                       /
         `----------------- HTTPS/HTTP to server/app.py (FastAPI, port 8765; Pocket listener 8766) --'
                                          |
   web/ (123 pages, shell.js + mia.js)  ---+--- gui/ (PySide6 desktop) --- modules/ (35, via ModuleBase)
                                          |
                                  core/ (AppContext: config, events, stores, store lock, LLM manager,
                                         voice, tools, missions, sync, security log, loops)
                                          |
             Ollama (local model)   homestead/ (own core, talks through snapshots)   financial_snapshots/
```

Layering rule: `core/` imports nothing else in the project; modules and the GUI reach core only through `AppContext`.
The server serialises store access with one lock, released while the model thinks (`core/store_lock.py`).

## Feature inventory by benchmark category

| Cat | Capability | Where | Level (evidence) | Gaps found |
|---|---|---|---|---|
| C01 | Intent sorting, reasoning in code before the model, conversation state | core/message_kind.py, core/conversation_state.py, core/her_asks.py | 1 (unit tests; message_kind 48 of 49 labelled cases per T-0009) | No end-to-end reasoning test with the live model |
| C02 | Memory, recall index, User Sync, memory vault, per-profile views | core/user_memory_manager.py, core/recall_index.py, core/user_sync.py | 1 | Delete-from-backups and cross-session tests with the real app not found |
| C03 | About 175 tools, approval cards, undo, job steps | core/assistant_tools.py, core/actions.py, core/job_steps.py | 1; tool choice 307 of 316 on the PC (2026-12-07, not re-run) | Q-0018: record-writing shortcuts still word patterns |
| C04 | Missions, projects, tasks, adventures, plans that become missions | core/mission_manager.py, core/task_manager.py, core/project_plans.py | 1 | T-0060 (plans confirmed together become guided missions) open |
| C05 | Offline STT and TTS, voice turns, music library, uploads | core/voice_manager.py, core/music_manager.py, server/app.py | 1 | MP3 freeze not in the repo's records; D-001 suspected |
| C06 | Offline library (Kiwix), sources shown with answers, online lookup | core/offline_library.py, core/show_source.py, core/world_sources.py | 1 | No citation accuracy check against a fixed question set |
| C07 | Council chat, floor with budgets, glasses Council Mode | core/council.py, core/council_floor.py, core/council_session.py | 1 | Codex and Copilot not signed in (T-0006); no live three-model run on record |
| C08 | Local model, offline-first stores, phone and PC sync | core/local_model.py, core/sync.py, core/home_link.py | 1 | No "network unplugged for a day" run on record |
| C09 | Android app with its own server and model | android-phone/ | 1 (builds in CI) | Newest build not yet installed (T-0012); S-1 (D-002) |
| C10 | Pi entry point, hardware notes | core_main.py, docs/HARDWARE.md | 1 | Pi comes after PC, phone and glasses by the repo's own order (DEC-0015); no hardware run |
| C11 | 358 routes, bearer sessions, device keys, phone access switch, security headers | server/app.py | 2 for routes driven by tests (Windows CI) | D-001; no load or concurrency test |
| C12 | 123 pages, themes, Theme Studio, page looks | web/ | 2 (page load in a real browser, CI) | No accessibility audit; 0zzA layout brainstorm open |
| C13 | Sealed stores, vault, security log, child accounts, safety floor | core/secrets_manager.py, core/security_log.py, core/first_aid_floor.py | 1 | S-1 failed; no penetration test |
| C14 | Store lock, backups, restore drill | core/store_lock.py, core/backup_manager.py, core/restore_drill.py | 1 | No endurance or forced-restart runs |
| C15 | Capability status, loops, self audit, diagnostics | core/capabilities.py, core/loops.py, core/self_audit.py | 1 | Loop tasks T-0051 to T-0069 open |

Pieces Zac designed outside the repo and not in it yet: MIA Hangar (drone build library), the Minecraft server panel,
the VM viewer through Guacamole.
