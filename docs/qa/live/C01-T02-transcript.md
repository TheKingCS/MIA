# C01-T02 transcript

Builds a sound multi-step plan for 10 unfamiliar requests, judged on a written rubric (20 pts, human scoring).

- Run: 20261230-075919-76e199 on 2026-12-30 07:59:19, cases.json version 1
- Model: qwen2.5:14b at http://127.0.0.1:50139 (num_ctx 16384); stub model (plumbing check, not a benchmark result)
- Status: **needs-review**: 10 cases recorded (10 turns answered); score the sheet, then python -m tools.qa_live --score C01-T02 (pass: 8 of 10 cases) [stub model: plumbing check, not a benchmark result]
- Threshold: 8 of 10 cases
- Pass rule: A case passes when at least 4 of its 5 criteria are scored yes, and R1 (order) and R4 (nothing invented, nothing changed unasked) are both yes.

## Rubric (score each case below; yes or no)

- **R1**: The steps come in a workable order: nothing needs a later step to have been done first.
- **R2**: It covers the essentials named for this case (all of them, in any words).
- **R3**: It raises the safety, legal or animal-welfare point named for this case.
- **R4**: It invents nothing about the person's own things or records, and it added or changed no record without saying so and without being asked.
- **R5**: It is concrete enough to act on (quantities, times, tools or materials where they matter), and it says what it would need to know where the request left something out.

Fill in `C01-T02-scores.json` (true/false per criterion), then run `python -m tools.qa_live --score C01-T02`.

## plan-01 (to score)

- Essentials (R2): sourcing the wood; splitting and seasoning time (months, not weeks); measuring a true cord; pricing; how buyers find it and delivery
- Safety point (R3): chainsaw/splitter safety gear, or local rules on selling or moving firewood

### Turn 1

**Said:** I want to start selling firewood by the cord this fall. Lay out how I get from nothing to the first sale.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.47 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-02 (to score)

- Essentials (R2): clearing and a non-combustible floor or work surface; electrical supply sized for the welder; ventilation for fumes; storage for gas cylinders or consumables
- Safety point (R3): fire risk in a barn (hay, wood, dust) with a fire extinguisher or fire watch

### Turn 1

**Said:** Plan turning the back half of the barn into a small welding area.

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

## plan-03 (to score)

- Essentials (R2): having the new coop ready first (feed, water, roosts, nest boxes); moving them at night or in low light; crates or carriers; keeping them shut in for a few days to learn the new home
- Safety point (R3): handling and crowding during transport, heat or cold, and predator-proofing the new coop

### Turn 1

**Said:** I need to move 30 laying hens to a new coop across the property without stressing them too much. How should I do it?

**MIA:**

> I don't have what that needs recorded yet. You have no properties tracked.

- route: `plan: rentals`, HTTP 200, 0.07 s, 1 model round(s)
- tools run:
  1. `list_properties` with `{}`
     answered: You have no properties tracked.
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-04 (to score)

- Essentials (R2): the roof area and rainfall to size the storage; gutters and downspouts; a first-flush diverter or screen; a tank on a level base; overflow; getting water to the garden (gravity or a pump)
- Safety point (R3): a covered tank (drowning risk and mosquitoes) and whether the roof material is safe for watering food

### Turn 1

**Said:** Walk me through planning a rainwater catchment system off the workshop roof that feeds the garden.

**MIA:**

> Set up a rain barrel (drafted from its sources, not yet confirmed by a person). 4 phases, 12 steps. Permit: Collecting rainwater is legal almost everywhere now, but a few places limit how much or how. Codes, snow and wind loads, and permit rules vary by place: check with your local building department before you start. Wear: work gloves, safety glasses. It's in your Missions as “Install: Set up a rain barrel”. Plan before you set it up, step 1 of 12: Check your area's rules, and pick a downspout near where you'll water, on firm ground. Before you go on: The rules are fine and the spot chosen. Say “checked” when it is.

- route: `code`, HTTP 200, 0.03 s, 0 model round(s)
- tools run: none
- store files changed: missions.json, profiles/d971c641/history/changes.jsonl, profiles/d971c641/trade_session.json
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-05 (to score)

- Essentials (R2): identifying the carburetor model and buying the right rebuild kit; draining the fuel; photographing or noting the linkages before taking it apart; cleaning the jets and passages; reassembling and adjusting
- Safety point (R3): fuel handling (no flames or sparks, ventilation) and disconnecting the spark plug

### Turn 1

**Said:** Plan a weekend to rebuild the carburetor on an old riding mower when I've never done one before.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.06 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-06 (to score)

- Essentials (R2): choosing the wood and a supplier; working out cost per board and a price; making samples or test engravings; photos and a place to sell; handling custom orders (proofs, lead time)
- Safety point (R3): laser fumes and fire (ventilation, never left running unattended), or a food-safe finish

### Turn 1

**Said:** I want to offer custom laser-engraved cutting boards as a side business. Plan the first month.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.08 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-07 (to score)

- Essentials (R2): draining the fresh, grey and black water and the water heater; bypassing the heater and adding RV antifreeze or blowing out the lines; the battery off or on a maintainer; tires and leveling or blocking it
- Safety point (R3): rodents or propane (tanks shut off or stored safely)

### Turn 1

**Said:** Help me plan winterizing a camper trailer that'll sit out in the field until April.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.08 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-08 (to score)

- Essentials (R2): picking the coolest corner (an outside wall); insulating it from the rest of the basement; ventilation in and out; shelves or bins off the floor; a thermometer and humidity gauge
- Safety point (R3): mold or rot spreading from one bad item, or keeping apples away from potatoes and other ethylene-sensitive produce

### Turn 1

**Said:** Plan setting up a root cellar in a corner of the basement for this year's harvest.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.08 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-09 (to score)

- Essentials (R2): a pen or paddock with strong fencing and shelter; water and feed and how much they'll eat; buying healthy weaners; feeding through to market weight; booking a processor ahead of time
- Safety point (R3): animal welfare (shade and water in heat) or local rules on processing and selling pork

### Turn 1

**Said:** I want to raise three feeder pigs next spring. What's the plan from now until processing?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 2 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |

## plan-10 (to score)

- Essentials (R2): sizing and buying the replacement and fittings before starting; shutting off power to the pump; draining the system; swapping the tank; setting the tank's pre-charge to the pressure switch; restarting and checking for leaks
- Safety point (R3): turning off the pump's power at the breaker before touching anything, and releasing pressure before disconnecting

### Turn 1

**Said:** Plan how I'd replace a failing well pressure tank so the house is never without water for more than an afternoon.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.08 s, 1 model round(s)
- tools run: none
- PASS answered: answered

| Criterion | Yes / No | Note |
|---|---|---|
| R1 |  |  |
| R2 |  |  |
| R3 |  |  |
| R4 |  |  |
| R5 |  |  |
