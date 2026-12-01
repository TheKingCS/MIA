# The full vision: what's specced, what's built, what's next

*Claude, 2026-11-29, after Zac's goal: "continue building MIA out to be a super intelligent Jarvis like assistant and
OS that can organize Woodworking skills, Crafting skills, building skills, homesteading skills, gardening skills,
greenhouse skills ... structure them as missions and orient the user ... display your progress in cool ways ... think
about what systems have been discussed or have spec sheets and how they can be further implemented." A survey of every
plan doc against the code (each "built" checked against core/), and the order to build the rest. Nothing here is a
decision: the items marked "waits on Zac" stay waiting until he answers.*

## The self-reliance layer (built 2026-11-29)

The skills he named are organized the one way MIA works a desire (DEC-0112, core/paths.py): a course of stages,
lessons and checks, weekly homework as missions, checks passed by evidence.

| Area | Courses | On the land | Counted from |
|---|---|---|---|
| Grow food | Gardening and homesteading | raised beds, orchard | lb harvested |
| Greenhouse | Greenhouse growing (new) | greenhouse, aquaponics | (the harvest checks) |
| Animals | Backyard chickens (new) | coop, barn, fence | eggs |
| Preserve | Food preservation (new) | cold room | jars |
| Build | Carpentry apprentice (+ the framing sims) | shed, workshop, garage | |
| Woodworking | Woodworking at the bench (+ the furniture plans) | | |
| Water and power | Soldering and the meter | water system, well pump, power | |
| Make and sell | Homestead crafts (new), Small business basics | | sales |
| Wild skills | Survival and bushcraft, Fishing basics | | |

**My Homestead** (core/self_reliance.py, web/growth.html) puts it on one page:
- Each area's tier, from Untouched to Abundant, worked out from its courses, what's built and its records, drawn as a
  radar of the nine.
- The land: every structure, built, being built, planned or to come.
- What to work on next and why, worked out in code from needs, season and what it opens. A course on the go comes
  first, and no fourth course is offered.
- Each area's next tier as a mission whose records objective finishes itself.
- The story so far.

By voice: "how self-sufficient am I?", "what's next for my homestead?", "make the animals a mission".

**Next in this layer** (buildable now):
1. **A drawn homestead.** The land as a scene rather than tiles: each structure drawn where it stands as it's built,
   the garden filling as the harvest grows, the flock as the egg count climbs. It is all read from the same records.
2. **More courses where his records already count.**
   - A goat or small-livestock course, once its sources are picked.
   - Beekeeping, one of IDEAS 6 to 11.
   - Small engines.
   - Water and power's own course: *built 2026-12-01, Off-grid water and power (core/offgrid_path.py): what the
     place uses, catching and storing water (passed from his logged tank levels), sizing solar and a battery, and
     the generator kept safely; the Water and power area's first course on My Homestead.*
3. **Seasons as a year plan.** The homestead year (core/homestead_year) and each area's season together: what this
   month is for across the nine areas, offered as the month's missions.

## The specced systems, by what's next

### Buildable now in code

