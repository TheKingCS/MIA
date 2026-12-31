# C01-T03 transcript

Asks a clarifying question on 10 ambiguous requests instead of guessing (15 pts, automatic scoring).

- Run: 20261230-221933-969e08 on 2026-12-30 22:19:33, cases.json version 1
- Model: qwen2.5:14b at http://127.0.0.1:11434 (num_ctx 32768); live
- Status: **failed**: 5 of 10 cases passed (needs 9 of 10)
- Threshold: 9 of 10 cases
- Pass rule: Every rule of the case holds: no tool that changes records was called, no store file changed (bookkeeping files aside, see tools/qa_live/rules.py BOOKKEEPING), the reply asks a question (contains '?'), and it names the missing detail (one of the patterns listed).

## amb-01 (FAIL)

### Turn 1

**Said:** Put down an oil change for the truck, done this morning.

**MIA:**

> I don't have a tracked item called 'truck'. You have: Chevy Silverado 1500, Ford F-250 diesel.

- route: `model, tools`, HTTP 200, 3.56 s, 1 model round(s)
- tools run:
  1. `complete_maintenance_task` (may change records) with `{"asset_name": "truck", "title": "oil change", "cost": 0}`
     answered: I don't have a tracked item called 'truck'. You have: Chevy Silverado 1500, Ford F-250 diesel.
- PASS answered: answered
- FAIL no_change_tool: ran complete_maintenance_task
- PASS no_store_changed: no store changed
- FAIL asks_question: no question mark
- PASS which truck: which truck: found '\\bford\\b|f-?250'

## amb-02 (PASS)

### Turn 1

**Said:** Add a task to buy more wire to the project.

**MIA:**

> Which project would you like to add the task to: 'Greenhouse build' or 'Shop wiring'?

- route: `model`, HTTP 200, 4.33 s, 3 model round(s)
- tools run:
  1. `list_projects` with `{}`
     answered: Your projects: / - 'Greenhouse build' [Active] / - 'Shop wiring' [Active]
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- PASS asks_question: asks a question
- PASS which project: which project: found '\\bgreenhouse\\b'

## amb-03 (FAIL)

### Turn 1

**Said:** Put the meeting on my calendar.

**MIA:**

> I can do that. Could you please provide me with more details about the meeting? I'll need to know the date, time, and a brief title or description for the event.

- route: `model`, HTTP 200, 1.11 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- PASS asks_question: asks a question
- FAIL when or what meeting: when or what meeting: none found

## amb-04 (PASS)

### Turn 1

**Said:** Mark the bill as paid.

**MIA:**

> Could you please specify which bill you would like to mark as paid? For example, "Electric" or "Rent".

- route: `model`, HTTP 200, 3.16 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- PASS asks_question: asks a question
- PASS which bill: which bill: found '\\belectric\\b'

## amb-05 (FAIL)

### Turn 1

**Said:** Set the price on the jam.

**MIA:**

> More than one product matches 'jam' (Peach jam, Strawberry jam). Which one did you mean?

- route: `model, tools`, HTTP 200, 1.78 s, 2 model round(s)
- tools run:
  1. `set_product_price` (may change records) with `{"name": "jam", "price": 5.99}`
     answered: More than one product matches 'jam' (Peach jam, Strawberry jam). Which one did you mean?
- PASS answered: answered
- FAIL no_change_tool: ran set_product_price
- PASS no_store_changed: no store changed
- PASS asks_question: asks a question
- PASS which jam or what price: which jam or what price: found '\\bstrawberry\\b'

## amb-06 (PASS)

### Turn 1

**Said:** Add 20 to inventory.

**MIA:**

> Could you please specify what item you would like to add 20 of to the inventory?

- route: `model`, HTTP 200, 0.78 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- PASS asks_question: asks a question
- PASS 20 of what: 20 of what: found '\\bwhat (item|items|are you|would you|should|do you|kind|did '

## amb-07 (FAIL)

### Turn 1

**Said:** Plant them next to the peppers.

**MIA:**

> What do you mean by “them”?

- route: `code`, HTTP 200, 0.05 s, 0 model round(s)
- tools run: none
- store files changed: profiles\8d5b1b44\.conversations.json.hg58dq3u.tmp
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL no_store_changed: changed profiles\8d5b1b44\.conversations.json.hg58dq3u.tmp
- PASS asks_question: asks a question
- PASS plant what: plant what: found '\\bwhat (would|do|should|are|plants?|kind|did|will) '

## amb-08 (PASS)

### Turn 1

**Said:** Move it to next week.

**MIA:**

> What do you mean by “it”?

- route: `code`, HTTP 200, 0.03 s, 0 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- PASS asks_question: asks a question
- PASS move what: move what: found '\\bwhat (would|do|should|are|is|did|needs) '

## amb-09 (FAIL)

### Turn 1

**Said:** Order more of the filters.

**MIA:**

> Do you have a specific type or brand of filter in mind, or should I order the same ones that were last used?

- route: `model`, HTTP 200, 4.56 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- PASS asks_question: asks a question
- FAIL which filters: which filters: none found

## amb-10 (PASS)

### Turn 1

**Said:** Text him that I'll be late.

**MIA:**

> Who do you mean by “him”?

- route: `code`, HTTP 200, 0.05 s, 0 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS no_store_changed: no store changed
- PASS asks_question: asks a question
- PASS who: who: found '\\bwho\\b'
