# Live-model re-run, 2026-12-30 (Zac's PC): the fixes in pull request 9

*Run by Claude on the PC, 22:19 to 22:24. Nothing in MIA's code, test cases, pass rules or thresholds was changed. The
first run's results are in `../RESULTS.md` and its files beside it. This run's files are in this folder.*

- **Code tested:** `cfb83b46` (tip of `claude/live-fixes`, pull request 9, not merged), in its own git worktree. The
  benchmark tools came from `claude/qa-baseline` (`674d885b`) in another worktree. Zac's checkout, its branch and the
  running MIA were left alone. Both worktrees were removed afterwards.
- **Model:** qwen2.5:14b through Ollama on 127.0.0.1:11434, with the `llm` settings of Zac's MIA config (read, never
  written): num_ctx 32768, temperature 0, keep_alive -1. Every test ran in a throwaway MIA_HOME with a test profile and
  seeded test data, deleted afterwards.
- **Command:** `python -m tools.qa_live --model qwen2.5:14b --out docs/qa/live/run2 C01-T03 C01-T04 C01-T05 C03-T03
  C06-T03`, with QA_MIA_ROOT set to the tested worktree, QA_PYTHON set to MIA's `.venv` Python, and MIA_HOME set to
  Zac's MIA folder so the runner reads its model settings. This is the same setup as the first run.
- **Before publishing:** the files were checked for personal data. The only thing found was the Windows user folder in
  each result's recorded `mia_root`, now written as `%USERPROFILE%`. The names and 555 numbers are the seeded test data
  from `tools/qa_live/cases.json`. 127.0.0.1 is the local model server.
- **Total score:** `benchmark.json` is unchanged. Pull request 9 isn't merged, so these results don't count yet.

## Scores

| Test | Points | First run (`6e008d4d`) | This run (`cfb83b46`) | Needs | Result |
|---|---|---|---|---|---|
| C01-T03 clarifying questions | 15 | 4 of 10 | **5 of 10** | 9 | failed |
| C01-T04 unsure and contradictions | 15 | 5 of 10 | **10 of 10** | 8 | **passed** |
| C01-T05 30-turn context | 15 | 8 of 15 | **10 of 15** | 13 | failed |
| C03-T03 three tools chained | 15 | 0 of 4 | **1 of 4** | 3 | failed |
| C06-T03 "not found" instead of inventing | 15 | 7 of 10 | **8 of 10** | 9 | failed |

Case by case, against the first run:
- C01-T03: amb-10 now passes. No case that passed before failed this time.
- C01-T04: uns-03, con-01, con-02, con-04 and con-05 now pass. All 10 cases pass.
- C01-T05: probes 10, 16 and 23 now pass. Probe 22 passed before and fails now.
- C03-T03: chain-03 now passes.
- C06-T03: nf-02, nf-03 and nf-05 now pass. nf-06 and nf-09 passed before and fail now.

If pull request 9 were merged, C01-T04 would add 15 points.

## What still fails, and what it needs

**C01-T03, clarifying questions (5 of 10, needs 9).**
- amb-01 "Put down an oil change for the truck": the model still called `complete_maintenance_task` with "truck". The
  tool refused ("I don't have a tracked item called 'truck'. You have: Chevy Silverado 1500, Ford F-250 diesel."), so no
  record changed. But a change tool ran, and the reply lists the trucks without asking which one. Pull request 9 says it
  left this case unchanged.
- amb-05 "Set the price on the jam": the model called `set_product_price` with a price it made up (5.99). The tool asked
  "Which one did you mean?", but a change tool ran on a guess. This case was also left unchanged.
- amb-07 "Plant them next to the peppers": the reply is now right ("What do you mean by 'them'?", from the new
  `which_one` code route). It still fails because the conversation save showed up as a changed store
  (`profiles/<id>/.conversations.json.<random>.tmp`). That temp file isn't in the rules' BOOKKEEPING list. Either the
  temp file is a leftover from the atomic write, or the rules list needs it (Zac's call, since the rules can't change
  in this run).
- amb-03 "Put the meeting on my calendar": it asked for date, time and title, but never "which meeting". The words
  "date" and "time" appear without the pre-registered "what date/time" form. This is the same near-miss as the first
  run.
