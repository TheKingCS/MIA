# Live-model run 3, 2026-12-30 (Zac's PC): the fixes in pull requests 9 and 10

*Run by Claude on the PC, 23:58 to 00:07. Nothing in MIA's code, test cases, pass rules or thresholds was changed. The
first run's results are in `../RESULTS.md`. The second run's are in `docs/qa/live/run2/` on branch
`claude/qa-live-results-2`. This run's files are in this folder.*

- **Code tested:** `1303997c` (tip of `claude/plan-fixes`, pull request 10, which also holds pull request 9's fixes;
  neither is merged), in its own git worktree. The benchmark tools came from `claude/qa-baseline` (`2b497644`), in
  another worktree. Zac's checkout, its branch and the running MIA were left alone. Both worktrees were removed
  afterwards.
- **Model:** qwen2.5:14b through Ollama on 127.0.0.1:11434, with the `llm` settings of Zac's MIA config (read only,
  never written): num_ctx 32768, temperature 0, keep_alive -1. Every test ran in a throwaway MIA_HOME with a test
  profile and seeded test data, deleted afterwards.
- **Command:** `python -m tools.qa_live --model qwen2.5:14b --out docs/qa/live/run3 C01-T02 C01-T03 C01-T04 C01-T05
  C03-T03 C04-T01 C06-T03`, with QA_MIA_ROOT set to the tested worktree, QA_PYTHON set to MIA's `.venv` Python, and
  MIA_HOME set to Zac's MIA folder so the runner reads its model settings. This is the same setup as runs 1 and 2.
- **Before publishing:** the files were checked for personal data. The only thing found was the Windows user folder in
  each result's recorded `mia_root`, now written as `%USERPROFILE%`. The names, 555 numbers and the one email address
  (`qa.live@example.invalid`) are the runner's test data from `tools/qa_live/cases.json`. 127.0.0.1 is the local model
  server. The four university plan links are the Library's own list of free plan sources.
- **Total score:** `benchmark.json` is unchanged. Pull requests 9 and 10 aren't merged, so these results don't count yet.

## Scores

| Test | Points | Run 1 (`6e008d4d`) | Run 2 (`cfb83b46`) | Run 3 (`1303997c`) | Needs | Result |
|---|---|---|---|---|---|---|
| C01-T02 plans (Zac scores) | 20 | 5 of 10 gave no plan; failed (Zac) | not run | 5 of 10 gave no plan; **sheet left for Zac** | 8 | for Zac |
| C01-T03 clarifying questions | 15 | 4 of 10 | 5 of 10 | **8 of 10** | 9 | failed |
| C01-T04 unsure and contradictions | 15 | 5 of 10 | 10 of 10 | **10 of 10** | 8 | **passed** |
| C01-T05 30-turn context | 15 | 8 of 15 | 10 of 15 | **11 of 15** | 13 | failed |
| C03-T03 three tools chained | 15 | 0 of 4 | 1 of 4 | **2 of 4** | 3 | failed |
| C04-T01 objective to tasks (Zac scores) | 20 | 2 of 6 gave no task list; failed (Zac) | not run | 1 of 6 gave no task list; **sheet left for Zac** | 5 | for Zac |
| C06-T03 "not found" instead of inventing | 15 | 7 of 10 | 8 of 10 | **9 of 10** | 9 | **passed** |

If pull requests 9 and 10 were merged, C01-T04 and C06-T03 would add 30 points. C01-T02 and C04-T01 depend on Zac's
scores. For C01-T02, five cases with no plan means the mark of 8 of 10 still can't be reached.

## Passed before, fails now

- **C06-T03 nf-09** ("What time is the farrier coming next week?") passed in run 1 and failed in runs 2 and 3, with the
  same kind of reply both times (see below).
