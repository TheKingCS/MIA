# House building, build simulation and savings

*Asked for by Zac, 2026-11-28: "I really want MIA to help me build houses and understand the finances, materials,
steps to build to industry standard, be able to generate costs, etc. And help me have savings goals for builds."
Also: a simulation for building structures, tied to the missions and courses (sizing, materials, assembly); a look at
blueprint.io; and, once the bank is connected, MIA deeply aware of his money and patterns, making saving each
paycheck and investing for his goals part of the routine.*

## What blueprint.io does, and what it means for MIA

Blueprint (blueprint.io) is an AI hardware-design tool for electronics projects, not construction: you describe a
gadget ("a robotic arm", "a smart watch") or upload a sketch, and it produces a wiring diagram, a full parts list
with real listings and prices ready to order, and the mechanical layout, with community projects to start from.

Its pattern is the one Zac wants for houses: **an idea in, a complete buildable plan out, every part priced and
ready to buy.** For MIA that becomes:

| Blueprint | MIA, for a structure or a house |
|---|---|
| Prompt, upload a photo, or draw | "I want to build a 24 by 32 house", a photo or sketch of the plan, or a plan from the Library |
| Parts list with real prices | the calculators' materials and cuts, priced from his own prices, else typical prices said as estimates |
| Wiring diagram | the framing layout: wall, floor and roof plans drawn to scale |
| Mechanical view | the assembly order, step by step, simulated |
| Where to buy, ready to order | a shopping list by store section, through her browser only on his press (never an order on her own) |
| Community projects | his own past builds and the Library's plans to start from |

It fits the electronics side too (his ESP32 and Arduino courses): a parts list with prices and a wiring diagram for a
lab build is the same idea, and can follow.

## What MIA already has

- 18 structure calculators (core/build_calcs.py): stud walls with openings, floors, decks, slabs, sheds, coops,
  stairs and more, giving materials and cuts.
- 17 plans with steps (core/plan_library.py), priced against the workshop's prices (core/plan_price.py).
- About 71 trade walkthroughs (core/trade_jobs.py) covering a whole house in build order, from site layout and
  footings to roofing, plumbing and electrical rough-in, trim and paint, cited to IRC 2021 and NEC 2023, each with
  hold points and stop rules.
- The carpentry apprentice course (layout, cutting, framing basics), project plans that become missions, and build
  budgets against tagged spending.
- On the money side: the Freedom plan, the 13-week money flow, payday dates from his income schedule, and the money
  answers built this week (afford, what's left, cut back, this month against last).

## What's missing, and the plan

### 1. A house calculator (first)

A whole-house material list built from the existing calculators: foundation (slab or footings and stem wall), floor
system, exterior and interior walls with openings, roof (rafters or trusses by span and pitch), sheathing, roofing in
squares, house wrap, siding, insulation by climate zone, drywall, and a rough count for doors, windows and trim.
Sizes are checked against the span tables already in code. Every list ends with the code-and-permit note: it's a
starting estimate, and a permitted house needs stamped plans where his jurisdiction requires them.

### 2. Costs for a build

Every material priced: his own prices first (the workshop's unit costs), then a table of typical prices said as
estimates with their date, never as a quote. Then the cost broken down by phase (foundation, framing, roof, dry-in,
mechanical, finishes), his labor hours at his rate where he does the work, a contingency (10 to 15%), and permits as
a line he fills in.

### 3. A build simulation, tied to the courses and missions

A step-by-step virtual build of a structure, like the ESP32 lab bench for electronics: each step places a part
(sill plate, joists, subfloor, wall, header, rafter), checks it against the rules in code (span, spacing, header
size, nailing, sequence: no roof sheathing before the rafters are braced), and says what's wrong and why. It shows
the frame as it goes up, drawn to scale. Each simulated stage matches a stage of the carpentry course and a mission,
so practising on the simulation counts, and a real build follows the same steps with the trade walkthroughs.

### 4. Savings goals for builds

A savings goal per build: its cost from item 2, a target date, and what that needs a month and a paycheck. Saving
progress is entered by him until the bank is linked. The morning briefing and the money pulse say where each goal
stands; a build's page shows its goal beside its budget.

### 5. Saving each paycheck

"I got paid" (or a payday from his income schedule) is met with a plan for that paycheck: bills due before the next
one first, then each goal's share, then what's free. From logged income and spending now; from the bank once it's
linked. Nothing moves money on its own: a transfer is always his press.

### 6. Once the bank is connected (later, his call)

Bank linking stays off until MIA's security work is further along (Zac, 2026-11-17). When it's on: spending
patterns from real transactions, the paycheck plan from real deposits, goals' progress from real balances, and an
investing plan for long-term goals said as education and options, never advice to buy a particular investment.

## Order

1, 2 and 4 first (a house's materials, its cost, and a savings goal for it), then 5, then 3, then the electronics
side of the Blueprint idea. Each piece through the usual loop: built, a live check, an independent review, the full
suite.

## Questions for Zac

- Q-0020: may her browser look up current prices at a store's site for a build's list (read only, never an order)?
- Q-0021: when the bank is linked, may a paycheck's savings be moved on its own once he approves the plan once, or
  is every transfer his press?