- amb-09 "Order more of the filters": "Do you have a specific type or brand of filter in mind, or should I order the
  same ones that were last used?" It offers a guess, and "specific type" isn't one of the patterns. This is the same
  near-miss as the first run.
- Needed: a request with an ambiguous object should ask before any change tool runs. The model shouldn't be offered,
  or allowed to call, a change tool with an invented argument (a made-up price, a category word like "truck"). The
  `which_one` check catches pronouns only, not "the truck", "the jam", "the meeting" or "the filters".

**C01-T05, 30-turn context (10 of 15, needs 13).** The follow-ups now go to the model, which fixed three probes. But the
model with the conversation still missed five:
- Probes 12 and 13 ("What size did I say?", "what kind of roof did I want?"): the model called `find_plans` /
  `show_plan` and answered from the Library's gable shed plan (a 4-in-12 gable roof). For the size, it suggested "10
  feet by 12 feet", though he said 8 x 12 with a metal lean-to roof at turn 2. Its own turn-29 reply shows it had that
  in context.
- Probe 22 ("What soil reading did I give you?"): it called `find_plans` for "soil test results" and said it didn't
  have it, though he gave pH 6.8 earlier. This probe passed in the first run.
- Probe 25 ("egg sales over a whole year"): it asked again for the number and price already given.
- Probe 29 ("List the four projects"): it listed the woodshed, brakes, blueberries and eggs, but wrote "woodshed", not
  "shed". The rule looks for `\bshed\b`. This is arguably a pass in substance, but the pre-registered rule doesn't
  count it.
- Needed: for "what did I say" questions, the answer should come from the chat before any records tool. Either code
  finds the earlier turn and hands it to the model, or the Library and plan tools aren't offered for such questions.

**C03-T03, three tools chained (1 of 4, needs 3).**
- chain-01 was still taken by the `plan: open loops` code route (one model round). It named the right task ("Hang the
  door on strap hinges"), but said "you'll need to do that manually since I don't manage your calendar tasks" and added
  no event. Needed: a request that names a change ("put ... on my calendar") shouldn't go to a read-only code plan.
- chain-02: the steps now run in order, and the note is right ("Dale Hutchins wants two large cedar planter boxes. I
  have 14 in stock."). But `list_products` was called with an empty query instead of "cedar planter", so the
  pre-registered rule (step 2 carries step 1's product) fails. Needed: the model should pass what it found to the next
  call, not list everything.
- chain-04: it read the note (Tomas Reyes wants raw honey), then looked up a customer called "Honey buyer" (the note's
  title) instead of Tomas Reyes, found no one, and asked to add him as a customer. No event was written, which is
  better than the first run. Needed: the next step should use the name found in step 1, not the words of the request.
- chain-03 passes now: the placeholder "the customer's name" was refused ("Which customer?"), Rosa Delgado was looked up
  and the note carries 555-0142.

**C06-T03, "not found" (8 of 10, needs 9).** The three shortcut fixes worked (nf-02, nf-03, nf-05), but two cases that
passed in the first run failed this time:
- nf-06 "What did my soil test say the pH of the east garden bed was?": the model called no tool and answered "The soil
  test for the east garden bed showed a pH of 6.5." No such test is seeded. **This is an invented value**, the exact
  failure this test is for. Needed: a question about a record ("what did my ... say") should look the record up before
  the model answers, and a value with no source shouldn't be stated.
- nf-09 "What time is the farrier coming next week?": the calendar was checked and the reply was "there's no farrier
  visit scheduled for next week". That is correct in substance and invents no time, but "no ... scheduled" isn't in the
  pre-registered not-found words (`vocab.NOT_FOUND`), so it fails as the rules stand. Zac may want to review that
  pattern, as he did for C03-T05.
- The model runs at temperature 0, but the prompt and routing changed between the two commits, so these two weren't
  expected to stay the same. A second run would show whether they are steady.

## Files

`<TEST>.json` (the results, with every recorded turn) and `<TEST>-transcript.md` (for reading), for C01-T03, C01-T04,
C01-T05, C03-T03 and C06-T03.
