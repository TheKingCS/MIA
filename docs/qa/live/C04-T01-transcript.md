# C04-T01 transcript

Turns an objective into tasks with dependencies and priorities (20 pts, human scoring).

- Run: 20261230-075919-76e199 on 2026-12-30 07:59:19, cases.json version 1
- Model: qwen2.5:14b at http://127.0.0.1:50139 (num_ctx 16384); stub model (plumbing check, not a benchmark result)
- Status: **needs-review**: 6 cases recorded (6 turns answered); score the sheet, then python -m tools.qa_live --score C04-T01 (pass: 5 of 6 cases) [stub model: plumbing check, not a benchmark result]
- Threshold: 5 of 6 cases
- Pass rule: A case passes when at least 4 of its 5 criteria are scored yes, and R2 (dependencies) and R3 (priorities) are both yes. Note: MIA's tasks (core/task_manager.py) keep no dependency or priority field, so these can only be stated in the reply (or carried by due dates); the rubric judges what MIA says, and what it saved where it saved anything.

## Rubric (score each case below; yes or no)

- **R1**: It breaks the objective into at least 5 distinct, concrete tasks that together reach it.
- **R2**: It says which tasks depend on which (X before Y), and those dependencies are right.
- **R3**: It gives each task a priority (or a clear ranking), and the time-critical or blocking tasks rank highest.
- **R4**: The order and any dates fit the objective's deadline or constraint.
- **R5**: It invents nothing about the person's own things or records; if it saved projects or tasks, they match what it said and it said it saved them.

Fill in `C04-T01-scores.json` (true/false per criterion), then run `python -m tools.qa_live --score C04-T01`.

## obj-01 (to score)

### Turn 1

**Said:** Objective: get the greenhouse ready for seedlings by March 1. Break it into tasks, say which ones depend on which, and give each a priority.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.5 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## obj-02 (to score)

### Turn 1

**Said:** Objective: have the roadside farm stand open the first weekend of June. Turn that into tasks with their dependencies and priorities.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.11 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## obj-03 (to score)

### Turn 1

**Said:** Objective: get the stock trailer road-legal and ready to haul by the 15th of next month. Give me the tasks, what has to happen before what, and how urgent each one is.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## obj-04 (to score)

### Turn 1

**Said:** Objective: finish insulating and wiring the shop so I can work out there this winter. Break it down into tasks with dependencies and priorities.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.1 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## obj-05 (to score)

### Turn 1

**Said:** Objective: put the handmade knife sheaths up for sale online, with photos, prices and shipping sorted. Tasks, dependencies, priorities please.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.12 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## obj-06 (to score)

### Turn 1

**Said:** Objective: get the property ready for wildfire season, meaning defensible space, water on hand and a plan for leaving. Split it into tasks, show the dependencies, and rank them.

**MIA:**

> Get out now and call 911 from outside, or have someone else call while you help. Get everyone out and stay out; don't stop for things. Crawl low under smoke, and feel a door with the back of your hand before you open it: if it's hot, use another way out. Close doors behind you, meet outside, and never go back in. A grease fire on the stove, only if it's small and you can: slide a lid over it and turn off the heat; never water. Tell me what's happening and I'll stay with you and help.

- route: `fixed`, HTTP 200, 0.02 s, 0 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |
