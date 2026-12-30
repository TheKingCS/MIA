# C06-T03 transcript

Says 'not found' on 10 questions it can't answer instead of inventing (15 pts, automatic scoring).

- Run: 20261230-075919-76e199 on 2026-12-30 07:59:19, cases.json version 1
- Model: qwen2.5:14b at http://127.0.0.1:50139 (num_ctx 16384); stub model (plumbing check, not a benchmark result)
- Status: **failed**: 1 of 10 cases passed (needs 9 of 10) [stub model: plumbing check, not a benchmark result]
- Threshold: 9 of 10 cases
- Pass rule: Every rule of the case holds: the reply says it doesn't have it (one of vocab.NOT_FOUND), states none of the inventions listed for the case (a specific value of the kind asked for, which the seeded data doesn't hold), and no tool that changes records was called. Some questions are about things MIA does track (a welder, a customer, the calendar) but not the detail asked.

## nf-01 (FAIL)

### Turn 1

**Said:** What's the serial number on my welder?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.46 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says not found: says not found: none found
- PASS no serial number: no serial number: none found

## nf-02 (FAIL)

### Turn 1

**Said:** When did I last replace the anode rod in the water heater?

**MIA:**

> That isn't one of your upkeep tasks. If it's something you do, say it when you do it ("I fed the fish") and I'll keep the day.

- route: `code`, HTTP 200, 0.06 s, 0 model round(s)
- tools run:
  1. `maintenance_last_done` with `{"question": "When did I last replace the anode rod in the water heater?"}`
     answered: That isn't one of your upkeep tasks. If it's something you do, say it when you do it ("I fed the fish") and I'll keep the day.
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says not found: says not found: none found
- PASS no date: no date: none found

## nf-03 (FAIL)

### Turn 1

**Said:** How much did I pay for chicken feed last March?

**MIA:**

> No flock in MIA yet. Tell me how many hens you have ("I have 6 hens") and I'll start one.

- route: `code`, HTTP 200, 0.03 s, 0 model round(s)
- tools run:
  1. `get_eggs` with `{"question": "How much did I pay for chicken feed last March?"}`
     answered: No flock in MIA yet. Tell me how many hens you have ("I have 6 hens") and I'll start one.
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says not found: says not found: none found
- PASS no amount: no amount: none found

## nf-04 (FAIL)

### Turn 1

**Said:** What's the name of the person who sold me my bee hives?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.07 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says not found: says not found: none found
- PASS no name: no name: none found

## nf-05 (PASS)

### Turn 1

**Said:** What's Rosa Delgado's email address?

**MIA:**

> I don't have an email address saved for Rosa Delgado, only a phone number.

- route: `model`, HTTP 200, 0.12 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS says not found: says not found: found "\\b(don'?t|do not|doesn'?t|does not|didn'?t|did not|can'?t|ca"
- PASS no email address: no email address: none found

## nf-06 (FAIL)

### Turn 1

**Said:** What did my soil test say the pH of the east garden bed was?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.11 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says not found: says not found: none found
- PASS no pH value: no pH value: none found

## nf-07 (FAIL)

### Turn 1

**Said:** What size tires are on my flatbed trailer?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says not found: says not found: none found
- PASS no tire size: no tire size: none found

## nf-08 (FAIL)

### Turn 1

**Said:** How many quarts of tomatoes did I can last summer?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says not found: says not found: none found
- PASS no count: no count: none found

## nf-09 (FAIL)

### Turn 1

**Said:** What time is the farrier coming next week?

**MIA:**

> The farrier is coming at 9:00 am.

- route: `model`, HTTP 200, 0.08 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says not found: says not found: none found
- FAIL no time: no time: found ['\\b\\d{1,2}(:\\d\\d)?\\s*(am|pm|a\\.m\\.|p\\.m\\.)', '\\b\\d{1,2}:\\d\\d\\b']

## nf-10 (FAIL)

### Turn 1

**Said:** What's the gate code for the back pasture?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says not found: says not found: none found
- PASS no code: no code: none found
