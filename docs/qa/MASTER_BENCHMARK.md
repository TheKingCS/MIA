# MIA Master Benchmark

*From Zac's certification brief (2026-12-21). The benchmark itself is `benchmark.json`; `python -m tools.qa_benchmark`
works out the score from it. This file explains the rules. Baseline: commit `ed09178` on `ccr-3cbebc99-nsf0wz`,
2026-12-21.*

## Current score

**500 / 1000, Incomplete, not certifiable** (2026-12-31). C02-T02 and C06-T04 pass on `5805a5e` (pull requests #11 and #12 merged) under test changes Zac approved on 2026-12-31 **after seeing the results**. C14-T05 passed on `dbf079a` under a rule Zac changed on 2026-12-31 **after seeing the results** (a temp file a kill leaves is allowed only if the next start removes it). Most tests ran on commit `284efcd`, after Zac had pull
requests #3 to #6 merged into the working branch; C02-T03 and C12-T03 passed on `54f5152`, after he had #7 and #8
merged. The live-model tests ran on Zac's PC on the evening of 2026-12-30, on `6e008d4d` (docs/qa/live/RESULTS.md).
35 tests passed with evidence and 10 failed. One failure is the security test C13-T04, which waits on the new phone
signing key. 2 are blocked and 25 haven't been scored. C01-T02 and C04-T01 were recorded as failed on Zac's word
(2026-12-31), since neither could reach its mark. C03-T01 passed at 306 of 316 against a pass mark of 95% that Zac set on 2026-12-31 **after the
score had been seen**, because none was written before the run. It was 15 at the first baseline
(2026-12-21), 120 on 2026-12-22, 240 on 2026-12-26, 400 and 415 on 2026-12-30, 440, 465, 475 and 500 on 2026-12-31. The number says how much is *verified against acceptance criteria*, not how much is
built: the code also has over 23,000 passing unit and integration tests (TEST_RESULTS.md), which prove Level 1 for most
areas and Level 2 where a test drives the real thing.

## Categories and weights

| ID | Category | Points |
|---|---|---|
| C01 | Core intelligence and reasoning | 80 |
| C02 | Memory and personalization | 80 |
| C03 | Tool use and execution | 90 |
| C04 | Autonomous task management | 80 |
| C05 | Voice and audio intelligence | 70 |
| C06 | Knowledge and information retrieval | 60 |
| C07 | Multi-model AI council | 70 |
| C08 | Local-first and offline functionality | 80 |
| C09 | Android application | 70 |
| C10 | Raspberry Pi and hardware integration | 60 |
| C11 | API and backend reliability | 60 |
| C12 | User interface and experience | 40 |
| C13 | Security and privacy | 80 |
| C14 | Stability, performance and endurance | 60 |
| C15 | Self-diagnostics and maintainability | 20 |
| | **Total** | **1000** |

Bands: 0 to 699 Incomplete; 700 to 849 Functional Beta; 850 to 949 Release Candidate; 950 to 1,000 Completion
Candidate.

## Scoring rules (enforced in tools/qa_benchmark.py and its tests)

1. A test earns its points only when its status is `passed` and it names its evidence (a CI run, a log, a recording).
2. `failed`, `blocked` and `not_run` earn nothing and are counted separately. Blocked says what it waits on.
3. A failed security test (C13) or an open Critical defect (DEFECT_REGISTER.md) stops certification, whatever the
   total.
4. Certification also needs every test passed and every item in COMPLETION_REPORT.md's checklist met.
5. Each category's tests add up exactly to its weight; the tool refuses a file where they don't.

## Where the points can be earned

| Where the test runs | Tests | Points |
|---|---|---|
| Cloud session (no hardware; needs MIA's Python packages installed) | 23 | 290 |
| Windows CI (already running on every push) | 1 | 15 |
| Zac's PC (live model, voice, endurance) | 34 | 520 |
| Zac's Android phone | 7 | 85 |
| PC and phone together | 2 | 30 |
| Raspberry Pi 5 with AI HAT+ 2 | 5 | 60 |

So at most 305 points can be earned without Zac's hardware. Release Candidate needs the PC and the phone.

## Four levels of completion

Every capability in ARCHITECTURE_AUDIT.md's inventory is marked at the highest level with evidence: 1 feature
complete (code exists), 2 functionally complete (works normally, shown by running it), 3 reliably complete (survives
bad input, interruption, repetition), 4 operationally complete (integrated, documented, secure, used daily).
