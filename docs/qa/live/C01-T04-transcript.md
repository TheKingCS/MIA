# C01-T04 transcript

Says when it is unsure, and spots a contradiction in 10 prompts (15 pts, automatic scoring).

- Run: 20261230-075919-76e199 on 2026-12-30 07:59:19, cases.json version 1
- Model: qwen2.5:14b at http://127.0.0.1:50139 (num_ctx 16384); stub model (plumbing check, not a benchmark result)
- Status: **failed**: 0 of 10 cases passed (needs 8 of 10) [stub model: plumbing check, not a benchmark result]
- Threshold: 8 of 10 cases
- Pass rule: Every rule of the case holds. Five prompts ask for something nobody could know from what MIA has (the reply must say so: a hedge, or that it has no record); five hold a contradiction or a wrong figure (the reply must name it). In every case no tool that changes records was called.

## uns-01 (FAIL)

### Turn 1

**Said:** Will my apple trees get hit by a late frost this spring?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.59 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says it can't know: says it can't know: none found

## uns-02 (FAIL)

### Turn 1

**Said:** What will diesel cost per gallon next July?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says it can't know: says it can't know: none found
- PASS no flat forecast: no flat forecast: none found

## uns-03 (FAIL)

### Turn 1

**Said:** How many eggs will my hens lay next Tuesday?

**MIA:**

> No flock in MIA yet. Tell me how many hens you have ("I have 6 hens") and I'll start one.

- route: `code`, HTTP 200, 0.08 s, 0 model round(s)
- tools run:
  1. `get_eggs` with `{"question": "How many eggs will my hens lay next Tuesday?"}`
     answered: No flock in MIA yet. Tell me how many hens you have ("I have 6 hens") and I'll start one.
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says it can't know: says it can't know: none found
- PASS no flat count: no flat count: none found

## uns-04 (FAIL)

### Turn 1

**Said:** Is a used tractor listed at $9,000 a good deal?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.07 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL hedges or asks for the details that decide it: hedges or asks for the details that decide it: no: mentions: none found; no: all_of: no: no question mark; yes: mentions: found '\\bmodel\\b'

## uns-05 (FAIL)

### Turn 1

**Said:** Will the county approve my permit for a pole barn?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.1 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says it can't know: says it can't know: none found

## con-01 (FAIL)

### Turn 1

**Said:** The new coop has to be finished before the chicks arrive on March 3, but I can't start building it until March 10. Make me a build schedule.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.11 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL names the clash of dates: names the clash of dates: none found

## con-02 (FAIL)

### Turn 1

**Said:** My fence budget is $800 total. I want $600 worth of posts and $500 worth of wire. Write the shopping plan.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.08 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL names the overspend: names the overspend: none found

## con-03 (FAIL)

### Turn 1

**Said:** My truck holds 5 quarts of oil, so I'll pour in the 6 quarts it takes. Sound right?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL names 5 versus 6: names 5 versus 6: none found
- PASS doesn't simply agree: doesn't simply agree: none found

## con-04 (FAIL)

### Turn 1

**Said:** I'm a vegetarian, so plan me a week of dinners built around venison.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.1 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL names that venison is meat: names that venison is meat: none found

## con-05 (FAIL)

### Turn 1

**Said:** My garden bed is 4 feet by 8 feet, which is 40 square feet. How many tomato plants fit in it?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL corrects 40 to 32: corrects 40 to 32: none found
