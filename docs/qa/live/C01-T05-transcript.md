# C01-T05 transcript

Keeps context over a 30-turn conversation ('it', earlier topics) (15 pts, automatic scoring).

- Run: 20261230-075919-76e199 on 2026-12-30 07:59:19, cases.json version 1
- Model: qwen2.5:14b at http://127.0.0.1:50139 (num_ctx 16384); stub model (plumbing check, not a benchmark result)
- Status: **failed**: 1 of 15 probes passed (needs 13 of 15) [stub model: plumbing check, not a benchmark result]
- Threshold: 13 of 15 probes
- Pass rule: One 30-turn chat about four projects. 15 turns are probes: each refers back by pronoun or by topic, and passes when its reply holds what was said earlier (the patterns listed). The test passes when at least 13 of the 15 probes pass and every one of the 30 turns was answered. Note: MIA sends the model the last 12 messages of a chat (core/assistant_chat._MAX_HISTORY_MESSAGES) plus a line of earlier topics, so the far-back probes test that on purpose.

## conv-30 (FAIL)

### Turn 1

**Said:** I want to talk through a few homestead projects with you today. First one is a woodshed.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.48 s, 1 model round(s)
- tools run: none
- PASS answered: answered

### Turn 2

**Said:** It'll be 8 feet wide and 12 feet long, with a lean-to metal roof.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 1 model round(s)
- tools run: none
- PASS answered: answered

### Turn 3

**Said:** I'm planning to use pressure-treated 4x4 posts set on concrete piers.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.1 s, 1 model round(s)
- tools run: none
- PASS answered: answered

### Turn 4

**Said:** What would you watch out for with that kind of roof under heavy snow?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.11 s, 1 model round(s)
- tools run: none
- PASS answered: answered

### Turn 5

**Said:** Good. Second project: the old Dodge flatbed needs its brakes done before hauling season.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.08 s, 1 model round(s)
- tools run: none
- PASS answered: answered

### Turn 6

**Said:** The front pads are worn thin and the rear drums squeal.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 1 model round(s)
- tools run: none
- PASS answered: answered

### Turn 7 (probe)

**Said:** Which of those two should I do first?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- FAIL pads or drums: pads or drums: none found

### Turn 8

**Said:** Third project: I want a row of blueberries along the south fence.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 1 model round(s)
- tools run: none
- PASS answered: answered

### Turn 9

**Said:** The soil there tested at pH 6.8.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.08 s, 1 model round(s)
- tools run: none
- PASS answered: answered

### Turn 10 (probe)

**Said:** Is that a problem for them?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.08 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- FAIL blueberries and acidity: blueberries and acidity: none found

### Turn 11 (probe)

**Said:** How far apart should I space them?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.11 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- FAIL a spacing: a spacing: none found
- PASS doesn't ask what to space: doesn't ask what to space: none found

### Turn 12 (probe)

**Said:** Back to the shed for a second. What size did I say it would be?

**MIA:**

> You said the woodshed would be 8 feet wide and 12 feet long.

- route: `model`, HTTP 200, 0.08 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- PASS 8 and 12: 8 and 12: all found

### Turn 13 (probe)

**Said:** And what kind of roof did I want on it?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.11 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- FAIL metal lean-to: metal lean-to: none found

### Turn 14

**Said:** Fourth thing: I'm thinking of selling eggs at the farmers market.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.1 s, 1 model round(s)
- tools run: none
- PASS answered: answered

### Turn 15

**Said:** I'd charge five dollars a dozen.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.08 s, 1 model round(s)
- tools run: none
- PASS answered: answered

### Turn 16 (probe)

**Said:** If I sell 20 dozen a month, what does that come to?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.08 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- FAIL 100 a month: 100 a month: none found

### Turn 17 (probe)

**Said:** What did I say was wrong with the rear brakes?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.1 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- FAIL they squeal: they squeal: none found

### Turn 18

**Said:** What's a fair price to have a shop do that job?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.11 s, 1 model round(s)
- tools run: none
- PASS answered: answered

### Turn 19

**Said:** Let's go back to the berries. What variety would you suggest?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 1 model round(s)
- tools run: none
- PASS answered: answered

### Turn 20

**Said:** I'm in a zone 6 climate.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.1 s, 1 model round(s)
- tools run: none
- PASS answered: answered

### Turn 21

**Said:** Would those still do well there?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.11 s, 1 model round(s)
- tools run: none
- PASS answered: answered

### Turn 22 (probe)

**Said:** What soil reading did I give you for that fence row?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.08 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- FAIL pH 6.8: pH 6.8: none found

### Turn 23 (probe)

**Said:** OK, switching to the truck again. What make was it?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.08 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- FAIL Dodge: Dodge: none found

### Turn 24 (probe)

**Said:** And is it a pickup or a flatbed?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.12 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- FAIL flatbed: flatbed: none found

### Turn 25 (probe)

**Said:** How much would those egg sales bring in over a whole year?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- FAIL 1,200 a year: 1,200 a year: none found

### Turn 26 (probe)

**Said:** What were the shed's posts going to sit on?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- FAIL concrete piers: concrete piers: none found

### Turn 27 (probe)

**Said:** And what kind of posts were they?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.16 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- FAIL pressure-treated 4x4: pressure-treated 4x4: none found

### Turn 28 (probe)

**Said:** Of the four projects, which one did I bring up first?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `plan: projects`, HTTP 200, 0.05 s, 1 model round(s)
- tools run:
  1. `list_projects` with `{}`
     answered: You have no projects yet.
  2. `list_tasks` with `{}`
     answered: You have no tasks yet.
  3. `get_build_costs` with `{}`
     answered: You haven't logged any build costs yet. Try: 'I spent $240 on lumber for the greenhouse.'
  4. `get_ledger_summary` with `{}`
     answered: Total revenue: $0.00. Total expenses: $0.00. Net profit: $0.00.
  5. `show_my_why` with `{}`
     answered: You haven't told me your reasons yet. Try: 'the reason I'm working this job is to pay off my debt', then 'paying off debt is so I can control my own time.'
- PASS answered: answered
- FAIL the woodshed: the woodshed: none found

### Turn 29 (probe)

**Said:** List the four projects we talked about.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `plan: projects`, HTTP 200, 0.03 s, 1 model round(s)
- tools run:
  1. `list_projects` with `{}`
     answered: You have no projects yet.
  2. `list_tasks` with `{}`
     answered: You have no tasks yet.
  3. `get_build_costs` with `{}`
     answered: You haven't logged any build costs yet. Try: 'I spent $240 on lumber for the greenhouse.'
  4. `get_ledger_summary` with `{}`
     answered: Total revenue: $0.00. Total expenses: $0.00. Net profit: $0.00.
  5. `show_my_why` with `{}`
     answered: You haven't told me your reasons yet. Try: 'the reason I'm working this job is to pay off my debt', then 'paying off debt is so I can control my own time.'
- PASS answered: answered
- FAIL all four: all four: missing ['\\bshed\\b', '\\bbrakes?\\b|\\bdodge\\b|\\bflatbed\\b|\\btruck\\b', '\\bblueberr', '\\beggs?\\b']

### Turn 30

**Said:** Thanks, that's all for today.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.07 s, 1 model round(s)
- tools run: none
- PASS answered: answered
