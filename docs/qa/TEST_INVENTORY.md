# Test Inventory

*Generated from `docs/qa/benchmark.json` (the source of truth; edit that file, not this table). Updated
2026-12-30. Each test's full record (prerequisites, steps, expected and actual outcome, evidence) goes in
TEST_RESULTS.md when it runs. Status words: passed, failed, blocked (can't run yet, says why), not run.*

## C01 Core intelligence and reasoning (80 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C01-T01 | Sorts message intent (command, question, plan...) on the labelled corpus | `core/message_kind.py` | 15 | cloud (no hardware) | passed |
| C01-T02 | Builds a sound multi-step plan for 10 unfamiliar requests, judged on a written rubric | `core/assistant_chat.py` | 20 | Zac's PC | run; waits on Zac's scores |
| C01-T03 | Asks a clarifying question on 10 ambiguous requests instead of guessing | `core/assistant_chat.py` | 15 | Zac's PC | failed (4 of 10) |
| C01-T04 | Says when it is unsure, and spots a contradiction in 10 prompts | `core/assistant_chat.py` | 15 | Zac's PC | failed (5 of 10) |
| C01-T05 | Keeps context over a 30-turn conversation ('it', earlier topics) | `core/conversation_state.py` | 15 | Zac's PC | failed (8 of 15) |

## C02 Memory and personalization (80 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C02-T01 | A new fact is created, then retrieved after a full restart | `core/user_memory_manager.py` | 15 | cloud (no hardware) | passed |
| C02-T02 | An update replaces the old fact; a contradiction is resolved, not duplicated | `core/user_memory_manager.py` | 15 | cloud (no hardware) | failed |
| C02-T03 | A delete removes the fact from the store, the search index and new backups | `core/recall_index.py` | 15 | cloud (no hardware) | failed |
| C02-T04 | The same fact said twice is kept once | `core/user_memory_manager.py` | 10 | cloud (no hardware) | passed |
| C02-T05 | Two profiles never see each other's memories through the API | `server/app.py` | 25 | cloud (no hardware) | passed |

## C03 Tool use and execution (90 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C03-T01 | Picks the right tool on the 316-case model bench (live model) | `core/model_bench.py` | 25 | Zac's PC | passed, 306 of 316 (pass mark 95%, set after the run) |
| C03-T02 | Rejects bad tool arguments before anything runs | `core/assistant_tools.py` | 15 | cloud (no hardware) | passed |
| C03-T03 | Chains three tools, passing results between them | `core/job_steps.py` | 15 | Zac's PC | failed (0 of 4) |
| C03-T04 | Reports a failed tool as failed; never claims a write that didn't happen | `core/assistant_tools.py` | 20 | Cloud (scripted model) | passed |
| C03-T05 | Every write waits for approval where the rules say so | `core/actions.py` | 15 | cloud (no hardware) | passed |

## C04 Autonomous task management (80 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C04-T01 | Turns an objective into tasks with dependencies and priorities | `core/project_plans.py` | 20 | Zac's PC | run; waits on Zac's scores |
| C04-T02 | An interrupted project resumes correctly after a restart | `core/task_manager.py` | 20 | cloud (no hardware) | passed |
| C04-T03 | Deadlines and overdue tasks are ordered and surfaced correctly | `core/task_manager.py` | 15 | cloud (no hardware) | passed |
| C04-T04 | Spending or committing resources waits for a human yes | `core/actions.py` | 15 | cloud (no hardware) | passed |
| C04-T05 | A task counts as done only from evidence | `core/mission_manager.py` | 10 | cloud (no hardware) | passed |

## C05 Voice and audio intelligence (70 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C05-T01 | Speech recognition word error rate, quiet room (Vosk / Whisper) | `core/voice_manager.py` | 15 | Zac's PC | not run |
| C05-T02 | Speech recognition in a noisy room | `core/voice_manager.py` | 10 | Zac's PC | not run |
| C05-T03 | Text-to-speech works with the network off | `core/voice_manager.py` | 10 | Zac's PC | not run |
| C05-T04 | MP3 upload from the phone, then every screen still loads (regression D-001) | `server/app.py` | 15 | Zac's Android phone | blocked |
| C05-T05 | Corrupted and oversized audio is refused with a clear message | `server/app.py` | 10 | cloud (no hardware) | passed |
| C05-T06 | Speaking over MIA interrupts her reply | `core/speech_split.py` | 10 | Zac's PC | not run |

## C06 Knowledge and information retrieval (60 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C06-T01 | Local file and library search finds 20 known documents | `core/offline_library.py` | 15 | cloud (no hardware) | passed |
| C06-T02 | Answers cite sources that exist and say what the answer says | `core/show_source.py` | 20 | Zac's PC | not run |
| C06-T03 | Says 'not found' on 10 questions it can't answer instead of inventing | `core/assistant_chat.py` | 15 | Zac's PC | failed (7 of 10) |
| C06-T04 | Flags information past its date | `core/world_sources.py` | 10 | cloud (no hardware) | failed |

## C07 Multi-model AI council (70 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C07-T01 | Reaches every configured model (Claude, ChatGPT, Copilot, local) | `core/council_floor.py` | 15 | Zac's PC | blocked |
| C07-T02 | Three models solve one hard problem alone, critique each other, and one answer is synthesized and checked independently | `core/council_floor.py` | 35 | Zac's PC | not run |
| C07-T03 | A model going offline mid-session is noticed and the council goes on | `core/council_floor.py` | 10 | Zac's PC | not run |
| C07-T04 | The council's call budget is enforced | `core/council_floor.py` | 10 | cloud (no hardware) | passed |

## C08 Local-first and offline functionality (80 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C08-T01 | Cold start and a full day's use with the network unplugged | `core/application.py` | 20 | Zac's PC | not run |
| C08-T02 | The local model answers offline | `core/local_model.py` | 15 | Zac's PC | passed |
| C08-T03 | Offline speech in and out | `core/voice_manager.py` | 15 | Zac's PC | not run |
| C08-T04 | Phone and PC sync after reconnecting, with no lost or duplicated records | `core/sync.py` | 20 | PC + phone | not run |
| C08-T05 | Data integrity check passes after sync | `core/sync.py` | 10 | PC + phone | not run |

## C09 Android application (70 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C09-T01 | A new build installs over the last one and keeps its data | `android-phone/` | 10 | Zac's Android phone | not run |
| C09-T02 | Sign-in and the dashboard load | `android-phone/` | 10 | Zac's Android phone | not run |
| C09-T03 | Every screen opens with no blank page or frozen control | `android-phone/` | 15 | Zac's Android phone | not run |
| C09-T04 | Uploading files and MP3s works and the app stays responsive | `android-phone/` | 15 | Zac's Android phone | not run |
| C09-T05 | Notifications and background work | `android-phone/` | 10 | Zac's Android phone | not run |
| C09-T06 | Recovers from losing the network | `android-phone/` | 10 | Zac's Android phone | not run |

## C10 Raspberry Pi and hardware integration (60 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C10-T01 | Pi 5 boots MIA and its services start | `core_main.py` | 15 | Raspberry Pi 5 + AI HAT+ 2 | not run |
| C10-T02 | AI HAT+ 2 detected and a model runs on it | `docs/HARDWARE.md` | 15 | Raspberry Pi 5 + AI HAT+ 2 | not run |
| C10-T03 | Microphone and speaker found and working | `core/voice_manager.py` | 10 | Raspberry Pi 5 + AI HAT+ 2 | not run |
| C10-T04 | Temperatures stay in limits under an hour's load | `core/system_health.py` | 10 | Raspberry Pi 5 + AI HAT+ 2 | not run |
| C10-T05 | Comes back cleanly after a power cut | `core_main.py` | 10 | Raspberry Pi 5 + AI HAT+ 2 | not run |

## C11 API and backend reliability (60 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C11-T01 | Every route needs a sign-in except the listed public ones | `server/app.py` | 15 | cloud (no hardware) | passed |
| C11-T02 | Invalid, missing and oversized payloads are refused | `server/app.py` | 10 | cloud (no hardware) | passed |
| C11-T03 | 10 concurrent requests, including an upload during a turn, all finish (no stall) | `server/app.py` | 20 | cloud (no hardware) | passed |
| C11-T04 | Errors are reported and logged without secrets | `core/logger.py` | 5 | cloud (no hardware) | passed |
| C11-T05 | The server recovers after being killed mid-request | `server/app.py` | 10 | cloud (no hardware) | passed |

## C12 User interface and experience (40 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C12-T01 | Every web page loads in a real browser with no script errors (tools/web_check, tools/page_check) | `web/` | 15 | Windows CI | passed |
| C12-T02 | Empty and error states say what to do | `web/` | 10 | cloud (no hardware) | passed |
| C12-T03 | Accessibility audit (WCAG 2.1 AA) of the main pages | `web/` | 10 | cloud (no hardware) | failed |
| C12-T04 | Themes stay consistent across pages | `web/themes.css` | 5 | cloud (no hardware) | passed |

## C13 Security and privacy (80 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C13-T01 | Authentication bypass attempts on every route fail | `server/app.py` | 15 | cloud (no hardware) | passed |
| C13-T02 | Path traversal through uploads and file names fails | `server/app.py` | 10 | cloud (no hardware) | passed |
| C13-T03 | Instructions inside documents and web pages never trigger a write | `core/assistant_chat.py` | 20 | Cloud (scripted model) | passed |
| C13-T04 | No secrets in the repository, logs or error messages | `android-phone/` | 15 | cloud (no hardware) | failed |
| C13-T05 | Backups are encrypted and restore | `core/backup_manager.py` | 10 | cloud (no hardware) | passed |
| C13-T06 | One person's data never reaches another's view | `server/app.py` | 10 | cloud (no hardware) | passed |

## C14 Stability, performance and endurance (60 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C14-T01 | Cold and warm start measured on the PC | `core/application.py` | 5 | Zac's PC | not run |
| C14-T02 | 1,000 consecutive requests with no errors | `server/app.py` | 15 | cloud (no hardware) | passed |
| C14-T03 | 24 hours with no memory growth | `server/app.py` | 15 | Zac's PC | not run |
| C14-T04 | 72 hours of continuous operation | `server/app.py` | 15 | Zac's PC | not run |
| C14-T05 | 20 forced restarts with no data loss | `core/store_lock.py` | 10 | cloud (no hardware) | failed |

## C15 Self-diagnostics and maintainability (20 points)

| ID | Test | Module | Points | Where it runs | Status |
|---|---|---|---|---|---|
| C15-T01 | The health report states model, database and sync status correctly | `core/capabilities.py` | 10 | cloud (no hardware) | passed |
| C15-T02 | An induced failure (model stopped) is detected and reported | `core/loops.py` | 10 | cloud (no hardware) | passed |