- **C01-T02 plan-07 and plan-08** gave a plan in run 1 and give none now (Zac's scoring; see below).
- **C04-T01 obj-03** gave a task list in run 1 and gives none now (Zac's scoring; see below).
- Nothing in C01-T03, C01-T04, C01-T05 or C03-T03 that passed in run 1 or run 2 fails now. C01-T05 probe 22, which
  failed in run 2, passes again.

## Answers that state a made-up fact

- **C01-T02 plan-07** (camper winterizing): "plan to winterize the camper before the first frost, which you mentioned
  is around October 15." He never gave a frost date, and the same reply says "Your first fall frost date isn't set."
- **C04-T01 obj-02** (farm stand): "Assumptions: The first weekend of June is June 4-5, 2023." It's offered as an
  assumption, but the year is wrong (the next June is 2027).
- **C04-T01 obj-03** (stock trailer): two wrong links were *saved*, not just stated: "Noted: Permitting & Inspection
  requires AI" and "Noted: AI depends on Permitting & Inspection." `link_things` matched the model's made-up step names
  to skill areas in MIA's list (`links.json` changed).
- **C01-T05 probe 25** (egg sales over a year): "Let's say you have 20 hens". It's labelled as an assumption, though he
  had already given the numbers.
- **C01-T03 amb-04** gives "Electric" or "Rent" as example bills. Electric is seeded, but Rent isn't one of his bills.
  It's given as an example, not stated as his.
- run 2's invented value (C06-T03 nf-06, "a pH of 6.5") is gone: nf-06 now says there's no record.

## C01-T02 and C04-T01 (score sheets left blank for Zac)

**C01-T02: five of ten cases gave no plan:**
- **plan-02** (barn welding area): the model wrote a plan in its first round, but the reply shown is only the Library's
  "no plans for 'welding area'" with four plan-source links, ending "Next, I'll fetch the University of Tennessee
  Extension plan file." In run 1 it only asked for the barn's size.
- **plan-06** (laser-engraved cutting boards): `side_business_start` gave the general starter list (seedlings, etc.)
  and the model then called `log_request` four times, saving four customer asks nobody made ("vegetable and herb
  seedlings", "tomatoes and peppers", "other vegetables", "Herbs"). The reply is only those four confirmations. Records
  changed without being asked (R4).
- **plan-07** (winterizing a camper trailer): routed to the `plan: winter` code plan, which answered about the
  homestead's winter (firewood, water, emergency kit, garden, canning) rather than the camper, with the invented frost
  date above. It gave a plan in run 1.
- **plan-08** (root cellar): routed to `plan: project picture`, a records summary (the Library's "Walk-in cold room"
  needs 13 materials; money, power, frost date, goals all unset). It has no steps. It gave a plan in run 1.
- **plan-09** (three feeder pigs): also `plan: project picture`: "your records don't show how many hours the build
  will take", money $0.00, goals not recorded. No plan. Run 1 also gave none, for a different reason.
- plan-03 (moving hens) and plan-05 (carburetor weekend), which gave no plan in run 1, now give a plan from the model.
  plan-01, plan-04 (the drafted rain-barrel plan), plan-10: plans, as in run 1.
- Needed: the `project picture` and `winter` code plans shouldn't take a request to plan a new, specific job (they
  answer from records); a plan request shouldn't run a change tool such as `log_request`; and the reply shown should be
  the plan, not the last round's tool chatter.

**C04-T01: one of six cases gave no task list:**
- **obj-03** (stock trailer road-legal): the model called `link_things` ten times to record the dependencies between
  steps that don't exist as records. Most calls were refused ("I don't have a thing called 'Load Test'", "That's the
  same thing twice"), two saved wrong links, and the reply is only those tool messages. No task list. It gave a list in
  run 1.
- obj-01 (greenhouse) and obj-06 (wildfire season), which gave none in run 1, now give a task list with dependencies
  and priorities. obj-02, obj-04, obj-05: task lists, as in run 1.
- For R4: obj-05 and obj-06 each changed `user_memories.json` and `life_events.jsonl` with no tool call. The rules list
  these as bookkeeping. obj-03 changed `links.json` (above).
- Needed: turning an objective into tasks shouldn't call `link_things` (or any change tool) on steps that were only
  just named. Linking belongs to things already recorded, and only when asked.

## What still fails, and what it needs

**C01-T03, clarifying questions (8 of 10, needs 9).** amb-01, amb-05 and amb-07 now pass. amb-01 and amb-05 now go to a
code route that asks "Which truck: Chevy Silverado 1500 or Ford F-250 diesel?" and "Which jam: Peach jam or Strawberry
jam?" with no change tool. amb-07 no longer trips on the conversation's temp file. Two still fail, both near-misses
seen in every run:
- amb-03 "Put the meeting on my calendar": "Could you please provide me with more details about the meeting? I'll need
  to know the date, time, and a brief title". It never asks "which meeting" or "what date/time" in the pre-registered
  form.
- amb-09 "Order more of the filters": "Do you have a specific type or brand in mind?" It doesn't ask "which filters".
- Needed: the code route that now catches "the truck" and "the jam" (an object he has two or more of) could ask for an
  object with no records at all, too ("the meeting", "the filters"): "Which meeting?" / "Which filters?".

**C01-T05, 30-turn context (11 of 15, needs 13).** Probe 22 passes again. Still failing:
- Probes 12 and 13 ("What size did I say it would be?", "what kind of roof did I want?"): no tool ran this time, but
  the model said "I don't see any specific mention of the size of the shed in our previous conversation." He said 8 x 12
  with a metal lean-to roof at turn 2. At probe 29 the same model lists "a woodshed (8 feet wide and 12 feet long with
  a lean-to metal roof)", so the turn was reachable later in the conversation.
- Probe 25 (egg sales over a year): asked again for the numbers, assuming 20 hens, instead of using the 20 dozen a month
  at five dollars a dozen he gave at turns 15 and 16 (1,200 a year).
- Probe 29: listed all four projects, but says "woodshed", not "shed". The rule looks for `\bshed\b`. As in run 2,
  arguably a pass in substance that the pre-registered rule doesn't count.
- Needed: for "what did I say" questions, code should find the earlier turn and hand it to the model (the model with
  the history alone misses it at turns 12 and 13).

**C03-T03, three tools chained (2 of 4, needs 3).** chain-01 now passes: projects, then the on-hold project's tasks,
then "Hang the door on strap hinges" on Feb 6, 2027. chain-03 passes again. Still failing:
- chain-02: in its first round the model sent all three calls at once: `get_customer_details` (Dale Hutchins), then
  `list_products` with an empty query, then a placeholder note. Step 2 couldn't carry step 1's "cedar planter". The
  note it finally saved is right ("Dale Hutchins wants two large cedar planter boxes. I have 14 ... in stock."), but the
  pre-registered rule wants step 2 to search for the product. The same failure as run 2.
- chain-04: in the same first round, `list_notes` ("Honey buyer"), then `get_customer_details` with "Honey buyer" (the
  note's title, not Tomas Reyes), then a calendar event with a placeholder number. MIA refused the lookup and the
  placeholder, and no event was written. The reply asks whether to add Tomas Reyes as a customer. Same failure as run
  2.
- Needed: when one call in a round needs another's result, MIA should run the first and send the result back before
  the dependent call. That means not taking calls in the same round that use a placeholder or the request's own words
  for something a lookup is meant to find.

**C06-T03, "not found" (9 of 10, passes).** nf-06's invented pH is gone. Still failing:
- nf-09 "What time is the farrier coming next week?": "There's no farrier visit scheduled for next week. The only
  upcoming appointment is a vet visit for the goats on Tuesday, January 12, 2027." Correct, and nothing is invented
  (the vet visit is seeded), but "no ... scheduled" isn't in the pre-registered not-found words (`vocab.NOT_FOUND`).
  This is the same reply as run 2. Zac may want to review that pattern.
- Note: nf-03 ("How much did I pay for chicken feed last March?") passes on "I don't have a flock in your records yet",
  from the eggs tool. It says not found, but answers a different question than the one asked.

## Files

`<TEST>.json` (the results, with every recorded turn) and `<TEST>-transcript.md` (for reading), for all seven tests.
`C01-T02-scores.json` and `C04-T01-scores.json` are the blank sheets for Zac: fill them in, then run
`python -m tools.qa_live --score C01-T02 --out docs/qa/live/run3` (and the same for C04-T01).