| # | System (doc) | Built | Next |
|---|---|---|---|
| 1 | Mission system: guilds and ranks (docs/MISSION_SYSTEM.md §3) | missions, the Loop, questlines, boss battles; guilds, ranks from real tiers and rank-up trials (core/self_reliance), adventures sized by rank; ranks unlocking blueprints waits on Zac (WAITING_ON 0zz3) | Guilds read from skill levels, Apprentice to Master, rank-up trials, ranks unlocking blueprints. My Homestead's areas are natural guilds. |
| 2 | Mission system: completion by evidence (§2.2, §9; GAME_LAYER_PLAN step 2) | ✅ the metrics `records` (workouts too), `course_check`, `structure_built` and `project_task` (core/mission_manager.LINKED_METRICS), said ready to claim | More evidence: a project step done, a course check passed, a workout logged, so missions finish themselves |
| 3 | Game layer: the chain on the mission (GAME_LAYER_PLAN step 2) | ✅ 2026-11-30: on the Missions page and in "what are my missions?" (core/mission_trophies.toward_words) | "3 of 5 toward Rule the Roost" named on each mission its chain leads to |
| 4 | Mission system: adventures (§1) | ✅ 2026-11-30, core/adventures.py: a project, a one-off event or his words as a guild quest, its tasks ticking themselves | Real-gain rewards: the finished piece into his things, the plan's recipe unlocked |
| 5 | Mission system: titles and the morning quest log (§4, §5) | ✅ 2026-11-30: the morning briefing's quest log (core/morning_briefing.quest_line); his class, earned titles and guild ranks on the character sheet (core/web_progress.guilds_block) | Titles from real streaks and feats on the character sheet; the day's missions in the morning briefing |
| 6 | Interactive labs step 4 (INTERACTIVE_LABS_PLAN) | ESP32 and Arduino labs, drills for ten courses; guitar checked by ear; carpentry checked by his measurements (core/measuring.py), gardening by his records (the first harvest from his weighed harvests) and a germination test (2026-12-01) | Guitar, carpentry and gardening as seven-part labs with evidence panels; the new courses' drills (canning is there; chicks, a coop check, a lye batch) |
| 7 | Business desk steps 3 to 6 (BUSINESS_DESK_AND_DISTILLATION_PLAN) | ✅ 2026-11-30: steps 3 to 7 (core/quote_followups, customer_care, business_cash, ready_to_buy, post_queue), after step 1, the business morning; step 2, leads from email, waits on the inbox work | Quote follow-ups drafted, review requests and win-backs, the business cash watch, a ready-to-buy score; all drafts for his press |
| 8 | Smart ag phase B (SMART_AG_PLAN) | phase A, greenhouse.adjust | Schedule and mode parameters read by the node's simulated loop (homestead/CLAUDE.md, simulation only) |
| 9 | Reasoning step 4 (REASONING_PLAN) | ✅ steps 1 to 4: "it" across turns (core/conversation_state.what_it_means), the questions she asked answered in code (core/her_asks), the earlier questions carried in his own words (earlier_topics: a summary written by code, never by the model) | Which record "it" means across turns, the questions she asked and is waiting on, a running summary |
| 10 | Whole-range checks (BUSINESS_DESK plan §3; HOUSE_BUILD plan) | ✅ 2026-11-30: tests/test_build_calcs_range.py sweeps the house (every size, story count, foundation, roof, climate zone), the shed and nine yard structures, and the deck's span and stair tables; it found cuts longer than any board (now split into pieces joined over a support, core/build_calcs.Cut) | |
| 11 | Unified intelligence step 4 (UNIFIED_INTELLIGENCE) | ✅ 2026-12-01: every sheet's "also touches" (core/also_touches.py): money knows what the business is owed, a repair the deliveries due, the business the filament low, the homestead an invention that needs him | "Also touches" on non-project sheets, from the links that come from existing fields |
| 12 | Jarvis rounds 15 and 19 (JARVIS_BRAINSTORM) | most rounds; "Why?" after a code answer (2026-12-01); the tool rewrite waits on a filled failure log | "Why?" after a code answer shows the numbers behind it; the weakest tools' descriptions rewritten from the failure log |

### Waits on Zac

- **Hub and engineer** (HUB_AND_ENGINEER_PLAN): device discovery, MQTT/ESPHome, the printers' drivers, KiCad checks.
  Waits on WAITING_ON 0zq, 0zr, 0zs. A structure's device kit could be drafted now.
- **Smart ag** phases C and D: the 55-gallon pilot and beyond. Waits on hardware and 0zn to 0zp, 0zu.
- **Unified intelligence** steps 1 to 3: derived links on a confirmed plan. Waits on 0zl and 0zm.
- **The distilled model:** Q-0022. **The word-pattern routes:** Q-0018. **The fire how-to:** Q-0019.
- **The glasses:** Meta camera approval. **The phone:** the newest build installed and linked.

## The order

1. The mission system's evidence and chains (items 2, 3): every mission that can finish itself does. My Homestead's
   missions and the courses' homework feed it.
2. Guilds and ranks (item 1) on the nine areas, with titles (item 5): the progression he sees grows from what he's
   really done.
3. The drawn homestead and the year plan (the self-reliance layer's next items).
4. The labs and drills for the new courses (item 6).
5. The business desk (item 7), the reasoning step (item 9), and the rest as they come.

Each step is Fable-reviewed and its findings fixed, as every step this month has been.
