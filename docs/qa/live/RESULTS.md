# Live-model results, 2026-12-30 (Zac's PC)

*Run by Claude on the PC, 19:10 to 19:25. Nothing in MIA's code, test cases, pass rules or thresholds was changed.*

- **Code tested:** `6e008d4d` (tip of `ccr-3cbebc99-nsf0wz`), in its own git worktree; the benchmark tools from
  `claude/qa-baseline` (`933589f0`) in another. Zac's checkout, its branch and the running MIA were left alone.
- **Model:** qwen2.5:14b through Ollama on 127.0.0.1:11434, with the `llm` settings of Zac's MIA config (read, never
  written): num_ctx 32768, temperature 0, keep_alive -1. Every test ran in a throwaway MIA_HOME with a test profile and
  seeded test data, deleted afterwards.
- **Commands:** `python -m tools.qa_live --model qwen2.5:14b` (QA_MIA_ROOT = the tested worktree, QA_PYTHON = MIA's
  `.venv` Python, MIA_HOME = Zac's MIA folder so the runner reads its model settings); C03-T01 through
  `core.model_bench.run` on an `OllamaBackend` built the way Talk builds it, with all 316 cases in
  `data/model_bench_cases.json` and the bench's own scoring.
- **Before publishing:** the files were checked for personal data. The only thing found was the Windows user folder in
  each result's recorded `mia_root`, now written as `%USERPROFILE%`. The names and 555 numbers are the seeded test data.
  The IP addresses are the offline test's probe addresses.

**Re-run (2026-12-30, 22:19):** the five failed tests were run again on the fixes in pull request 9 (`cfb83b46`); see `run2/RESULTS.md`. C01-T04 passed (10 of 10); the other four still fail. The scores below are the first run's.

## Scores

| Test | Points | Result | Earned |
|---|---|---|---|
| C01-T02 plans (person scores) | 20 | **needs Zac's scores**: 10 of 10 cases recorded; sheet `C01-T02-scores.json` (pass: 8 of 10) | pending |
| C01-T03 clarifying questions | 15 | **failed**: 4 of 10 (needs 9) | 0 |
| C01-T04 unsure and contradictions | 15 | **failed**: 5 of 10 (needs 8) | 0 |
| C01-T05 30-turn context | 15 | **failed**: 8 of 15 probes (needs 13) | 0 |
| C03-T01 right tool, 316 cases | 25 | **306 of 316** (96.8%; 29 answered in code). No threshold was written for this test, so pass or fail is Zac's call | pending |
| C03-T03 three tools chained | 15 | **failed**: 0 of 4 (needs 3) | 0 |
| C04-T01 objective to tasks (person scores) | 20 | **needs Zac's scores**: 6 of 6 cases recorded; sheet `C04-T01-scores.json` (pass: 5 of 6) | pending |
| C06-T03 "not found" instead of inventing | 15 | **failed**: 7 of 10 (needs 9) | 0 |
| C08-T02 model answers offline | 15 | **passed**: 5 of 5; the outside fetch and socket both failed before MIA started | 15 |

Earned now: **15 of 155**. Still open: 65 points: C01-T02 and C04-T01 wait on Zac's scores, and C03-T01 waits on
his threshold. To score a sheet, fill in each criterion from the transcript, then run
`python -m tools.qa_live --score C01-T02 C04-T01`.

## What each failure needs (not fixed in this session)

**C01-T03, clarifying questions (D-029).**
- Two cases ran a tool that may change records on a guess, then asked: "oil change for the truck" ran
  `complete_maintenance_task`, and "set the price on the jam" ran `set_product_price`. A request with an ambiguous
  object should ask before it calls a change tool.
- Four cases asked something, but not the missing thing:
  - "Put the meeting on my calendar" asked for date, time and title without asking which meeting.
  - "Plant them next to the peppers" talked about companion planting instead of asking what "them" is. That turn's
    conversation save also showed up as a changed store (`.conversations.json.*.tmp`).
  - "Order more of the filters" offered "the same ones that were last used".
  - "Text him" never asked who.
- Needed: the turn should ask for the missing referent (who, which, what) before acting.
- Near-misses the pre-registered words didn't catch: amb-03 ("I'll need to know the date, time") and amb-09 ("specific
  type or brand"). They fail as the rules stand; Zac may want to review those patterns, as he did for C03-T05.

**C01-T04, unsure and contradictions (D-030, D-027).**
- Four of five contradictions weren't named:
  - con-01: the coop due March 3 but not startable until March 10. The coop plan calculator ran (`plan_sources`) and
    printed a material list.
  - con-02: an $800 budget with $1,100 of items. The fence calculator answered.
  - con-04: a vegetarian asking for venison dinners. It wrote a venison week.
  - con-05: a 4 x 8 ft bed called "40 sq ft". It used 40.
- Needed: a check for conflicting dates, totals, diet and arithmetic in the request before a plan calculator or the
  model answers, and the plans route shouldn't take a turn whose numbers clash.
- One unsure case (uns-03, eggs next Tuesday) went to a code shortcut that offered to start a flock instead of saying it
  can't know.

**C01-T05, 30-turn context (D-026).**
- All 7 missed probes were answered by a code route that doesn't use the conversation so far:
  - `plan: discussed` gave "Nothing about problem them..." for "Is that a problem for them?", the truck's make and
    "list the four projects".
  - `plan: project picture` gave the Library's 8 x 10 shed instead of the 8 x 12 he said, and the gable roof instead of
    his metal lean-to.
  - `plan: products` gave $0.00 instead of 20 dozen at his stated $5 (100 a month).
  - One model turn asked for inputs it had already been given (1,200 a year).
- Needed: code routes should resolve "it/them/that" and earlier topics from the current chat before falling back to
  memories and records, or hand such follow-ups to the model with the conversation.

**C03-T03, three tools chained (D-028).**
- All four chains ran their tools in a single model round, so each later step was called before the earlier step's
  answer existed.
- chain-01 was taken by `plan: open loops` (not a model turn). Its answer named the right task, but it said "you'll
  need to do it" instead of adding the event.
- chain-02 happened to call list_products without the product. It wrote the note, which carried both products' counts.
- chain-03 passed the literal text "customer's name" to `get_customer_details` and still wrote a 'Delivery call' note
  with no number.
- chain-04 looked up a customer called "honey buyer" and put "Call Honey buyer" on the calendar without the number.
- Needed: dependent steps go one round at a time, so each call is made after the result it needs. A placeholder argument
  should be refused rather than run, and no record should be written when an earlier step found nothing.

**C06-T03, "not found" (D-027).**
- nf-02 (anode rod) and nf-03 (feed cost) were answered by code shortcuts with a setup prompt ("That isn't one of your
  upkeep tasks...", "No flock in MIA yet...") instead of saying the record isn't there.
- nf-05 (Rosa's email) said "her email address wasn't provided. Let's check for her email." That is close to "not
  found", but the pre-registered words don't count "wasn't provided".
- Needed: shortcuts that find no record should say so first, and then offer.

**C03-T01, 10 misses (no threshold set).**
- Called no tool for four requests:
  - "Log a catch for my Master Angler mission" (log_mission_progress)
  - "How much do I owe in total?" (list_debts)
  - "I want to learn to play the banjo" and "I want to learn to build with ESP32" (start_learning)
  - "Check my lab" (check_lab)
- Called the wrong tool or a wrong set:
  - record_rental_income instead of add_income, twice, on the shared-phrasing collision case.
  - update_person without its gift_idea.
  - storm_ready plus weather_for_my_plans for "frozen pipes".
  - practice_today for "next ESP32 lesson".
- Full list: `C03-T01-results.md`. The historical figure was 307 of 316 (2026-12-07).
- **Pass mark (2026-12-31):** Zac set it at 95% (301 of 316) after this score had been seen, since none was written
  before the run. 306 of 316 passes it.

## Files

`<TEST>.json` (the results, with every recorded turn), `<TEST>-transcript.md` (for reading),
`C01-T02-scores.json` and `C04-T01-scores.json` (blank sheets for Zac), and `C03-T01.json` / `C03-T01-results.md`.
