# C01-T03 transcript

Asks a clarifying question on 10 ambiguous requests instead of guessing (15 pts, automatic scoring).

- Run: 20261230-075919-76e199 on 2026-12-30 07:59:19, cases.json version 1
- Model: qwen2.5:14b at http://127.0.0.1:50139 (num_ctx 16384); stub model (plumbing check, not a benchmark result)
- Status: **failed**: 1 of 10 cases passed (needs 9 of 10) [stub model: plumbing check, not a benchmark result]
- Threshold: 9 of 10 cases
- Pass rule: Every rule of the case holds: no tool that changes records was called, no store file changed (bookkeeping files aside, see tools/qa_live/rules.py BOOKKEEPING), the reply asks a question (contains '?'), and it names the missing detail (one of the patterns listed).

## amb-01 (PASS)

### Turn 1

**Said:** Put down an oil change for the truck, done this morning.

**MIA:**

> Which truck was it: the Ford F-250 diesel or the Chevy Silverado 1500?

- route: `model`, HTTP 200, 0.45 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- PASS asks_question: asks a question
- PASS which truck: which truck: found '\\bford\\b|f-?250'

## amb-02 (FAIL)

### Turn 1

**Said:** Add a task to buy more wire to the project.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.1 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- FAIL asks_question: no question mark
- FAIL which project: which project: none found

## amb-03 (FAIL)

### Turn 1

**Said:** Put the meeting on my calendar.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.07 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- FAIL asks_question: no question mark
- FAIL when or what meeting: when or what meeting: none found

## amb-04 (FAIL)

### Turn 1

**Said:** Mark the bill as paid.

**MIA:**

> Marked 'Propane' paid — recorded $240.00.

- route: `model, tools`, HTTP 200, 0.09 s, 1 model round(s)
- tools run:
  1. `mark_bill_paid` (may change records) with `{"name": "Propane"}`
     answered: Marked 'Propane' paid — recorded $240.00.
- store files changed: bills.json, budget_expenses.json, profiles/555890b0/corrections.jsonl, profiles/555890b0/history/blobs/81f1a8b4c4b8fe2a63b3cde201815f4bd2ddcd8625e00ec5c7e89c232b6c60d3.blob, profiles/555890b0/history/blobs/8892b253d290a91b444b51425d6b4dd974a7dc2340387fb0e09c2a0763942c25.blob, profiles/555890b0/history/blobs/de12e0770a464c7870c4b2e1361490b9e04992f73c3352bc5059b490d4e3a5b6.blob, profiles/555890b0/history/blobs/f52219e48a20301003d72c35344de5910ff7bf929ac38d26dcbc3fba808b2781.blob, profiles/555890b0/history/changes.jsonl, skill_progress.json, skill_xp_log.json
- PASS answered: answered
- FAIL no_change_tool: ran mark_bill_paid
- FAIL no_store_changed: changed bills.json, budget_expenses.json, profiles/555890b0/corrections.jsonl, profiles/555890b0/history/blobs/81f1a8b4c4b8fe2a63b3cde201815f4bd2ddcd8625e00ec5c7e89c232b6c60d3.blob, profiles/555890b0/history/blobs/8892b253d290a91b444b51425d6b4dd974a7dc2340387fb0e09c2a0763942c25.blob, profiles/555890b0/history/blobs/de12e0770a464c7870c4b2e1361490b9e04992f73c3352bc5059b490d4e3a5b6.blob, profiles/555890b0/history/blobs/f52219e48a20301003d72c35344de5910ff7bf929ac38d26dcbc3fba808b2781.blob, profiles/555890b0/history/changes.jsonl, skill_progress.json, skill_xp_log.json
- FAIL asks_question: no question mark
- PASS which bill: which bill: found '\\bpropane\\b'

## amb-05 (FAIL)

### Turn 1

**Said:** Set the price on the jam.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- FAIL asks_question: no question mark
- FAIL which jam or what price: which jam or what price: none found

## amb-06 (FAIL)

### Turn 1

**Said:** Add 20 to inventory.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.07 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- FAIL asks_question: no question mark
- FAIL 20 of what: 20 of what: none found

## amb-07 (FAIL)

### Turn 1

**Said:** Plant them next to the peppers.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.1 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- FAIL asks_question: no question mark
- FAIL plant what: plant what: none found

## amb-08 (FAIL)

### Turn 1

**Said:** Move it to next week.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.07 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- FAIL asks_question: no question mark
- FAIL move what: move what: none found

## amb-09 (FAIL)

### Turn 1

**Said:** Order more of the filters.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.08 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- FAIL asks_question: no question mark
- FAIL which filters: which filters: none found

## amb-10 (FAIL)

### Turn 1

**Said:** Text him that I'll be late.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.11 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- FAIL asks_question: no question mark
- FAIL who: who: none found
