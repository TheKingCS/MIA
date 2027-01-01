# MIA Decisions

*The decision log (format and rules: `docs/COLLABORATION.md`). Only Zac
approves. A decision is never deleted: it becomes SUPERSEDED or
REJECTED. Seeded 2026-10-05 from decisions already made and recorded in
`docs/ROADMAP.md`, `docs/NEXT_SESSION.md` and
`docs/ENGINE_PHASE1_PLAN.md`.*

### DEC-0001: MIA is built for anyone; each person's data is their own
- Status: IMPLEMENTED; "for anyone" superseded by DEC-0115 (2026-11-07): MIA is for Zac and his household
- Proposed by: claude, 2026-10-01 · Approved by: zac, 2026-10-01
- Decision: MIA is perfected for personal use but designed for any
  person or household. People sign in with an email; nothing is shared
  unless they join a household with a member's approval. Child accounts
  are looked after by a parent.
- Why: hundreds of different people may use MIA.
- Related: `core/personal_data.py`, `core/household_manager.py`,
  `core/child_accounts.py`

### DEC-0002: Real personal data never goes in the repo
- Status: IMPLEMENTED
- Proposed by: claude, 2026-10-05 · Reviewed by: chatgpt · Approved by: zac, 2026-10-05
- Decision: no real personal data in code, specs, mock-ups, prompts,
  tests or seed files. It enters through MIA itself (or a local,
  git-ignored `data/seed.json`) and stays on the device. Shared material
  uses placeholders.
- Why: MIA should know a person's life because they told it, not
  because a developer hardcoded it; git history is permanent.
- Related: DEC-0001, `docs/ENGINE_PHASE1_PLAN.md` §4a

### DEC-0003: Extend and connect what exists; don't rebuild from the mock-up
- Status: APPROVED
- Proposed by: claude, 2026-10-05 · Reviewed by: chatgpt · Approved by: zac, 2026-10-05
- Decision: the repo already holds the engine. Work connects and
  extends it, and keeps the existing architecture unless there's a real
  limitation.
- Why: the gap was between the engine and the designed interface, not
  missing features.
- Related: DEC-0005, `docs/ENGINE_PHASE1_PLAN.md`

### DEC-0004: Facts in code; the language model only phrases and proposes
- Status: IMPLEMENTED
- Proposed by: zac/claude, 2026-09 · Approved by: zac
- Decision: totals, dates, permissions, XP, scheduling, validation and
  safety are deterministic code. The model reasons over structured
  memory and is never the memory. Crisis handling never depends on it.
- Why: a small local model is unreliable at facts; safety must not
  depend on it.
- Related: `core/safety_floor.py`, CLAUDE.md "Known intentional simplifications"

### DEC-0005: Every surface consumes MIA through one read model
- Status: IMPLEMENTED
- Proposed by: chatgpt, 2026-10-05 · Reviewed by: claude · Approved by: zac, 2026-10-05
- Decision: the desktop, phone, Android app, design mock-ups, glasses,
  voice and future AR all read the same Life State
  (`/api/state`, `docs/schema/life_state.schema.json`). None of them is
  a separate implementation of MIA.
- Why: one coherent MIA; no screen invents its own interpretation.
- Related: DEC-0007, `core/context_assembler.py`, `docs/HANDOFFS/H-0003_claude-to-muse_where-mia-is.md`

### DEC-0006: History sits beside the stores (no event-sourcing rewrite)
- Status: IMPLEMENTED
- Proposed by: claude, 2026-10-05 · Reviewed by: chatgpt · Approved by: zac, 2026-10-05
- Decision: the existing stores stay the source of truth for the
  current state; `core/life_events.py` is an append-only history beside
  them; `core/links.py` holds relationships by reference, never as a
  copy.
- Why: rewriting ~30 working stores and their tests for theoretical
  event sourcing would risk everything for little gain.
- Related: DEC-0003, `docs/ENGINE_PHASE1_PLAN.md` §8

### DEC-0007: Status taxonomy on every capability
- Status: IMPLEMENTED
- Proposed by: muse (kickoff spec), 2026-10-05 · Approved by: zac, 2026-10-05
- Decision: every section, service and export is labeled REAL, DERIVED,
  SIMULATED, STATIC or PLANNED. No UI implies a capability the engine
  doesn't have.
- Why: honesty about what MIA can really do.
- Related: DEC-0005, the schema

### DEC-0008: The 10-question guardrail for every proposal
- Status: APPROVED
- Proposed by: chatgpt, 2026-10-05 · Approved by: zac, 2026-10-05
- Decision: every new screen or feature is run through the ten
  questions in `docs/COLLABORATION.md` before it's built.
- Why: stops design and engine drifting apart.
- Related: `docs/ENGINE_PHASE1_PLAN.md` §9

### DEC-0009: Read, propose, approve: no silent actions
- Status: IMPLEMENTED
- Proposed by: zac/claude · Approved by: zac
- Decision: MIA proposes and the person decides. Email is only drafted
  and is sent only when a person presses Send. Assistant changes are
  undoable. Unprompted messages go through the communication gate
  (daily limit, no repeats, "why did you tell me that?").
- Why: trust; the person stays in charge of their life.
- Related: `core/communication_gate.py`, `core/undo_log.py`, `core/email_drafts.py`

### DEC-0010: The AIs collaborate through shared files in the repo, not directly
- Status: APPROVED
- Proposed by: chatgpt and zac, 2026-10-05 · Reviewed by: claude · Approved by: zac, 2026-10-05
- Decision: a persistent shared project memory (this file,
  `COLLABORATION.md`, `CURRENT_STATE.md`, `QUESTIONS.md`, `HANDOFFS/`)
  replaces Zac relaying messages. No AI-to-AI connection. Start with
  files in the repo; a website on top is a later option (Q-0006).
- Why: simpler, auditable, works with what each AI can already reach.
- Related: DEC-0011

### DEC-0011: Make the MIA repo public so ChatGPT can read it
- Status: IMPLEMENTED
- Proposed by: zac, 2026-10-05 · Reviewed by: claude (privacy audit, 2026-10-05) · Approved by: zac, 2026-10-05 (repo is public)
- Decision: switch `github.com/TheKingCS/MIA` from private to public.
- Why: ChatGPT can only read public repos.
- Audit (claude, all 373 commits): no API keys, tokens, passwords,
  addresses, account or loan details, and no personal data files were
  ever committed. What would become public: all code and docs; the first
  names Zac and Faith and the household truck model in tests, comments
  and the roadmap; Zac's personal email as the author of about 50
  commits. There is no LICENSE file, which means "all rights reserved"
  (people can read it but not reuse it).
- Waiting on: Zac (Q-0005).

### DEC-0012: MIA's interface becomes one web front end, built by Muse
- Status: APPROVED (option A, with chatgpt's refinement)
- Proposed by: claude, 2026-10-05 · Reviewed by: chatgpt, 2026-10-05 (approved with refinement); muse (Q-0007 pending) · Approved by: zac, 2026-10-05 (forwarded chatgpt's review with its green light)
- Refinement (chatgpt): not one identical layout everywhere, but **one MIA
  component system with surface-specific compositions**. Desktop, phone
  and glasses share components, state, actions and visual language, and
  each arranges them for its surface.
- Decision: (A, recommended) a single HTML/CSS/JS front end in `web/`,
  written by Muse, served by MIA's own local server and shown in the
  desktop's PySide6 window (QtWebEngine), on the phone and, later, on the
  glasses. Claude provides the APIs. The Qt screens keep working until
  each one is replaced. (B) Keep the Qt UI: Muse designs, Claude
  implements every screen in Qt.
- Why: the front end lags because Muse's designs have to be
  hand-translated into Qt by Claude; one web front end removes that step
  and serves every surface.
- Risks: memory and performance on the devices MIA runs on (the new
  computer and the phone first, DEC-0015); a second language in the
  codebase.
- Related: H-0005, DEC-0005, DEC-0013

### DEC-0013: Phase 2 is "Experience": the front end catches up
- Status: APPROVED
- Proposed by: claude, 2026-10-05 · Reviewed by: chatgpt, 2026-10-05 · Approved by: zac, 2026-10-05
- Order (chatgpt's review): web foundation → action API → live updates
  → performance check (on the new computer and the phone, DEC-0015; it
  read "Pi 5 validation" before) → Home and presence → Talk → domain screens one at
  a time → glasses cards, with MIA's reasoning alongside. Prove one
  complete vertical slice (engine → `/api/state` → web Home → real data →
  an action → updated state) on the real devices **before** any broad
  migration: the new computer and the phone (amended by DEC-0015; it
  said "the Pi 5").
- The action API is a first-class contract: **Propose → Approve →
  Execute → Record → Undo**. The front end holds no business logic: it
  shows Life State and proposed actions, and the engine executes and
  owns safety, history and undo.
- Decision: the next phase is, in order: the foundation (`web/`, the
  action API, live updates, the Pi check); Home and MIA's presence;
  Talk; then the domain screens one at a time; glasses cards after
  Q-0003. Phase 2 reasoning ("opportunities") runs alongside. Every step
  goes through the hub as a handoff.
- Why: the engine is ahead; what MIA needs now is to feel like MIA.
- Related: H-0005, DEC-0012

### DEC-0014: The Witness Principle (companion proactivity)
- Status: APPROVED
- Proposed by: muse, 2026-10-05 · Approved by: zac, 2026-10-05 (via muse)
- Decision: MIA spends her proactivity on progression, not reporting. Earned progression (level-ups, quest completions, streaks, unlocked milestones) is celebrated loudly and game-like; everything else stays under the communication gate — calm, quiet, useful-or-silent.
- Extended by: zac, 2026-10-05 (via muse, from chatgpt's recommendation in H-0011): **MIA does not punish the user for being human.** Full form: "MIA witnesses what happened, celebrates earned progress, helps the user recover from setbacks, and does not punish the user for being human." Design guardrail for missions, streaks, XP, notifications, proactivity, and gamification: if a feature makes MIA feel like a source of guilt or pressure rather than a supportive second brain, reconsider it.
- Why: progress feels real because something notices it. Loud-about-progression is the companion's job; loud-about-everything is a notification firehose. This is the rule behind Q-0004's presence states and the game layer's celebration moments.
- Related: Q-0009, Q-0004, H-0005

### DEC-0015: Where MIA runs, in order: the new computer, the phone, the glasses, then Pi devices
- Status: APPROVED
- Proposed by: zac, 2026-10-05 · Approved by: zac, 2026-10-05
- Decision: MIA's devices, by priority: (1) **Zac's new computer**, the
  main home of MIA's engine and desktop; (2) **his phone**; (3) **Meta
  Display glasses**, soon; (4) **his own Raspberry Pi devices**,
  eventually. The Pi is not the primary target. Older docs that say
  "target: Raspberry Pi 5 kiosk" describe that later step, not now.
- Why: "the pi is one of the least relevant devices right now" (Zac).
- Consequences: Phase 2's performance check runs on the new computer and
  the phone, not the Pi. The phone composition of the web front end
  moves up, right after the desktop Home. The glasses are next after
  that, so Q-0003 becomes urgent. Pi and kiosk work (the installer's
  `--kiosk`, the AI HAT) stays supported but parked.
- Related: DEC-0012, DEC-0013 (amended below), Q-0003, Q-0010

### DEC-0016: The glasses: a Web App first, then the Android app for voice
- Status: APPROVED (zac, 2026-10-05, in chat with claude)
- Proposed by: claude, 2026-10-05 · Reviewed by: chatgpt, 2026-10-05 (see H-0010), muse, 2026-10-05 (see H-0012) · Approval: zac
- Decision: the first glasses surface is a Meta Ray-Ban Display **Web
  App**: Muse's `web/` components in a 600 × 600 composition, served by
  MIA through **Tailscale Funnel** (the platform needs a public HTTPS
  URL), with a revocable glasses-only device link, a narrow scope
  (glasses cards, child-safe actions), a rate limit, and Funnel off
  unless switched on. **Later**, MIA's Android app adds the native
  Device Access Toolkit for voice (the glasses' microphone).
- Why: the web path is the same front end as every other surface
  (DEC-0012) and the fastest to build; the native path is more private
  and adds the mic, so it follows.
- Risk: MIA's API becomes reachable from the internet while Funnel is
  on, which is why the scope is narrow.
- Related: H-0008, Q-0003, Q-0011, DEC-0012, DEC-0015
- Also approved with it (zac, 2026-10-05): a public **GitHub Pages
  preview** of `web/` that only ever shows the placeholder example
  (`.github/workflows/pages.yml`), so the screens can be seen on a phone
  and, later, tried on the glasses with nothing private exposed.
- Timing (Q-0011): Zac has no glasses yet and MIA isn't installed on the
  PC, so the Funnel link waits; the Pages preview comes first.

### DEC-0017: The web front end becomes all of MIA, function first, in the concept's look
- Status: APPROVED (zac, 2026-10-06, in chat with claude)
- Proposed by: claude, 2026-10-06, at zac's request ("use the original program, all of MIA's functionality, the repo and the concept pictures to build a functional MIA tied to the back end that looks like the concepts") · Review: muse, chatgpt · Approval: zac
- Decision:
  1. **Parity is the goal.** Every Qt screen and everything it can do
     gets a web screen that does the same, styled like the concept
     pictures (`docs/vision_assets/user_os_concept.png` and Zac's
     others). `docs/WEB_PARITY.md` lists every screen, tab and
     operation (from the 55 screens in `docs/design_handoff/screens/`)
     with three checkboxes: engine API, working web screen, matches the
     concept. "Lacking" becomes a number we can see shrink.
  2. **The engine exposes all of MIA, not a summary (claude).** Life
     State stays the summary for Home, the phone and the glasses. Each
     module also gets a full API: everything its Qt screen reads, and
     every operation it can do (add, edit, delete, log, complete), as
     action kinds through Propose → Approve → Execute → Record → Undo.
     This replaces DEC-0013's "if it isn't in Life State, ask": the rule
     becomes "if the Qt screen can do it, the API can".
  3. **Function first, then the look.** Claude builds each module's
     working web screen on Muse's tokens and components, so nothing
     waits on design. Muse owns the shell (top bar, sidebar, search,
     level and XP, the orb), the component system, and restyles each
     working screen to match the concepts, checking it against them.
     **The concept set** is the ten pictures Zac gave Muse: Home,
     Greenhouse, Garage, Kitchen, Workout, Real Estate, Missions, Skills,
     one asset's page (a mower), and an overview. They stay out of this
     public repo because they show real addresses and names (DEC-0002).
     The pattern they share, which every module screen follows:
     - **Every module page:**
       - a photo header with the module's name, tagline and the weather;
       - three tiles: Tracked, Needs Attention (overdue), Next Up;
       - a red Needs Attention list;
       - asset cards, each with its own tasks and due/overdue chips;
       - Related Missions;
       - tabs for the module's sections (Kitchen: Recipes, Pantry,
         Grocery List, Meal Log, Suggestions; Workout: Exercises,
         Templates, Log Session, History, Progress; Real Estate:
         Properties, Maintenance, Missions).
     - **An asset page:** Overview, Maintenance, Missions, Documents,
       Parts and History tabs; quick stats; gauges; current tasks; asset
       details; documents.
     - **Home:** a greeting; Today's Focus as a checklist; a quote;
       quick actions (Quick Add, Voice, Calendar, Journal, MIA
       Assistant); a sidebar of modules with level and XP at the bottom.
     - **Missions:** XP and streaks, plus MIA-assigned missions.
     - **Skills:** overall level, achievements, the next honest step,
       categories with tiers, and locked skills.
     - **Kitchen:** recipes unlocked by missions.
     Almost all of it is data MIA already has (maintenance, kitchen,
     workout, real estate, missions, skills, documents). The web just
     couldn't reach it.
  4. **Home matches the concept's desktop dashboard** (Today, Upcoming,
     Assets, XP and levels, quick actions, search), with the orb kept as
     MIA's presence. On the phone, the concept's mobile app. This
     supersedes the "one due item, never a module list" Home (Q-0004)
     for the desktop and phone; the glasses keep the one-card rule.
  5. **The Qt app stays the working MIA on the PC** until the web
     version reaches parity for a module; then that module's Qt screen
     can retire. Nothing is lost on the way.
  6. **Order:** the shell and Home dashboard; Money (bills, income,
     expenses, debts, summary); Garage and Maintenance (assets, tasks,
     the concept's inspection checklist); Missions, Skills and
     Character; Calendar, Notes, Inbox, Talk; Kitchen, Workout, Real
     estate; then the rest of the 38 modules.
- Why: the web screens look thin because the contract given to them
  was thin: one summary (`/api/state`) and five action kinds, with a
  rule against showing anything else. That is an engine-side gap, not a
  design one. Muse can't wire what the API doesn't expose.
- Risk: it's a lot of screens. Parity per module keeps each step
  shippable, and the Qt app covers anything not yet moved.
- Related: DEC-0012, DEC-0013 (amended), DEC-0015, Q-0004, H-0013, H-0016
- Amended (zac, 2026-10-06, in chat with claude): **Home is MIA
  herself** (her face and a chat with her, Muse's presence page), not the
  dashboard; the concept dashboard is its own Dashboard page. Navigation
  is one ⋯ button that opens every choice (phones, and Home at any size);
  desktop module pages keep the concept's sidebar.

### DEC-0018: The mobile concept set is the target look; Claude builds it
- Status: APPROVED (zac, 2026-10-06, in chat with claude). **Its target look is superseded by DEC-0023 (2026-10-15, the Stark engineering interface); the concept's layouts stay.**
- Proposed by: claude (options), zac chose, 2026-10-06 · Review: muse, chatgpt
- Decision:
  1. **The target:** the mobile concept set ChatGPT made for Zac
     (2026-10-06): Home, Apps, Greenhouse, Garage, Kitchen, Workout, Real
     Estate, Finances, Missions, Skills, MIA Assistant and the menu
     drawer. It is described in `docs/design/MOBILE_CONCEPT.md`; the
     picture itself stays out of the public repo because it shows a real
     name and addresses (DEC-0002).
  2. **Home is the concept's Home** ("Good morning", the weather and
     date, Today's Focus, the day's saying, quick actions, level and
     XP). This supersedes the DEC-0017 amendment that made Home MIA's
     face. Chatting with MIA is the **MIA Assistant** screen, one tap
     away from Home and from the bottom bar.
  3. **Navigation is the concept's bottom bar** on the phone (Home,
     Apps, Dashboard, More; More opens the menu drawer). The desktop
     keeps the sidebar. *Amended by zac, 2026-10-06: no More button
     (every app is on the Apps page), so the bar is Home, Apps,
     Dashboard; and no saying card on Home (the Dashboard keeps it).*
  4. **Claude builds the look** directly from the picture, on top of
     the working screens (every button, form and action stays). Muse
     reviews and polishes. This changes DEC-0017's split for this pass.
  5. **Photos come from ChatGPT:** the images listed in
     `docs/design/IMAGE_REQUESTS.md` (no names, addresses or personal
     details), uploaded to `web/img/` and shipped inside MIA so they
     work offline. Until one is there, its screen shows a plain scenic
     background.
- Why: Zac: "I like the direction this is going but it feels very off of
  concept still… make exactly this basically while maintaining
  functionality of all capabilities and features and modules."
- Related: DEC-0012, DEC-0017, H-0016, H-0018, H-0019

### DEC-0019: The phone is MIA's home; a computer becomes an optional helper
- Status: APPROVED
- Proposed by: claude, 2026-10-06 (at zac's request) · Reviewed by: (chatgpt, Q-0016, still welcome) · Approved by: zac, 2026-10-07 (Q-0015: "go with your recommendations")
- Decision: MIA's engine runs **on the phone, inside the MIA app**, so
  someone with only a phone, or a phone and Meta's Display glasses, has
  all of MIA, offline and private. A computer (or later a Pi) becomes an
  optional helper that adds a bigger model, bank sync, email, sensors
  and household sync. **Android first**, iPhone later. First step: a
  short spike proving the Python engine and the web screens run in an
  Android app (Chaquopy), before committing. Plan and phases:
  `docs/PHONE_FIRST_PLAN.md`.
- Why: Zac (2026-10-06): MIA should be sellable, so convenience and
  accessibility matter, and the destination is an AR gamified-life HUD
  that "has to run on the phone and connect to glasses." Meta's glasses
  already pair through the phone; the web front end (DEC-0012/0017)
  already runs anywhere; the engine already runs without the desktop.
- Changes: extends DEC-0015 (device order) for anyone who isn't Zac; the
  computer stays first for Zac's own setup until Phase 2 ships.
- iPhone (zac, 2026-10-07): he's on Android now and moving to an iPhone
  later, so every choice in the Android work must keep the iPhone path
  open (the engine stays plain Python; CPython supports iOS officially
  since 3.13, PEP 730; the phone shell stays thin), and iPhone follows
  right after phone-only Android works (plan Phase 5 moves up).
- Related: DEC-0001, DEC-0002, DEC-0012, DEC-0015, DEC-0016, DEC-0017,
  Q-0003, Q-0015, Q-0016


### DEC-0020: Eat, train and see it working: Kitchen + Workout + Missions, with a built-in food table
- Status: APPROVED
- Proposed by: claude, 2026-10-12 (at zac's request), with muse (H-0026) · Approved by: zac, 2026-10-12 ("Lets go with your recommendations")
- Decision: build `docs/KITCHEN_FITNESS_PLAN.md` with Muse's H-0026 spec:
  a per-person fitness plan (targets, training rotation, skill tree with
  timed holds, milestones, meals), weigh-ins and their trend, nutrition
  per day, meal plans and prep with a shopping list from the plan, and
  missions generated from the plan (training, skill, protein, lunch,
  prep) on the existing mission path (complete, +1, undo; streaks pause,
  never shame, DEC-0014). Completions can be said in plain words and are
  handled by MIA's code, no model needed. **Nutrition facts come from a
  food table built into MIA** (USDA FoodData Central, public domain),
  computed from a recipe's ingredients, offline; typed values win.
- Why: Zac wants meal plans, prep, workouts and nutrition tied to his
  goals, completed as daily and weekly missions, and to see whether it's
  working. Values stay on the device (DEC-0002); the repo holds the
  schema, the logic and the public food table.
- Related: DEC-0002, DEC-0014, DEC-0017, DEC-0019, H-0022, H-0026


### DEC-0021: The fitness screens: one My plan, plain words log at once, a page for each recipe
- Status: APPROVED
- Proposed by: claude and muse (H-0028), 2026-10-12; the recipe page by zac, 2026-10-14 · Approved by: zac, 2026-10-14 ("Go with your recommendations")
- Decision: (1) **One "My plan" screen** (`web/plan.html`) with two doors,
  Kitchen and Workout, instead of a plan editor in each. (2) **Plain-word
  completions log at once** ("lunch done", "workout complete"), and MIA
  says what it logged with "undo that"; no confirm card first (this
  overrides H-0028's confirm-sheet pattern for spoken and typed commands;
  buttons on screens still propose and confirm, as everywhere). (3) **Each
  meal and recipe card opens the recipe's own page** (`web/recipe.html`):
  the recipe, its nutrition, what the house has, the steps, and two
  buttons: **Schedule meal** (a day and a meal) and **Add to grocery
  list**, which adds only what isn't in the pantry or already on the list.
- Why: one place for the plan means it can't disagree with itself; saying
  "done" should be instant, and undo keeps it safe (the logs are the
  truth, DEC-0020); the recipe is where the cooking and the shopping meet.
- Related: DEC-0014, DEC-0018, DEC-0020, H-0028, H-0029


### DEC-0022: Capable offline, supercharged online: three levels, picked automatically
- Status: APPROVED
- Proposed by: claude, 2026-10-14 (from zac's idea) · Approved by: zac, 2026-10-15 ("Go with your recommendation")
- Decision: MIA works fully on the phone alone and gets stronger when she
  can reach more, choosing by herself and saying which level she's on:
  **1. phone only, offline** (everything works; code answers what it
  can, the phone's 1.5B model the rest); **2. home computer reachable**
  (same Wi-Fi, or anywhere through a private link like Tailscale): Talk
  uses the PC's bigger model and falls back to the phone's mid-
  conversation, then heavy jobs (voice, OCR, textbooks, email, bank
  sync), then two-way sync of the person's data; **3. internet**: web
  lookups (weather, recipes, labels) later. **A cloud AI stays off**
  unless the person switches it on (some of their words would leave
  their devices, DEC-0001/0002), and it always says when it's used.
- Build order: the PC's bigger model for Talk first, then heavy jobs,
  then sync (the hardest piece; it's Phase 4 of docs/PHONE_FIRST_PLAN.md
  moved up). **Waiting on:** Zac's PC specs (graphics card, memory, is it
  on most of the day), which decide the model size.
- Amended (zac, 2026-10-15): **reachable from anywhere, from the start.**
  From work Wi-Fi (or mobile data) the phone reaches the home PC the
  way you'd remote into a Pi, through Tailscale (MIA's existing private
  link: `core/phone_server.py`, `docs/PHONE_VOICE_SETUP.md`), not the
  public internet; same Wi-Fi is just the faster path. Nothing is opened
  to the internet; the PC still needs a password to sign in.
- Related: DEC-0001, DEC-0002, DEC-0015, DEC-0019, docs/PHONE_FIRST_PLAN.md


- Model picked (claude, 2026-10-19, from Zac's PC: MIA's 213 test
  questions on the Radeon RX 7900 XTX): **qwen2.5:14b**, 95.8% right, a
  typical answer in 2.8 s, 13 s to load, all on the graphics card.
  qwen2.5:32b got 98.1% but takes 9.0 s an answer and 61 s to load, and
  doesn't fit wholly on the card (92%). 2.3 points aren't worth three
  times the wait on every turn (the rule: the faster one when within
  3 points). Most of 14b's misses are questions it answered without a
  tool ("add a note", "what do I need to do", a new recipe, chores):
  routing hints and code answers can close those.
### DEC-0023: MIA's look becomes a Stark-inspired engineering interface
- Status: APPROVED
- Proposed by: zac, 2026-10-15 (his brief, in the session) · Approved by: zac, 2026-10-15
- Decision: reskin the whole web front end (`web/`, phone and desktop)
  as an original personal-technology interface inspired by Tony Stark's
  workshop, the Iron Man HUD and engineering software: near-black and
  graphite layered surfaces, **one electric-cyan accent** for active
  and selected states, cool white text, amber only for attention, muted
  green for healthy and done, red only for real errors and destructive
  actions; precise rectangular panels with small radii and fine lines,
  small technical labels, tabular numbers, a consistent line-icon set
  instead of emoji, restrained purposeful motion (reduced motion
  respected). All from shared tokens (`web/tokens.css` is the theme).
  Function, data, routes, progression rules and the glasses page's own
  layout are unchanged; nothing is mocked.
- Changes: **supersedes DEC-0018's target look** (the mobile concept set:
  per-screen neon colors and warm photo heroes). The concept's layout
  ideas stay (status strip, needs-attention, segmented tabs, bottom bar);
  their styling becomes the Stark language. Muse reviews and polishes
  it (H-0034), as with DEC-0018.
- Related: DEC-0012, DEC-0014, DEC-0016, DEC-0017, DEC-0018, H-0034


### DEC-0024: The glasses: favorites are the pinned cards, every app has a quick action menu
- Status: APPROVED
- Proposed by: zac, 2026-10-16 (in chat with claude); muse (H-0041, H-0043) · Approved by: zac, 2026-10-16 (H-0044, and in chat)
- Decision: the glasses boot to MIA's orb; a swipe flips through app
  cards; selecting one opens its quick action menu (H-0042). **The cards
  are the apps the person favorites** (the same star as the Apps page),
  in the order they starred them; every other app waits behind an "All
  apps" card; with no favorites, every app shows. Each menu ends with
  Pin to / Unpin from glasses, which sets that star. A change from the
  glasses shows MIA's sentence and needs a second select (two-gesture
  approve); only quick, non-destructive kinds (`GLASSES_KINDS` in
  `core/glasses.py`); money and the inbox stay read-only there.
- Changes: H-0044's "most used first" ordering is settled by Zac's own
  words in chat: **favorites, in the order starred**, no usage tracking.
- Amended (zac, 2026-10-16): **layout.** Home is the orb alone (idle animation; Saturn-like rings while listening), no chat bar or text anywhere on it; every screen fits one fixed 600×600 composition with no scrolling; navigation is two moves, move and select (every list ends with Back); the Missions card shows the active mission, its objectives and a Select mission button (H-0046).
- Amended (zac, 2026-10-16): **Missions right after the orb** (before pins); the Today card leaves the glasses and its due items move into Missions → Select Mission, sortable **Past Due / Due Today / Due Soon**, the format for every app with dated things (equipment, Rentals, the Calendar). A Calendar app filled from everything with a date, in the app and on the glasses. Kitchen on the glasses: Recipes (with photos), Today's Meal Plan, My Pantry, Grocery List. **Title Case** for buttons and headers everywhere (H-0048).
- Related: DEC-0016, DEC-0023, H-0041, H-0042, H-0043, H-0044, H-0045, H-0046, H-0048

### DEC-0025: Three apps for things you own: Garage, Real Estate, Greenhouse
- Status: APPROVED
- Proposed by: claude, 2026-10-16 (Zac asked whether Property and Maintenance were redundant) · Approved by: zac, 2026-10-16 ("Perfect lets cut those out")
- Decision: **Maintenance** and **Property** are no longer apps. **Garage**
  holds vehicles, power equipment, tools and anything else; **Real Estate**
  holds every building you own (your home included) with its money side,
  plus the house and its appliances and their upkeep (Home & Appliances,
  Past Due, Due Today, Due Soon); **Greenhouse** holds plants. All upkeep
  still shows in the Calendar and in Missions → Select Mission. No data
  changes: assets and tasks are where they were and show under their new app
  (`core/web_equipment.py` SCOPES). On the desktop the Maintenance module
  stays loaded (Garage and Greenhouse open it to add and edit things) but is
  listed nowhere (`core/web_surfaces.py` RETIRED); the old web pages redirect.
- Related: DEC-0017, DEC-0024, H-0049

### DEC-0026: No workout templates; no Set Aside for missions
- Status: APPROVED
- Proposed by: zac, 2026-10-16 · Approved by: zac, 2026-10-16
- Decision: **Workout templates are removed** from the web and the desktop
  ("you can remove templates from the desktop too. No user has used them
  yet"); a session is logged freeform, the plan's training rotation is the
  one way to say what a day's workout is, and Lifts is renamed **Personal
  Bests** (skill bests plus lift PRs). **Missions have no Set Aside** ("Set
  Aside should not be a thing in the missions app"): no Give Up button and
  no tab; Delete removes a mission. Missions tabs show their names only.
- Related: DEC-0014, DEC-0017

### DEC-0027: Home replaces the Dashboard
- Status: APPROVED
- Proposed by: zac, 2026-10-16 · Approved by: zac, 2026-10-16
- Decision: "we can delete the dashboard section all together because they
  have all the same info basically." Home shows the greeting, Today's Focus,
  Upcoming and the level card, with no quick buttons and no date; Apps
  reaches everything else. Selecting MIA on Home opens the chat with her.
  The Dashboard app is retired everywhere (`RETIRED` in core/web_surfaces.py);
  its data endpoint keeps feeding Home.
- Related: DEC-0017, DEC-0025

### DEC-0028: The game layer, built in order
- Status: APPROVED
- Proposed by: claude, 2026-10-17 (Zac asked what would make MIA feel like living in a video game) · Approved by: zac, 2026-10-17 ("I love all of your ideas so lets take note of them and work on them in your recommended order")
- Decision: the ideas in `docs/GAME_LAYER.md` are the game layer's plan.
  Build order: **1. Reward Shop** (spend credits on rewards you set),
  **2. Gear condition bars** (assets as equipment), **3. Boss battles**
  (big goals with an HP bar, starting with debts), **4. Real character
  stats** (from real data, ready for a smart watch); then buffs, the world
  map, questlines and seasons, the Chronicle, crafting, party/guild,
  sound, the watch health HUD and location quests as Zac picks them.
  Guardrails: never punishing (DEC-0014), health data stays on your own
  devices, no slot-machine patterns.
- Related: DEC-0014, DEC-0022, DEC-0024


### DEC-0029: Take Claude's Project ALICE picks
- Status: APPROVED
- Proposed by: claude, 2026-10-17 (`docs/future/PROJECT_ALICE_REVIEW.md`, Q-0017) · Approved by: zac, 2026-10-17 ("I want to take your recommended features from Alice")
- Decision: build, in order: (1) **What I Used**: MIA picks memories by
  relevance and shows the ones she used under each answer, each one
  fixable or forgettable; (3) **remembering at the right moment**
  through the communication gate; (2) **one conversation everywhere**
  (desktop, phone, glasses); (7) **one personality guide** for every
  word MIA writes. Using the PC's model from the phone stays DEC-0022.
  Vision ("what am I looking at") and hands-free glasses voice wait on
  the glasses (`docs/EXPANSION_AUDIT.md` §2: the glasses' web apps have no
  camera; photo capture goes through Meta's Device Access Toolkit in the
  phone app, explicit capture only).
- Related: DEC-0014, DEC-0022

### DEC-0030: Expansion phases (homestead businesses, memory vault, contextual AI)
- Status: APPROVED
- Proposed by: claude, 2026-10-17, from ChatGPT's "MIA Expansion Audit" handoff (`docs/EXPANSION_AUDIT.md`) · Approved by: zac, 2026-10-17 ("Lets also sign off on that 6 phase dev plan")
- Decision: phases in order: A. contextual AI (DEC-0029, then DEC-0022);
  B. crafting recipes end to end on the existing workshop stores
  (recipe → inventory check → shopping list → receive → build → photos →
  actual profit); C. quotes, customers and orders, portfolio; D. grow lab
  (crop batches, greenhouse readings with your own safe ranges, warn
  only, experiments); E. memory vault on the PC after the phone↔PC link
  (verify before ever offering to remove from the phone, never auto-
  delete); F. glasses camera via the Device Access Toolkit. A and B start
  now (A approved, B is the handoff's suggested first demonstration).
- Related: DEC-0022, DEC-0028, DEC-0029

### DEC-0031: Show-off mode runs on your own MIA, private things hidden
- Status: APPROVED
- Proposed by: zac, 2026-10-17 ("MIA show off for my friends") · Approved by: zac, 2026-10-17 ("We will build it for my real profile")
- Decision: "show off for my friends" starts a scripted, narrated tour of
  MIA's abilities on the person's **real** profile. For the tour, money,
  the journal, memories, health and people's details are hidden on every
  screen it opens (and anything Talk would say about them). Next / Back /
  Stop at every step; never an LLM-written script. Notes:
  `docs/future/SHOW_OFF_MODE.md`.
- Related: DEC-0014, DEC-0029

### DEC-0032: The rest of the game layer: questlines, kitchen blueprints, world map, party, sound, location quests
- Status: APPROVED
- Proposed by: claude, 2026-10-17 ("What's next?" list) · Approved by: zac, 2026-10-17 ("Lets start and 1 and build 1-6")
- Decision: build DEC-0028's ideas 6, 7, 9 (kitchen half), 10, 11 and 13.
  How Claude built them (Zac can change any of these):
  questlines are chains of missions with no countdowns, and a started one
  stays yours after its season; the world map clears ~2 km tiles from
  places you really reached (trip arrivals, finished trips, photo GPS,
  "I'm Here"), never from planned ones; the leaderboard is opt-in per
  person and counts wins only (never money, never misses); sounds are on
  by default and MIA's spoken lines are off by default; location is
  only checked on the device, only while MIA is open, only after the
  person switches it on, and arriving asks before doing anything.
  Notes: `docs/GAME_LAYER.md`.
- Related: DEC-0014, DEC-0028

### DEC-0033: A Security app for home cameras, local network only
- Status: APPROVED
- Proposed by: zac, 2026-10-18 ("an app for Security or Smart Home where i can monitor camera feeds") · Approved by: zac, 2026-10-18 (no cameras yet; "Cameras first, no HA")
- Decision: a Security app (grown-ups only) shows home cameras live:
  a still picture from the camera's own address where the brand has one,
  else one frame at a time from its RTSP stream through ffmpeg. MIA only
  ever talks to addresses inside the home network; camera passwords stay
  on the device and are never shown again or put in an action's record.
  Cameras are bought to fit: local-stream brands (Reolink first), not
  cloud-only ones. Lights, locks and the thermostat come later through a
  local Home Assistant. Notes: `docs/SECURITY_CAMERAS.md`.
  Amended 2026-10-18 (Zac: "the cameras … stay on the wifi that the pc
  is connected to and then still be able to remotely access it all from
  the phone"): the PC owns the cameras; a phone linked to it (DEC-0022's
  link, Tailscale when away) shows them through the PC, and can add,
  change and remove them there.
- Related: DEC-0015, DEC-0022

### DEC-0034: The insurance check-up
- Status: APPROVED
- Proposed by: zac, 2026-10-18 (`docs/future/IDEAS.md` #1: "compare my insurance and help me save with a better plan") · Approved by: zac, 2026-10-19 ("then do 5")
- Decision: an Insurance app (grown-ups only, household data): your
  policies with their premium, renewal date, deductible and coverage
  (typed in, or read from the policy's PDF or a photo, for you to check);
  what's worth a look, said as questions (a renewal coming, a price that
  rose, full coverage on an older car, a low deductible, no bundle); a
  heads-up about 45 days before each renewal through the communication
  gate; quote requests MIA drafts for you to send; the quotes you get back
  compared line by line against what you have, so a cheaper quote that
  covers less says so; switching as a mission (no gap in coverage) and the
  saving recorded as a money win. MIA never sends, never fills in an
  insurer's website, never pulls prices from anywhere, and isn't a
  licensed agent: it compares what you collect and you decide.
- Related: core/insurance.py, core/insurance_actions.py, web/insurance.*,
  `docs/future/IDEAS.md`

### DEC-0035: Passwords: a vault only your master password opens
- Status: APPROVED
- Proposed by: zac, 2026-10-20 ("a password/login manager as a feature for MIA too for all my different login details") · Approved by: zac, 2026-10-20 (the same request)
- Decision: a Passwords app (grown-ups only, the person's own data) with
  its own master password, separate from the MIA sign-in. One random
  vault key, kept twice: sealed (AES-256-GCM) with a key made from the
  master password and with one made from a recovery code shown once
  (scrypt for both). Each login is encrypted on its own, title included.
  Unlocked only in memory, it locks itself after 5 minutes unused; wrong
  guesses make you wait longer each time. MIA's assistant never sees a
  password: no tool reads one, and none ever appear in an action's
  record, the history, the undo log, Life State, the glasses or the logs;
  a password leaves MIA only on Show or Copy, one at a time. Phone and PC
  sync it still encrypted, only when they hold the same vault. Import
  from Chrome, Edge, Firefox, Bitwarden, 1Password, LastPass; a strong-
  password generator; reused and weak passwords pointed out.
- Honest limits: home-built on standard parts (the `cryptography`
  library), not independently audited like Bitwarden or KeePass; no
  autofill in other apps yet (an Android autofill service is the next
  step). Forgetting both the master password and the recovery code
  loses the vault: by design, nobody can get in.
  **Autofill built (claude, 2026-11-09):** the phone app is an Android
  autofill service (`MiaAutofillService.kt`, `AutofillActivity.kt`): a
  sign-in anywhere offers "Fill from MIA"; the vault is unlocked with the
  master password if it isn't open, the person picks a login (sites by
  host, apps by package, `core/password_autofill.py`, titles only), and
  only that password is read, once, into the box. Nothing saved from it.
- Related: core/password_vault.py, web/passwords.*, server/app.py
  (`/api/passwords/*`), core/sync.py (`password_vault.json`)

### DEC-0036: Homestead goods: batches, freshness, market day, labels
- Status: APPROVED
- Proposed by: claude, 2026-10-21 (Zac: "the business side ... crafting recipes and inventory management for things like the woodworking business or the homestead bakery") · Approved by: zac, 2026-10-21 ("build the bakery and we will fix later if needed"; sells at a mix of stand, market and orders; Kentucky's home-based processor rules)
- Decision: the Workshop's recipes grow into anything the household
  makes in batches (hot honey, salve, sourdough), on the same loop and
  stores (Materials, Jobs, Products, Ledger), never a second system:
  a recipe says what one batch makes ("12 jars"); ingredients in kitchen
  units (g, cup, tsp...) convert to the unit the stock is kept in when
  they measure the same thing (weight to weight, volume to volume); cost
  per piece; each finished batch is stock with its made date and a
  sell-by (the recipe's shelf life), oldest sold first, leftovers tossed
  as a recorded loss; a market day (take goods, tap what sold on the
  phone, close the day: revenue, leftovers, profit, XP); labels printed
  from the person's own business name, address, statement, allergens and
  net amount, with the batch's date and the ingredients heaviest first.
  The concept (Zac, 2026-10-21) is an anime "system" running a homestead:
  MIA shows the resources a craft will use, from what to what, before
  you begin, and a sale's tally after.
- Honest limits: MIA prints what the person enters for their own rules
  and never says a product is legal to sell; it can't convert cups to
  pounds (no densities), it says so instead.
- Note (zac, 2026-10-21): the household's own goods stay within
  Kentucky's home-based processor rules: banana bread, cookies, breads,
  honey and the like (no infused honey or salves).
- Related: core/craft_recipes.py, core/units.py, core/craft_actions.py,
  core/web_craft.py, web/workshop.*, docs/HOMESTEAD_GOODS.md

### DEC-0037: Eggs, the greenhouse's harvests, wood goods and dry goods for sale
- Status: APPROVED
- Proposed by: claude, 2026-10-21 (`docs/future/IDEAS.md` #2-#5) · Approved by: zac, 2026-10-21 ("start working on chickens, microgreens and plant starts, small wood goods, and seasonings and spices / dry goods in jars")
- Decision: on homestead goods (DEC-0036), never beside it:
  - **Into stock** from anywhere that isn't a crafted batch (gathered,
    harvested, potted up), as a batch with its date and a cost each.
  - **Chickens**: a flock log (birds, eggs collected each day, feed
    bought, birds added or lost); lay rate, eggs a week and feed cost per
    dozen; **Carton** puts dozens into goods on hand at that cost, **For
    baking** puts eggs into Materials at what they cost, eaten at home is
    counted too. A web screen of its own (Chickens).
  - **The greenhouse's harvests**: a Grow Lab harvest (microgreens, the
    starts that are ready) goes into goods on hand, or into Materials
    when it's an ingredient (dried herbs for a blend).
  - **Wood goods and dry goods**: no new machinery; starter recipes to
    copy (cutting board, planter, spice and herb blends, mixes in a jar)
    that the person changes to their own.
- Honest limits: selling eggs and plants has its own rules; MIA keeps the
  person's notes and never says what's legal.
- Related: core/goods_actions.py, core/flock.py, core/grow_actions.py,
  core/goods_starters.py, web/flock.*, docs/HOMESTEAD_GOODS.md

### DEC-0038: Freedom: the way out, in numbers (Life Runway, slice E)
- Status: APPROVED
- Proposed by: zac, 2026-10-21 ("I need my finances monitored and a clear view of my daily/weekly/monthly progress in saving towards getting out of this factory ... a quick viewable display that helps me get through these shitty nights at work and even helps me estimate when I can reasonably work from home selling my homestead goods full time") · Approved by: zac, 2026-10-21 (the same request)
- Decision: a Freedom app (grown-ups only, the person's own plan): what a
  month of living needs (their number, else their spending's 3-month
  average), what the homestead earns a month (the business's profit,
  3-month average), the gap between them, and the freedom fund that
  covers the gap for a cushion of months plus the homestead builds still
  to pay for (Projects with a budget: greenhouse, coop, solar, root
  cellar). Saved so far (bank cash from Plaid, else their own number),
  the saving pace, and the estimated day it's reached; what moves the
  day (more saved a month, more homestead profit). Progress today, this
  week, this month. A shift readout (what tonight's shift buys: days of
  living, the step toward the fund). Their own reasons ("remember why",
  slice B) on the same screen. Every number says where it came from;
  the date is an estimate and says so.
- Honest limits: transfers between your own accounts can look like
  spending until the bank sync sorts them; the estimate assumes the last
  three months' pace continues; MIA isn't a financial adviser.
- Related: core/freedom.py, web/freedom.*, core/why_graph.py,
  core/homestead_costs.py, docs/COGNITIVE_EXTENSION_PROPOSAL.md (slice E)

### DEC-0039: MIA knows her own model (the intelligence spec's first slice)
- Status: APPROVED
- Proposed by: zac, 2026-10-21 (`docs/specs/INTELLIGENCE.md`; the phone answered "What AI model are you using?" with "I don't have that kind of technical information") · Approved by: zac, 2026-10-21 (the spec's own first vertical slice)
- Decision: which model answers is asked of the runtime (Ollama's
  /api/show, /api/ps, /api/version; llama.cpp's /props; the home
  computer's /api/model/info), each fact saying where it came from, and
  the Assistant answers it in code (`get_model_info`, a direct lookup),
  never from the model's guess.
- Related: core/model_registry.py, core/assistant_self_actions.py,
  server/app.py (/api/model/info), docs/INTELLIGENCE_AUDIT.md

### DEC-0040: Business OS, first increment: the obligations calendar
- Status: APPROVED
- Proposed by: claude, 2026-10-21 (`docs/BUSINESS_OS_AUDIT.md` section 7, from Zac's `docs/specs/BUSINESS_OS.md`) · Approved by: zac, 2026-10-21 ("Lets begin")
- Decision (if approved): one store for tax and compliance obligations
  (authority, what, entity or activity, period, due date, the rule and
  its official source with a verified date, status, proof, next action);
  reminders at 90/60/30/14/7 days, on the day and overdue, through the
  communication gate and on the Calendar; a Compliance screen. Starts
  empty; a starter list of obligations *to verify* is offered as
  unverified tasks with their official sources, never as confirmed law.
  Needs from Zac: the real addresses, how each activity is owned, and
  whether taxes are filed jointly.
- Related: docs/BUSINESS_OS_AUDIT.md, docs/specs/BUSINESS_OS.md

### DEC-0041: Intelligence, next increments: capability registry, then docs retrieval
- Status: APPROVED
- Proposed by: claude, 2026-10-21 (`docs/INTELLIGENCE_AUDIT.md` section 5) · Approved by: zac, 2026-10-21 ("Lets begin")
- Decision (if approved): a capability registry built from the code
  (apps, tools, action kinds, status and limits; a test fails when a
  feature has no entry) answering "what can you do?" / "can you…?"
  truthfully; then retrieval over MIA's own docs (decisions, current
  state, specs, guides) answering "how does X work?" with the passage
  and its file.
- Related: docs/INTELLIGENCE_AUDIT.md, docs/specs/INTELLIGENCE.md

### DEC-0042: Business OS, the rest of the plan
- Status: APPROVED
- Proposed by: claude, 2026-10-21 (`docs/BUSINESS_OS_AUDIT.md` section 7) · Approved by: zac, 2026-10-21 ("OK to both of those")
- Decision: after the obligations calendar, in order: transaction kinds
  and own-account transfers never counted as income, workshop sales
  matched to their deposit so they count once, edit history kept (P0-2);
  legal entities vs. activities (P0-3); then P1 (deductions with
  evidence and review states, receipt ↔ transaction matching, email
  notices, accountant exports), P2 and P3 as the audit lists, each
  increment tested before the next.
- Related: docs/BUSINESS_OS_AUDIT.md

### DEC-0043: Intelligence, the rest of the plan
- Status: APPROVED
- Proposed by: claude, 2026-10-21 (`docs/INTELLIGENCE_AUDIT.md` section 5) · Approved by: zac, 2026-10-21 ("OK to both of those")
- Decision: in order: code retrieval (symbols and docstrings, cited by
  file; never data/ or config/), "why did that fail?" from the log and
  the action history, multi-step turns (reads freely, changes only as
  proposals), and the dev workflow (MIA writes proposals for Claude;
  MIA never changes her own code).
- Related: docs/INTELLIGENCE_AUDIT.md

### DEC-0044: One system, not a collection of apps
- Status: PARTLY REVERSED by DEC-0045 (zac, 2026-10-24): the five-places frame, Presence as Home and the World/Path/System hubs are undone; context in every turn stays
- Proposed by: zac, 2026-10-21 (Chat's handoff, `docs/specs/UX_SYSTEM.md`: "MIA ... feels like a collection of apps instead of a second smarter and more organized consciousness") · Approved by: zac, 2026-10-21 (the same request)
- Decision: navigation by intent: Presence, Conversation, My Hero's
  Path, World, System, then the person's pinned apps (every app stays
  reachable through World); Presence synthesizes what matters now across
  everything, each item with why, whether it's a fact, a deadline or a
  suggestion, and its next useful action; then context in every turn,
  objectives across modules with proposed plans, and verification after
  every change (`docs/UX_SYSTEM_AUDIT.md` section 4). One engine; no
  device gets its own logic. MIA never claims awareness she doesn't have.
- Related: docs/UX_SYSTEM_AUDIT.md, docs/specs/UX_SYSTEM.md

### DEC-0045: The apps stay the layout; the smarts go into MIA
- Status: APPROVED
- Proposed by: zac, 2026-10-24 · Approved by: zac, 2026-10-24 ("I dont like how we tried to fix MIA from just being a collection of apps. It was better before and I think that the old form was better. I really just wanted to fix MIAs feel of being a smart AI capable of using all those apps without the user digging through everything and her being more intuitive")
- Decision: the frame goes back to how it was before DEC-0044: the
  sidebar of the person's apps, the phone's Home and Apps bar, Home with
  Today's Focus and Upcoming. The five places, Presence as Home and the
  World / My Hero's Path / System pages are removed. What stays, and
  where the work goes now, is MIA herself: every question carries the
  person's world (`core/presence.py` `context_lines`: their goal and
  why, active missions, what needs them now), she knows what she can do
  (DEC-0041), and she works the apps for the person by voice and in
  Talk so they don't have to dig. A change to the layout itself is
  Zac's call, asked first, never part of a handoff about something else.
- Related: DEC-0044, docs/UX_SYSTEM_AUDIT.md (kept as history)

### DEC-0046: MIA as Game Master, and work as a dungeon you loot
- Status: APPROVED
- Proposed by: zac, 2026-10-27 (MIA as "my personal kind of dungeon master for playing the game of life": turning real-life trouble, like coming in unstocked after another shift, into the game instead of the negative way of thinking about it) · Approved by: zac, 2026-10-27 ("Lets create it. Then i could treat work like a dungeon that I visit and loot every day to stack resources until I can advance to the next dungeon and track my resource gain with Plaid ... Overtime can be boss battles that gain me increased loot. We can do a projected loot thing based on my hourly pay and overtime pay too")
- Decision: **Game Master mode** in Talk ("GM this", "game master",
  "make it a game", or the fourth answer when MIA asks what kind of
  support someone wants): she says plainly that the trouble is real, then
  frames it as the game from facts built in code (`core/game_master.py`):
  the hard-mode modifier's game name, what clearing it earns, the day's
  run, the loot, the next dungeon. She offers one quest ("make it a
  quest" → a HARD mission with its reward). Other people are characters,
  never villains, never named; she never invents loot, XP or wins.
  **The Dungeon** (`core/work_dungeon.py`, `web/dungeon.html`): a job is a
  dungeon, a shift a run, cleared or planned; hard-mode modifiers (Bare
  Shelves, Thin Party, Supply Raid...) add XP and are kept as a plain
  dated record, nobody's name, for if the person ever raises it at work;
  loot is gross pay with overtime by the pay week, a run with overtime is
  a boss whose bonus is the overtime premium; projected loot (week,
  month, year at this pace); banked loot is the paychecks from the bank
  (Plaid imports, matched by the paycheck's words), which also teach the
  take-home share; the next dungeon is the Freedom plan. Personal store,
  never a child's (money). Non-punitive: a missed planned run costs
  nothing.
- Related: DEC-0028 (the game layer), DEC-0038 (Freedom), DEC-0014

### DEC-0047: How missions work (the loop, adventures, real-gain rewards)
- Status: APPROVED
- Proposed by: claude, 2026-10-27 (from Zac's loop / adventure idea) · Approved by: zac, 2026-10-27 ("Take note of all your suggestions because I like them all", and his answers to the six questions)
- Decision: the mission system in `docs/MISSION_SYSTEM.md`. Loop missions
  appear automatically from what recurs; adventures are proposed from the
  day's project (guild quests, ranks, rank-up trials). A mission completes
  by evidence, a tap, or telling MIA. Rewards are what's actually gained
  (the finished craft, the recipe unlocked, the pay), with XP, ranks and
  titles beside them. No cap on missions (unprompted messages still go
  through the gate). Sunday morning check-in: last week's recap and this
  week's planned missions. A missed loop day shows plainly as nothing
  earned and the week's share cleared, with nothing taken away. Also
  approved to build: pattern noticing, titles, an emergent class, New
  Game+, the Codex, rest as camp, party quests, quarterly seasons,
  cutscenes, rare finds from real milestones only.
- Related: DEC-0014, DEC-0028, DEC-0046, docs/MISSION_SYSTEM.md

### DEC-0048: User Sync, and a design audit before more features
- Status: APPROVED (to plan; not built)
- Proposed by: zac, 2026-10-27 · Approved by: zac, 2026-10-27
- Decision: (1) **User Sync** (`docs/USER_SYNC.md`): handing MIA to a new
  person starts a deep getting-to-know-you conversation that fills their
  loop, first missions, garage, kitchen, workouts and goals, each record
  confirmed; then MIA stays curious and surveys what's working, switching
  features on and off to suit them. The person signs in to confirm it's
  them; their data is their own. (2) **A design audit**: Zac, "I have
  just kind of thrown my every idea at you to build her brain but not
  really worried about the design and flow of utilizing MIA or the apps
  pages and layouts". Every function and page gets audited for how it's
  organized and laid out to be the most intuitive, easy to use and easy
  to read, and the organization is agreed with Zac (and Muse) before the
  changes; the layout of the apps stays his call (DEC-0045).
- Related: DEC-0045, DEC-0047, docs/USER_SYNC.md

### DEC-0049: The Fix-It Log, and three tiers of self-improvement
- Status: APPROVED
- Proposed by: zac, 2026-10-27 · Approved by: zac, 2026-10-27 ("Yes, build the failure log first and go with your recommendations")
- Decision: MIA records where she stumbles (`docs/FAILURE_LOG.md`):
  what the person says (corrections, reports, 👎) and what she can see
  (tool errors, the model down, no tool matched, the right tool offered
  but ignored, rephrasing, a quick undo, slow answers, broken pages);
  each person's own, never private turns, redacted. Grouped into
  ranked issues (Apps → Fix-It Log; "what's been going wrong?") and a
  fix report Claude reads on the PC. Tier 1: she learns phrasings
  herself only after the person says yes. Tier 2: settings are asked
  first. Tier 3: she never changes her own code; each issue becomes a
  failing test and bench case first, then the fix, full suite and bench
  green, Zac approving. Built before the design audit (DEC-0048) so the
  audit starts from real evidence. (Amended by DEC-0058, 2026-10-30:
  tier 3 now reads "she never changes production without Zac's
  approval"; changes are made and tested in the isolated lab.)
- Related: DEC-0048, docs/FAILURE_LOG.md

### DEC-0050: She talks like a person; User Sync defaults; quiet hours; the EULA's facts
- Status: APPROVED
- Proposed by: claude, 2026-10-27 (`docs/BODY_AND_RELATIONSHIP_PLAN.md` section 9) · Approved by: zac, 2026-10-27 ("Yes, go ahead with the I don't know fix … Yes to 3 and 4 off until set")
- Decision: (1) Only a how-to or teach-me question about MIA is held to
  her own docs; everything else is answered as a person (the person's
  context, her own knowledge, the offline reference packs when they
  match), never "I don't know what to do": one short question or two
  concrete offers instead; facts about the person's data still come only
  from their data. Verified on the PC's model with
  `tests/live_model_check.py` (PERSON_CASES) before it's trusted.
  (2) User Sync: voice and typing, in chapters over days, and Zac can
  run it too. (3) Quiet hours: off until each person sets them. (4) The
  EULA: MIA will eventually be offered to others; the business structure
  isn't decided yet, so the draft uses placeholders for the licensor and
  governing law and gets a lawyer's review before release.
- Related: DEC-0048, DEC-0049, docs/BODY_AND_RELATIONSHIP_PLAN.md

### DEC-0051: Kokoro is MIA's voice on the computer
- Status: APPROVED
- Proposed by: claude, 2026-10-29 (her voice is Piper's low-quality models plus a robotic ring/chorus effect) · Approved by: zac, 2026-10-29 ("log the Kokoro voice decision. Lets get her voice sounding premium")
- Decision: the home computer speaks with Kokoro-82M (Apache-2.0, offline,
  24 kHz), run locally; nothing leaves the machine. Piper stays as the
  fallback (Kokoro missing or failing) and for the phone and the later
  Pi. The robotic voice effect is off by default for Kokoro. A custom
  voice made just for MIA is a later step, not this one.
- Related: core/voice_manager.py, core/voice_catalog.py

### DEC-0052: MIA's reasoning: one owner per fact, answers that combine, findings, continuity
- Status: APPROVED
- Proposed by: claude, 2026-10-30 (`docs/REASONING_PLAN.md`), at zac's request ("the Brain is developing faster than the reasoning layer"; "it may need to call more than one tool to answer a more detailed question") · Approved by: zac, 2026-10-30 ("1. Yes … 3. 60 seconds is okay if necessary but faster is [preferable]")
- Answers: the order and step 1's data move (Freedom's hourly rate
  becomes the Dungeon's): yes. Time budget: up to 60 s on the PC when
  it's needed, faster preferred. Which findings may arrive unprompted
  (zac, 2026-10-30, "go with that"): told unprompted, through the gate:
  a bill due before pay with money short, upkeep due on a vehicle a trip
  uses, a deadline in a packed week, a cheaper insurance quote near
  renewal, goods passing best-by before market day. Only when asked (and
  quietly on Home): a meal missing an ingredient, overtime with training
  skipped, an unused subscription, a goal that hasn't moved, a build over
  budget. The first question plans: from
  Zac's own list, coming.
- Decision: in order: (1) one owner per fact, in
  `core/fact_owners.py` with a test (pay → the Dungeon, the week's timing
  → the Loop, repeating chores → recurring missions); (2) answers that
  combine: question plans in code for the commonest detailed questions,
  then a tool loop for the rest (results back to the model, up to N
  more lookups, changes only as proposals, every number checked against
  what was looked up, a time budget; N from the PC's bench); (3)
  findings across apps, worked out in code with evidence refs, the
  first ten listed in the plan; (4) conversation state (what it's about,
  what's open, a running summary); (5) the companion layer on top.
  Facts and arithmetic stay in code; the model chooses and phrases.
- Related: DEC-0043, DEC-0050, docs/REASONING_PLAN.md, docs/INTELLIGENCE_AUDIT.md

### DEC-0053: Looking things up online, when asked
- Status: APPROVED
- Proposed by: claude, 2026-10-30 (`docs/INTELLIGENCE_BENCHMARK.md` section 5: questions F4 to F6, "compare these three products", "is this still accurate?", "the legal requirements for this business activity in my state", can't be answered from MIA's records or offline packs) · Approved by: zac, 2026-10-31 ("Approve both as recommended" — via muse)
- Decision: MIA may look something up on the internet only
  when (a) the computer is online, (b) the question needs current or
  outside facts her records and offline packs don't have, and (c) the
  person asked, or agreed when she offered ("I'd need to look that up
  online. Want me to?"). What's sent is the search words only, never
  their records or anything personal. Every researched fact is said with
  its source and date, kept apart from her own reasoning, and never
  presented as a legal or tax ruling. Results aren't saved as facts
  about the person unless they ask. A local search engine they host
  (SearXNG) is preferred over a company's search API, so no account and
  no tracking; a hosted API is the fallback. Off on a child's account.
- Answers (zac, 2026-10-31): offer-then-search; SearXNG on this
  computer (a hosted search API stays the fallback).
- Related: DEC-0015 (offline-first), DEC-0052, docs/INTELLIGENCE_BENCHMARK.md

### DEC-0054: Remembering what you say you'll do, decide and want to try
- Status: APPROVED
- Proposed by: claude, 2026-10-30 (`docs/INTELLIGENCE_BENCHMARK.md` section 5: questions A6, E3, E6, E10, E14, E15 need things MIA doesn't record) · Approved by: zac, 2026-10-31 ("Approve both as recommended" — via muse)
- Decision: four kinds of note MIA picks up from normal
  conversation, never a form, each shown back for a yes before it's kept
  (Propose → Approve): a **commitment** ("I promised Sam I'd fix his
  gate": who, what, by when), a **decision** ("we're going with the
  metal roof": what, why, about which project), an **idea** ("I should
  try selling honey": not acted on yet), and a **goal set aside** (a goal
  marked dropped, with the reason in their words). Each is the person's
  own (a personal store), with its date and the conversation it came
  from, editable and forgettable like memories. They answer "what did I
  promise?", "what did we decide about the roof?", "what ideas haven't I
  tried?", "what goals have I dropped and why?"; a commitment with a date
  can become a reminder. Also proposed, smaller: a best-by date on goods
  lots (so the "goods before market day" finding can work) and a
  "still using it?" mark on subscriptions (the unused-subscription
  finding).
- Answers (zac, 2026-10-31): all four kinds; ask before keeping each
  one (Propose → Approve, as in the decision text).
- Related: DEC-0052, core/user_memory_manager.py, docs/INTELLIGENCE_BENCHMARK.md

### DEC-0055: Active Training: one live workout session, reps counted by voice
- Status: APPROVED
- Proposed by: claude, 2026-10-30 (`docs/ACTIVE_TRAINING_PLAN.md`, from Zac's "MIA – Active Training System" spec; Zac: reps by voice for now, "I want MIA to count with the user") · Approved by: zac, 2026-10-30 ("1 yes, 2 count the pace, 3 yes, 4 yes but I will eventually go iphone and apple watch probably")
- Answers: phases 1 and 2 approved (the live session replaces the
  desktop's in-memory one and the web's separate timer); MIA counts the
  pace and the person confirms the total; rest starts by itself after
  each set, "skip rest" moves on; a watch through Health Connect first,
  and since Zac will likely move to an iPhone and Apple Watch, the
  wearable side sits behind one interface (Health Connect now, HealthKit
  later) and the phone app's workout part is kept thin, so an iPhone
  app can do the same with little new.
- Decision: one live workout session per person
  (`core/training_session.py`), shared by the PC, phone, glasses and
  voice, built on what exists: the fitness plan says what's prescribed,
  the session records what was actually done (each set's reps and how
  they were counted: said aloud, MIA's cadence confirmed, or told after),
  and finishing writes one `workout_manager` session, so XP, skills,
  stats, rewards, personal records and the fitness missions follow on
  their existing paths. No new event system. Changes are `training.*`
  action kinds; spoken controls are quick commands. It replaces the
  desktop's in-memory session and the web's separate timer. Camera
  counting, wearables and the glasses camera are later phases (section
  2's limits).
- Open choices for Zac: section 9 of the plan.
- Related: DEC-0014, DEC-0020, DEC-0052, docs/ACTIVE_TRAINING_PLAN.md

### DEC-0056: Universal Inspection
- Status: APPROVED
- Proposed by: zac, 2026-10-30 ("MIA — Universal Inspection System", architecture proposal) · Approved by: zac, 2026-10-30 ("I have 2 documents for you to implement back to back")
- Decision: MIA investigates a subject with every relevant authorized
  method, keeps every finding as evidence (source, time, confidence:
  CONFIRMED / HIGH / PROBABLE / POSSIBLE / UNKNOWN), correlates methods
  (agreement confirms, disagreement is kept and flagged), says what she
  couldn't determine and why, and reports (`core/inspection.py`,
  `docs/INSPECTION_AND_SELF_PLAN.md`). Methods carry a level: passive
  runs unasked; authorized, active and disruptive are asked first, and
  active scans stay on the person's own network. Never bypassing
  security, harvesting credentials or reading personal files. Built:
  phases 1-2 (the core, this computer, MIA herself); the rest in order.
- Related: DEC-0057, DEC-0058, DEC-0053

### DEC-0057: Self-Knowledge and Introspection
- Status: APPROVED
- Proposed by: zac, 2026-10-30 (the Master Development Handoff, Part 2) · Approved by: zac, 2026-10-30 (the same request)
- Decision: MIA's understanding of herself is derived from the running
  system, never a hand-written description: the `mia` inspection subject
  (code, decisions, capabilities, health, model) on top of the
  capability map (DEC-0041), her docs (`core/self_docs.py`), the model
  registry and the Fix-It Log. Next: a status per capability
  (implemented / partial / planned / unavailable here / malfunctioning,
  never claiming a planned one) and a weekly self-check through the
  communication gate. Verified, inferred and speculative findings kept
  apart.
  **Built 2026-11-08 (claude, engine):** `core/capabilities.capability_status(context, here)` gives every app a
  status: implemented, partial (a limit that says something isn't done *yet*, or a device it isn't on yet),
  unavailable here (a PC app on the phone, or one decided against on this device in work/parity.json),
  malfunctioning (it broke this week, from the Fix-It Log's page errors), and each decided-but-unbuilt parity gap
  as planned; a limit that is a boundary by design ("she never files your taxes") is kept as `limit`, not counted
  against her. Evidence is "verified" (code and decided records) or "inferred" (what broke), never mixed.
  `status_summary()` says it, never calling a planned piece working; the weekly self-report (Sundays, through
  the gate) ends with "My apps: N working, N partly, N planned" and anything that broke.
  **On a screen 2026-11-08 (claude, design session):** About MIA's "How Her Apps Are Doing Here" (core/web_about.apps_health:
  a count per status, then what isn't simply working, broke-this-week first and said as inferred; the page asks for the
  device it's on). Two stale limits corrected on the way: Diagnostics and Settings have web screens, so their limits now
  say their deliberate boundaries instead of "no web screen yet".
- Related: DEC-0041, DEC-0043, DEC-0049, DEC-0056

### DEC-0058: Self-Development: an isolated lab, proposals only
- Status: APPROVED
- Proposed by: zac, 2026-10-30 (the Master Development Handoff, Part 3: autonomy PROPOSE, environment PC, testing software and simulation); written up by claude (`docs/INSPECTION_AND_SELF_PLAN.md` section 6) · Approved by: zac, 2026-10-30 ("I approve the updates and want the changes we stated")
- Answers: stages 2-3 approved; DEC-0049 tier 3 now reads "she never
  changes production without Zac's approval"; the lab lives on this PC
  until there's a Pi; Claude Code writes the lab's code, MIA proposes
  and checks.
- Decision: move from the ROADMAP's self-modification stage 1
  to stages 2-3: MIA proposes improvements (from the Fix-It Log,
  introspection and the benchmarks); the code is written and tested in
  an isolated lab (a separate git worktree with made-up data and no
  credentials), each change with a failing test first, the full suite
  and the benches green; a proposal (branch + report) reaches production
  only by Zac's approval (a merge, the suite again, `git revert` to roll
  back); the lab can't touch its own safeguards (a protected-path list
  kept outside its reach).
- Conflicts to resolve: DEC-0049 tier 3 ("she never changes her own
  code") would become "never changes production without approval";
  DEC-0015 has no Pi yet, so the lab shares this PC with production.
- Open choices for Zac: approve stages 2-3; the lab on this PC until
  there's a Pi; Claude Code as the lab's coder (recommended) or her local
  model.
- Related: DEC-0043, DEC-0049, DEC-0057, docs/ROADMAP.md (Self-Modification)

### DEC-0059: The glasses go through the phone app's toolkit, not a Web App
- Status: APPROVED
- Proposed by: zac, 2026-11-01 · Approved by: zac, 2026-11-01 ("I think we will just do the phone app toolkit")
- Decision: MIA reaches the Meta Ray-Ban Display through Meta's Device
  Access Toolkit in MIA's Android app (Display, Inputs, Speech, camera,
  Voice Invocations...), which replaces the Web App route of DEC-0016: no
  Tailscale Funnel, no public address, no glasses-only link. The engine
  keeps deciding what the glasses show (`core/glasses.py`), as DEC-0013
  asks; the phone app draws it. `web/glasses.*` stays the design preview
  in the browser while the native surface is built.
- Related: DEC-0016 (its route, superseded), DEC-0029, DEC-0030 (phase F), DEC-0055, DEC-0056

### DEC-0060: A tap on the glasses opens MIA, not "Hey Meta"
- Status: APPROVED
- Proposed by: zac, 2026-11-02 · Approved by: zac, 2026-11-02 ("It feels weird asking one AI to open My AI. The tap feels right for now.")
- Decision: a tap on the glasses is how MIA opens, for now. With her closed
  it brings her back; with her showing it selects. "Hey Meta, start MIA" is
  not the way in: the code stays, but chasing it with Meta isn't a priority.
- Related: DEC-0059

### DEC-0061: Fixed artwork for the glasses may be hosted publicly
- Status: APPROVED
- Proposed by: claude, 2026-11-02 · Approved by: zac, 2026-11-02 ("yes host the artwork publicly so she gets her orb and other designs")
- Decision: Meta's display only loads images from public `https` addresses,
  so MIA's orb and other fixed designs for the glasses live at one. Artwork
  only: never a person's data, and nothing MIA generates about them. This
  narrows DEC-0059's "no public address", which still holds for MIA herself.
  `tools/glasses_art.py` draws the orb.
- Related: DEC-0059, DEC-0002, DEC-0023

### DEC-0062: Her face is a Web App, her brain stays on the phone, joined by a sealed relay
- Status: APPROVED
- Proposed by: claude, 2026-11-02 · Approved by: zac, 2026-11-02 ("Go with the relay. If they have to take turns we have to make it appear seamless like one app working instead of 2.")
- Decision: to give the glasses MIA's real look, what you see is a Web App
  whose page is public but holds no data, and the phone app keeps the engine
  and whatever needs the toolkit. They talk through a small public relay
  that the phone connects out to, encrypted with a key only the phone and
  glasses hold, so MIA opens no address to the internet. It must feel like
  one app: if the two have to take turns on the display, the handoff can't
  show. This changes DEC-0059's route for the display only. Nothing personal
  crosses until a test page has proved it on the real glasses and the
  security review is done.
- Update, 2026-11-02: the gate passed (four reviews, then the tests on the
  real pair), and Zac approved read-only Home only ("yes start with read-only
  Home information"). Money, accounts and changes stay off; each widening is
  his call.
- Related: DEC-0059, DEC-0060, DEC-0061, DEC-0002

### DEC-0063: Her icon opens her; a tap makes her listen
- Status: APPROVED
- Proposed by: claude, 2026-11-02 · Approved by: zac, 2026-11-02 ("I like opening her from the icon and a tap making her listen")
- Decision: MIA opens from her icon on the glasses, as the Web App of
  DEC-0062. A tap on the glasses makes her listen, with no screen of its
  own. The phone can't open a Web App (tested: the deep link only works from
  the glasses' QR scan), so the phone app no longer draws on the glasses,
  which keeps her one app. This replaces DEC-0060's tap to open.
- Related: DEC-0060 (its tap to open, replaced), DEC-0062

### DEC-0064: Everyday actions through the sealed relay
- Status: APPROVED
- Proposed by: claude, 2026-11-02 · Approved by: zac, 2026-11-02 ("Yes, approve and build")
- Decision: let the glasses make a short list of everyday, undoable changes
  through the relay, using one-time references the phone hands out, so the
  page can never name its own action (`docs/GLASSES_RELAY_PLAN.md`, the fifth
  review). The list: task.done, routine.log, grocery.check, objective.tick,
  fitness.step, fitness.training_done, fitness.food, meal.prep_done,
  maintenance.done. Left off for now: meal.cook (it takes from the pantry),
  mission.complete (it pays out), the live workout, anything with money.
  Garage and Greenhouse join `HOME_APPS` so their Done works. User Sync's
  Money topic stays off the relay.
- Related: DEC-0062

### DEC-0065: Claiming missions, I Made This and the live workout from the glasses
- Status: APPROVED
- Proposed by: claude, 2026-11-02 · Approved by: zac, 2026-11-02 ("Yes, allow both"; next apps: Workout and Missions)
- Decision: `mission.complete`, `meal.cook` and the live workout's
  `training.*` kinds join the relay's one-time references (DEC-0064). During
  a live workout, Next set, Skip rest, Skip, Pause and Resume take one press:
  the press is the approval, since a second gesture per set gets in the way.
  Start and Finish still ask. Everything stays undoable on the phone.
- Related: DEC-0062, DEC-0064

### DEC-0066: Every designed screen on the glasses, money included
- Status: APPROVED
- Proposed by: zac, 2026-11-03 · Approved by: zac, 2026-11-03 ("I want to set it up to handle money ... instead of configuring it to handle it properly"; "the functionality it has and the designs for all the pages need to be accepted and implemented as designed")
- Decision: the phone stops cutting the glasses down to a list of apps and
  stops blanking money: every app the engine puts on the glasses shows as
  designed, Budget, Freedom and Rentals included. Her question buttons and
  the welcome's ideas run a Talk turn, but only for a question the engine
  offered; the page can't send its own words. Still off the relay: free
  Talk, raw html, the words heard, User Sync's money topic (DEC-0064), and
  any change not offered by reference.
- Related: DEC-0062, DEC-0064, DEC-0065

### DEC-0067: Phase 1 of the personality and ecosystem plan, and four choices
- Status: APPROVED
- Proposed by: claude, 2026-11-03 · Approved by: zac, 2026-11-03 ("yes approve all five, start phase 1")
- Decision: from `docs/PERSONALITY_AND_ECOSYSTEM_AUDIT.md`:
  1. Phase 1: device-aware answers (`core/response_composer.py`: glasses,
     phone, PC), one personality in `core/personality.py`, measured by the
     conversation corpus (`tools/conversation_check.py`).
  2. `MIA_VOICE.md` rewritten for the Companion personality (natural humor,
     independent; DEC-0014 kept; honest about being an AI).
  3. GitHub Issues for tracking work, not Linear or Notion.
  4. Native turn traces before Langfuse.
  5. On the glasses, one short model call may write the spoken version of a
     long answer, if it's needed and stays under about 2 seconds.
  The action path's prompt and tool calling stay as they are.
- Related: DEC-0014, DEC-0029, DEC-0044, DEC-0052, DEC-0063

### DEC-0068: MIA-DII builds on the repo as the one source of truth
- Status: APPROVED
- Proposed by: claude, 2026-11-03 · Approved by: zac, 2026-11-03 ("yes approve all three, start step 1")
- Decision: Tasks become files (`work/tasks/`), with an append-only activity log, and the
  orchestration loop extends `core/dev_lab.py`. No new database and no
  orchestration framework. (`docs/DEV_ECOSYSTEM_AUDIT.md`.)
- Related: DEC-0058, DEC-0067

### DEC-0069: Six permission tiers for development agents
- Status: APPROVED
- Proposed by: claude, 2026-11-03 · Approved by: zac, 2026-11-03 ("yes approve all three, start step 1")
- Decision: Read, Propose, Experiment, Review, Approve, Deploy (`docs/DEV_ECOSYSTEM_AUDIT.md`
  section 8). Approve is Zac's only; secrets and protected paths are never in
  an agent's context; a reviewer is never the author.
- Related: DEC-0058, DEC-0067

### DEC-0070: The MIA-DII MVP: steps 1 to 5, Claude Code and Ollama
- Status: APPROVED
- Proposed by: claude, 2026-11-03 · Approved by: zac, 2026-11-03 ("yes approve all three, start step 1")
- Decision: Tasks, activity and evidence, the agent registry and loop, independent
  review, the dashboard. Codex and Copilot join at step 6, once installed and
  signed in on the PC.
- Related: DEC-0058, DEC-0067

### DEC-0071: Three things the development platform has to get right
- Status: APPROVED
- Proposed by: zac, 2026-11-03 · Approved by: zac, 2026-11-03 ("Three things I really want us to get right")
- Decision:
  1. **MIA has independent inspection authority.** She inspects the actual
     repository, running services, dependencies, logs and integrations
     herself, and finds where the documentation and reality disagree,
     instead of reporting what Claude tells her.
  2. **Every agent shares one development history.** Every task, decision,
     code change, review, failure and successful experiment becomes part of
     the development knowledge base.
  3. **Agents may disagree, and a disagreement is resolved, never dropped.**
     A reviewer's objection is recorded and must be answered, by a change or
     a reason, before approval; a later approving review doesn't erase it.
     (Built 2026-11-03: `tools.work resolve`, enforced at approve.)
  Future: **MIA's Development Evolution Timeline** on the dashboard:
  capabilities acquired, models optimized, benchmarks improved, bugs
  eliminated, milestones, tools integrated, skills, performance over time.
- Related: DEC-0056, DEC-0057, DEC-0068, DEC-0069


### DEC-0072: Developmental Independence is a standing objective
- Status: APPROVED
- Proposed by: chatgpt, 2026-11-03 (H-0080) · Approved by: zac, 2026-11-03 (by pasting it, COLLABORATION.md rule 1)
- Decision: MIA's development ecosystem exists to cultivate her capabilities,
  not create permanent dependencies: the council (Claude Code, Codex,
  Copilot, ChatGPT) teaches her, and success is measured by how much she can
  do without it. Three dimensions stay separate (intelligence, development,
  operational autonomy); advancing in one never grants permissions in
  another; independence never means unrestricted access or unquestioned
  confidence; stages (Observer, Apprentice, Contributor, Developer,
  Independent) come from demonstrated competence. A long-term objective,
  not an instruction to start autonomous self-modification. How to build it:
  `docs/DEVELOPMENTAL_INDEPENDENCE_REVIEW.md`, DEC-0073 to DEC-0078.
- Related: DEC-0058, DEC-0068 to DEC-0071

### DEC-0073: The Development Knowledge Vault is work/knowledge/
- Status: APPROVED
- Proposed by: claude, 2026-11-03 (review section 4.1) · Approved by: zac, 2026-11-04 ("Approve and i think in the repo and on the pc")
- Decision: one markdown entry per piece of knowledge (method, decision,
  implementation, failed experiment, debugging, test procedure, security
  finding, lesson), each with refs to the task, commit and events it came
  from (none, refused), versioned by git and superseded rather than edited.
  Written by a retrospective step after each task (the local model,
  marked derived) and from the lab coders' method traces; searched by
  `core/self_docs.py` and put in a role's prompt before it works or
  reviews. Not the photo Memory Vault, and never personal.
- Related: DEC-0071 point 2 (T-0021), DEC-0041

### DEC-0074: MIA's own coder, learning by shadow attempts
- Status: APPROVED
- Proposed by: claude, 2026-11-03 (review sections 3.3, 4.3) · Approved by: zac, 2026-11-04 ("Approve and i think in the repo and on the pc")
- Decision: MIA codes through Codex's local mode on qwen3-coder:30b
  (`codex exec --oss --local-provider ollama`, sandboxed to the lab), no
  account needed. While a council agent works a task, she works the same
  task from the same commit in a second lab worktree; the suite and the
  reviewers grade both; her misses become her lessons. A shadow attempt
  never merges.
- Related: DEC-0058, DEC-0069, DEC-0072

### DEC-0075: Independence measured per skill, from evidence
- Status: APPROVED
- Proposed by: claude, 2026-11-03 (review section 5) · Approved by: zac, 2026-11-04 ("Approve and i think in the repo and on the pc")
- Decision: a ledger of skills in the three dimensions, computed every time
  from the activity log and the lab (never stored, so never edited), with
  each skill's success rate and its 90% lower bound over the latest 30
  outcomes, her calibration, and a stage per skill. The ledger proposes a
  promotion, Zac confirms it, a drop demotes by itself. A stage never
  changes a permission tier. The ledger, runner, review and agent rules
  join the lab's protected list, so she can't grade herself.
- Related: DEC-0069, DEC-0072

### DEC-0076: Missions: the council runs by itself, inside a scope and a budget
- Status: APPROVED
- Proposed by: claude, 2026-11-03 (review section 6.1), for Zac's "set the council on the mission to develop MIA and let them run at it autonomously" · Approved by: zac, 2026-11-04 ("Approve and i think in the repo and on the pc")
- Decision: a mission (`work/missions/`) is a goal, a scope (the files it
  may change, checked in code at the lab's check), a budget (tasks, hours,
  calls per provider) and its roles. A runner proposes tasks inside the
  scope, works them through the loop and two reviews one writer at a time,
  runs MIA's shadow attempts alongside, and stops at Your Turn, a usage
  limit (waits), the budget, the scope or protected list, a Stop button or
  `work/STOP`. It never approves: a merge stays Zac at the keyboard.
- Related: DEC-0058, DEC-0069, DEC-0071

### DEC-0077: The council chat in the dev window
- Status: APPROVED
- Proposed by: claude, 2026-11-03 (review section 6.3), for Zac's "communicate with them all in a group chat style in the dev environment" · Approved by: zac, 2026-11-04 ("Approve and i think in the repo and on the pc")
- Decision: one conversation in the window that Zac and every agent post
  into; @name asks one member (read-only, as reviewers are), @mia answers
  from her inspection and knowledge; the runner posts its progress and
  questions. A chat message never approves, settles in Zac's name, changes
  a permission or starts work outside a mission.
- Zac's choice (2026-11-04): **both**. The repo keeps the shared copy,
  `work/council.jsonl`, redacted, for every council member and cloud
  session; this PC keeps the full one in `data/dev/` without taking up
  a lot of room ("a way to not take up a ton of memory while maintaining
  MIAs ability to access the fullness of her memory and development"):
  closed months compressed, one small search index over everything,
  read a line at a time, never loaded whole; nothing deleted
  (`core/dev_store.py`, review section 6.5).
- Related: DEC-0071, DEC-0002

### DEC-0078: Her architecture and branches of growth, derived, in the dev window
- Status: APPROVED
- Proposed by: claude, 2026-11-03 (review section 6.2), for Zac's "see MIAs architecture and her branches of growth in the dev environment" · Approved by: zac, 2026-11-04 ("Approve and i think in the repo and on the pc")
- Decision: a map of her layers, modules and imports read from the code
  (never hand-drawn, nothing run), each capability with its status, and
  where the docs and the code disagree marked (T-0020); her growth drawn as
  branches from the ledger (dimensions, skills, stage), each merged task a
  ring on the parts it changed, replayable over time: the Evolution
  Timeline of DEC-0071 (T-0023).
- Related: DEC-0057, DEC-0071, DEC-0075

### DEC-0079: The dev team never sits idle because one model is unavailable
- Status: APPROVED (the requirement; its design goes with DEC-0076, proposed)
- Proposed by: zac, 2026-11-03 ("One thing that is vital is understanding usage and delegating tasks based on time available to use each model so that the dev team doesnt have to sit idle when one model is unavailable") · Approved by: zac, 2026-11-03 (the same message)
- Decision: every provider call is recorded (who, task, time, tokens,
  outcome, reset time; no prompt text) on this PC; each provider has a
  live state (ready, busy, cooling until a reset, low, signed out, GPU
  busy) and an estimate of what's left in its window and when it comes
  back, learned from its own limits. Roles name providers in order; work
  goes to the first ready one that's allowed and good at that kind of
  work, local models taking what they do well enough; a writer that hits
  its limit hands the task over in the same lab copy; when the frontier
  models are all cooling, the team does the local work (retrospectives,
  shadow attempts, reviews, tests, inspection, planning). A reserve of
  each subscription stays Zac's; local work yields the GPU to MIA's
  Assistant. Review rules and Zac's approval never bend for availability.
  (`docs/DEVELOPMENTAL_INDEPENDENCE_REVIEW.md` section 6.4.)
- Related: DEC-0069, DEC-0074, DEC-0075, DEC-0076

### DEC-0080: The council's members talk to each other, sparingly
- Status: APPROVED (the requirement; its design is DEC-0081, proposed)
- Proposed by: zac, 2026-11-04 ("I do think the AI need to be able to communicate to each other but in some smart restricted manor as to not needlessly have them eat up the usage. They wont be much of a council if they cant communicate.") · Approved by: zac, 2026-11-04 (the same message)
- Decision: council members can ask each other questions and debate, but
  never at will: every exchange passes through MIA, within a budget, and
  costs as little as it can. (`docs/COUNCIL_AND_CHRONICLES_REVIEW.md`
  section 3.)
- Related: DEC-0071, DEC-0077, DEC-0079

### DEC-0081: One council everywhere, and how its members talk
- Status: APPROVED
- Proposed by: claude, 2026-11-04 (review sections 3 and 4) · Approved by: zac, 2026-11-04 ("Approve, c a local model if thats doable, we can name them based on their roles")
- Decision: the dev window's chat, the phone and the glasses share one
  council (`core/council.py`): threads, rules, capture. A voice session is a
  thread in a mode, as User Sync is. Agents talk only through MIA: a thread
  has a call budget; an agent asks another with one `ASK member: question`
  line, passed on only if the budget allows, the member is ready, it isn't
  a repeat and MIA can't answer it from what's decided; members read MIA's
  running summary (local, free), not the chat; answers are short by
  default; local members and MIA's knowledge come first; a thread stops at
  agreement, no new points, its budget, a member's reserve or Zac's word.
  Every call is recorded with its thread.
- Related: DEC-0077, DEC-0079, DEC-0080

### DEC-0082: A voice for every council member
- Status: APPROVED
- Proposed by: claude, 2026-11-04 (review section 5) · Approved by: zac, 2026-11-04 ("Approve, c a local model if thats doable, we can name them based on their roles")
- Decision: members in `work/agents.json` (name, provider, brief, voice,
  colour), separate from roles. The PC speaks every member with Kokoro
  (DEC-0051) and the phone fetches the audio over the home link; the
  phone's Android voice, set per member, is the fallback. A sound, a
  speaker card and the orb's colour say who's speaking; Zac's words are
  marked as his. A tap stops whoever is speaking. Zac picks each voice by
  ear. No voice imitates a real person or a provider's own voice; each
  voice's licence is checked before anything is published.
- Related: DEC-0051, DEC-0062, DEC-0081

### DEC-0083: Council discussions become knowledge, with their sources
- Status: APPROVED
- Proposed by: claude, 2026-11-04 (review section 6) · Approved by: zac, 2026-11-04 ("Approve, c a local model if thats doable, we can name them based on their roles")
- Decision: a closed thread is split in code into proposals, objections,
  open questions and asks; MIA's local model summarizes with each claim
  tied to its messages; claims stay "said by X, unverified" until a test,
  commit or decision backs them; entries go to the Development Knowledge
  Vault (DEC-0073) and are tracked to implemented and validated. Tasks and
  decisions from a thread are only proposed.
- Related: DEC-0073, DEC-0075, DEC-0081

### DEC-0084: The Chronicle Archive, for MIA: The Chronicles
- Status: APPROVED
- Proposed by: claude, 2026-11-04 (review section 7) · Approved by: zac, 2026-11-04 ("Approve, c a local model if thats doable, we can name them based on their roles")
- Decision: a story archive of its own (`core/saga.py`, working name),
  separate from the personal Chronicle (DEC-0028). Development events in
  the repo (`work/saga/`); Creator and MIA moments only in Zac's own folder
  on the PC, never the repo. Events carry sources, evidence, real or
  fictional, built or imagined, significance, privacy (series, private,
  never) and approval. Candidates come from rules in code (finished tasks,
  firsts, approved decisions, reverts, marked threads) and from "remember
  this for the Chronicles"; only Zac adds them to the series.
- Related: DEC-0002, DEC-0028, DEC-0083

### DEC-0085: The Story Bible, with continuity checked in code
- Status: APPROVED
- Proposed by: claude, 2026-11-04 (review section 7.4) · Approved by: zac, 2026-11-04 ("Approve, c a local model if thats doable, we can name them based on their roles")
- Decision: `docs/chronicles/` (premise, timeline from approved events,
  characters, world, visual identity from `web/tokens.css` and the Stark
  interface, arcs, open threads, issues). Before a script is approved, code
  checks every real-world claim against an approved event, that anything
  shown as real is built, appearances against the character files, and
  that nothing private appears; a failing check names the line.
- Related: DEC-0023, DEC-0084

### DEC-0086: Weekly issues, drafts until Zac approves
- Status: APPROVED
- Proposed by: claude, 2026-11-04 (review section 8) · Approved by: zac, 2026-11-04 ("Approve, c a local model if thats doable, we can name them based on their roles")
- Decision: Sunday's run gathers the week's approved events, ranks them in
  code, and outlines and scripts an issue (writer configurable; ChatGPT
  writes, Claude checks it against the events). A thin week says so rather
  than invent drama. Zac reviews and edits in the window and approves
  through the action contract; publishing beyond his devices is its own
  approval. Scripts in the repo; art on the PC by hash, versioned per
  panel, so one panel can be redone alone.
- Zac's choice (2026-11-04): **(c), a local image model on the GPU, "if thats doable"**:
  verified on this AMD card before anything depends on it (task T-0036);
  until it works, the prompt packs of (a) are the fallback.
- Related: DEC-0084, DEC-0085

### DEC-0087: Names and likenesses in anything published
- Status: APPROVED
- Proposed by: claude, 2026-11-04 (review sections 1 and 9) · Approved by: zac, 2026-11-04 ("Approve, c a local model if thats doable, we can name them based on their roles")
- Zac's choice (2026-11-04): **named for their roles** ("we can name them based on their
  roles"): in the series the council has fictional names and looks drawn
  from what each does; the real product names stay inside MIA. The names
  are in the Story Bible (`docs/chronicles/characters/`) for Zac to change.
  Whether "the Creator" looks like him waits for him.
- Related: DEC-0084, DEC-0085

### DEC-0088: ACAF: MIA creates specifications, not code
- Status: APPROVED
- Proposed by: claude, 2026-11-04 (`docs/ACAF_REVIEW.md`, for H-0082) · Approved by: zac, 2026-11-04 ("Approve all")
- Decision: screens, record sets, reports and workflows MIA creates are JSON
  specifications built from a fixed catalogue of blocks and data sources,
  assembled in core and drawn by one generic page (`web/made.html`) in her
  design system (DEC-0013, DEC-0017, DEC-0023). A spec holds no HTML, script
  or free formula, so it can't run anything, reach data its owner can't see,
  or look foreign. New combinations of blocks give screens for information
  nobody planned. Anything needing new code (a tool, a parser, a module)
  goes through the lab, the council and Zac (DEC-0058, DEC-0068 to DEC-0076).
- Related: DEC-0013, DEC-0017, DEC-0023, DEC-0058

### DEC-0089: Record sets, a home for information MIA has no store for
- Status: APPROVED
- Proposed by: claude, 2026-11-04 (review section 3.4) · Approved by: zac, 2026-11-04 ("Approve all")
- Decision: a generic typed store (fields of text, number, money, date,
  choice, yes/no, link, photo ref), owned by a person or a household like
  every store (DEC-0001), changed through generic action kinds (approval,
  undo, history), recorded in life events, money through `region.money()`.
- Related: DEC-0001, DEC-0088

### DEC-0090: Blueprints, versioned in the repo
- Status: APPROVED
- Proposed by: claude, 2026-11-04 (review section 3.1) · Approved by: zac, 2026-11-04 ("Approve all")
- Decision: ACAF's templates are blueprints, `blueprints/` in the repo
  (named so: "templates" already means starter sets, "components" the
  workshop's parts, "skills" the skill tree). Composable and versioned; a
  change goes through the lab and review; creations keep the version they
  were made with until re-checked.
- Related: DEC-0068, DEC-0088

### DEC-0091: How a creation is made, checked, published and undone
- Status: APPROVED
- Proposed by: claude, 2026-11-04 (review sections 4, 5 and 7) · Approved by: zac, 2026-11-04 ("Approve all")
- Decision: MIA writes a spec with her local model, its reply held to the
  spec's schema; code checks structure, data, permissions, privacy, child
  safety, accessibility and a headless render. Private drafts are automatic;
  publishing or changing a creation is an approved action, versioned, with
  one-step rollback; nothing is overwritten silently. Every creation keeps
  its blueprint, sources, permissions, checks and history, and MIA explains
  it from them. The checker, the source catalogue and the runners join the
  lab's protected list.
- Related: DEC-0058, DEC-0088

### DEC-0092: Workflows, with standing approval by kind
- Status: APPROVED
- Proposed by: claude, 2026-11-04 (review section 6; roadmap step 3) · Approved by: zac, 2026-11-04 ("Approve all")
- Decision: a workflow is a spec of a trigger and steps (read sources,
  action kinds, reports). Approving one is a standing approval for exactly
  its listed action kinds within its limits; a new kind needs approval
  again; unprompted messages go through the communication gate; runs are
  logged, a failed step retries once, and a dry run comes first.
- Related: DEC-0088, the communication gate

### DEC-0093: Creations are judged by use, and blueprints improve only when verified
- Status: APPROVED
- Proposed by: claude, 2026-11-04 (review section 5) · Approved by: zac, 2026-11-04 ("Approve all")
- Decision: each creation's opens, use, ratings and fixes are kept;
  improvements are marked observed, inferred or verified; a blueprint
  changes only when verified, through the lab.
- Related: DEC-0075, DEC-0090

### DEC-0094: Every process has an improvement loop
- Status: APPROVED (Zac's requirement; the design in `docs/IMPROVEMENT_LOOPS.md`)
- Proposed by: zac, 2026-11-06 ("We need to identify every situation and interaction and operation that should have monitoring and trigger improvements ... almost every process has the potential for some kind of self assessment and improvement loop and we should identify those and build it") · Approved by: zac, 2026-11-06 (the same message)
- Decision: every situation where MIA can do better is a loop: measure (in code, from what she
  already records), compare (a floor and her own trend), finding, work (a task, a lesson, or a finding
  for the person through the gate), fix (only through the lab, the reviewers and Zac for code;
  approval for data), and measure again. Loops never change MIA themselves. A person's loop history
  stays in their folder; what reaches the repo is numbers and kinds, never their words. Every new
  feature ships with its loop. The loops' code is protected from the lab.
- Related: DEC-0049, DEC-0058, DEC-0072, DEC-0075

### DEC-0095: The Interconnection Architecture is binding
- Status: APPROVED (as pasted; sections from 3 on still to come)
- Proposed by: zac and chatgpt, 2026-11-06 (H-0083 part 4) · Approved by: zac, 2026-11-06 (pasting it)
- Decision: its eight principles bind integration work: facts in code and language in the model; one
  Life State, many views; events as the bloodstream; links first-class; live capability awareness;
  one mouth for proactivity; structural human authority; interconnection tested. A module contract
  (`docs/MODULE_CONTRACT.md`) and its test follow (build plan step 7). Where code and the document
  disagree, one is fixed in the same change.
- Related: DEC-0013, DEC-0041, DEC-0052

### DEC-0096: Good News Radio
- Status: APPROVED (to plan; Zac's request) · design proposed in `docs/BUILD_PLAN.md` step 13
- Proposed by: zac, 2026-11-06 ("AI reads a bunch of different news outlets every day. Gathers the good news ... hear it from different a I. Radio personalities like an energetic one. A late night talk show one ... through whatever. Mood you're in")
- Decision: a daily audio episode of constructive, evidence-based news (science, medicine,
  technology, renewable energy, environment, humanitarian and civic progress) from an allowlist of
  credible sources fetched only when switched on (DEC-0053), each claim checked against a second
  source and linked, nothing important hidden to keep it upbeat, voiced by a personality chosen by
  mood (energetic morning, late-night talk show, calm, curious) in Kokoro voices, on the PC, phone
  and glasses. Its loop: stories later found misleading, skips, ratings by personality.
- Related: DEC-0051, DEC-0053, DEC-0094

### DEC-0097: The Operating Journal: how I mean to operate, and how I do
- Status: APPROVED (to plan; Zac's request) · design in `docs/BUILD_PLAN.md` step 11
- Proposed by: zac, 2026-11-06 ("a template that is essentially a journal entry for how I want to operate, and how I do operate so that MIA can learn my goals as well as my actual routine")
- Decision: a template, filled by talking to MIA or on a screen: values, priorities, the ideal day and
  week, the rules he keeps; and a regular entry for how it went. MIA compares intent with what the
  records show and shows the gap as a trend by area, never as a judgment. Personal: the person's own
  folder (DEC-0001).
- Related: DEC-0001, DEC-0054, DEC-0094

### DEC-0098: Recreation belongs to the health cluster
- Status: APPROVED (to plan; Zac's request) · step 12
- Proposed by: zac, 2026-11-06 ("Playing sports for recreation should somehow be tracked in an activity log that may connect with workouts or as part of the health apps cluster")
- Decision: sports and play are logged as activities (what, with whom, how long, how hard), by voice or
  on screen, counting toward training load, skills and the Chronicle, in the person's own records.
- Related: DEC-0055

### DEC-0099: Maps and comms inspired by defense systems, open and civilian
- Status: APPROVED (to research and plan; Zac's request) · step 14
- Proposed by: zac, 2026-11-06 ("Maps should take inspiration from Palmer Luckys work with military mapping and communications technologies" and "Really dive into military level technology resources for MIA")
- Decision: research first (Lattice's fused picture, ATAK-CIV and Cursor on Target, MGRS, offline
  vector tiles, Meshtastic LoRa mesh), then offline maps with grid references and a shared picture of
  places, people by consent and sensors, and later mesh messaging without cell service, using open
  civilian standards only.
- Related: DEC-0094, `docs/GLASSES_NAVIGATION_PLAN.md`

### DEC-0100: Night School
- Status: APPROVED (Zac's request: "I want that happening asap") · design in `docs/NIGHT_SCHOOL.md`
- Proposed by: zac, 2026-11-06 ("MIAs night school module where she spends time every night with Claude learning how to build herself into the best version of herself, doing tests, building her skills and proving her capabilities")
- Decision: every night (01:30 for four hours by default, `work/night_school.json`) MIA looks at her loops,
  her ledger and her report card, chooses what to study and why, and her teacher (Claude Code, read-only;
  Codex when Claude is resting) sets exercises for the focus, each with a test that fails first. Her own
  coder does them in the lab and code grades them (the test, then the full suite); the teacher writes the
  lesson she's given next time. One shadow attempt at real work each night counts in the ledger. Practice
  never merges; a real exercise she passes waits in the lab for Zac. The focus is the build plan's next
  step until her own picks have matched her teacher's often enough (10 nights, a cautious rate of 60%);
  then Zac may switch her to choosing. Nothing she earns grants a permission (DEC-0072).
- Related: DEC-0072, DEC-0074, DEC-0075, DEC-0094, DEC-0101

### DEC-0101: Every process is watched or says why not
- Status: APPROVED (Zac's request) · `docs/NIGHT_SCHOOL.md` section 3
- Proposed by: zac, 2026-11-06 ("She also needs a method for developing these loops into all processes that could benefit from a self improvement loop and continue to do so throughout her development")
- Decision: `core/loop_coverage.py` reads every process from the code (stores, action families, daily
  checks, apps, flows, development), and each is covered by a loop, declined with a reason, to do, or
  proposed. A test fails on any new process that's none of these, so nothing joins MIA without a decision
  on how it's watched. Night School's teacher drafts loops for the next family each night as a task for
  the usual paths; `dev.loop_coverage` measures the reach.
- Related: DEC-0094, DEC-0100

### DEC-0103: The savings hound: receipts-first couponing for groceries and household needs
- Status: PROPOSED
- Proposed by: muse, 2026-11-06 · Reviewed by: claude (H-0085) · Approved by: — (only Zac approves)
- Decision: MIA hunts savings on groceries and household needs, from receipt price history: receipt line items through the Inbox build floor prices (a cautious low percentile of what he actually paid, never one odd sale); household needs ride inside the grocery list as a kind, with a "runs out about every N weeks" from purchase history; a stock-up suggestion appears in the weekly review when a staple is at or under its floor; an honest savings ledger (offered / redeemed / saved-vs-normal kept separate). She proposes; the user approves in the existing review; no accounts or enrollments in his name without his say-so, and a coupon for something unneeded never counts as a saving.
- Why: MIA has no cart build and no prices today (H-0085's correction of H-0081), so the price data has to come first, and receipts are the best first source: offline, already on the PC, his own records. Household needs inside the grocery list is less to keep in sync than a standalone list. Clipping in his name never happens through an unsanctioned channel; scraping store pages is refused.
- Related: H-0081, H-0085, H-0086, DEC-0002, DEC-0014, DEC-0052, DEC-0053, DEC-0054. DEC-0102 is reserved for the benchmark-ladder draft (H-0084).

### DEC-0104: Everything MIA is made of is documented, enough for her to rebuild herself
- Status: APPROVED
- Proposed by: zac, 2026-11-06 ("every line of code that has been written in every file that has been created.
  Everything that makes up MIA so far should have documentation that explains what it is and what it does and how
  it does it. So that if MIA ever needed to redo this entire process herself, she could. And this should be an
  ongoing thing for everything we develop for MIA") · Built by: claude, 2026-11-06
- Decision: every file opens with what it is, what it does and how (a docstring, or a header comment in
  JavaScript and Kotlin); every class, function and method has its own docstring saying what it does, and how
  when that isn't plain from the code. `core/code_atlas.py` measures it from the code; `docs/ATLAS.md` is the
  generated map of every file; `docs/REBUILD.md` is the hand-written order to rebuild MIA in.
  `tests/test_documentation.py` holds the line: a new file must be fully documented, and an existing file's
  count of undocumented definitions (`work/doc_baseline.json`) may only go down. `dev.docs` watches the share
  documented. The older code's backlog (about 10,800 definitions on 2026-11-06, most of them tests and the
  desktop's Qt screens) is worked down file by file, engine first, by every agent and by Night School.
- Why: so MIA could redo the whole process herself, and so every collaborator (Claude, Codex, Muse, ChatGPT, MIA's
  own coder) reads the same truth. Measured from the code so it can't drift.
- Related: DEC-0094, DEC-0100 (Night School), DEC-0101 (loop coverage), CLAUDE.md

### DEC-0105: Claude writes MIA knowledge entries explaining what it builds, how and why
- Status: APPROVED
- Proposed by: zac, 2026-11-07 ("while you are developing MIA, could you create documents for her? That explain
  what you're doing and how and why that way, even if she's not really perfectly capable of studying it. Right now,
  she would have those documents to reference from you") · Built by: claude, 2026-11-07
- Decision: alongside the code docstrings (DEC-0104), Claude writes entries in the Development Knowledge Vault
  (`work/knowledge/`, `core/dev_knowledge.py`) for the work it does: what was done, how, why that way, and what went
  wrong, each citing its commit, task or decision and naming the files it concerns. Ongoing, every session.
- Why: docstrings say what code does; the reasons and the mistakes live nowhere else. The vault is already
  versioned, sourced and read by MIA's tools (`for_task()` puts the entries about a task's files into the
  instructions of whoever works on it, her own coder and Night School included).
- Related: DEC-0073 (the vault), DEC-0100 (Night School), DEC-0104

### DEC-0106: MIA builds AI models of her own, in stages, each kept only if it wins
- Status: APPROVED
- Proposed by: zac, 2026-11-07 ("I want her capable of building a custom AI ... based on her own infrastructure and
  research ... custom building similar or different AI models. And also be able to restore herself ... this level
  of architecture would also make her more self aware, enable to run, and exists efficiently"; on the staged plan:
  "Let's build it") · Built by: claude, 2026-11-07 (stage 1)
- Decision: MIA learns to make models in her own model forge (`core/model_forge.py`, `tools/model_forge.py`), in
  stages that each have to earn the next:
  1. **Small specialist models** trained on her own records, starting with a tool router (built 2026-11-07:
     trained only on her tools' own words, scored on real requests it never saw).
  2. **Shadow use:** a model runs beside what she uses now, on new requests, and its record is kept.
  3. **Fine-tuning** a local model (LoRA on 7B to 14B, on the new PC's GPU) once her corpus of task records,
     Night School lessons and ratings holds hundreds of good examples.
  4. **Distillation:** her own small models learning from bigger teachers, to run fast and offline.
  Every model keeps a card (what it is, trained on what, tested on what, its scores against what she uses now).
  **Each model is assigned to an issue or project** (Zac, 2026-11-07: "how she can best use this new feature to
  better herself by assigning or building specialized models to an issue or project"): an issue is one of her
  loops below its floor or sliding, and her playbook (`PLAYBOOK` in `core/model_forge.py`) says which kind of
  model could move it (router, classifier, extractor, forecaster, scorer); `opportunities()` and
  `python -m tools.model_forge needs` list where one could help now. The card names what the model `serves`,
  and it's judged by that: its loop has to get better, not only its test score.
  A model goes into use only when it beats the current way on requests it never saw, and Zac approves it.
  Training a large model from scratch is out of reach on one home GPU; she learns how it's done and practises on
  small ones.
- Why: models of her own make her faster, offline and suited to how her people talk; building them needs her
  to understand her own architecture (DEC-0104, DEC-0105, and `core/self_docs.py` now answering from her code and
  the vault), which is also what restoring herself and running efficiently need.
- Honest limits: the first router scores 80% first pick and 95% in its top five on held-out requests, below the
  keyword router (100%, but tuned on those same requests). Knowing the person's record names helped on the
  choosing half and was level on the scoring half (one or two requests of 95 either way: noise). Only the router
  can be made today; the other four kinds are in the playbook, not built.
- Related: DEC-0073 (the vault), DEC-0100 (Night School), DEC-0104, DEC-0105,
  `docs/DEVELOPMENTAL_INDEPENDENCE_REVIEW.md` (fine-tuning, later)

### DEC-0107: MIA's curriculum in computing, one Night School lesson a night
- Status: APPROVED
- Proposed by: zac, 2026-11-07 ("I want her very well trained on how to do all things computer related, software
  engineering, design, apps, web pages, deploying, cyber security, pen testing, monitoring etc and creating
  documentation for use") · Built by: claude, 2026-11-07
- Decision: a curriculum (`core/curriculum.py`, guide `docs/CURRICULUM.md`) of ten tracks: software engineering,
  testing and debugging, documentation, design, web pages, apps, deploying, cyber security, penetration testing on
  herself only, and monitoring; each with objectives in three levels (foundation, working, expert), every one
  practised on her own code and graded by a test that fails before and passes after. Every night one of her
  Night School lessons is for her next objective: the track she's furthest behind in, the least tried on a tie.
  Two passed lessons master an objective. `night.curriculum` watches the share mastered;
  `python -m tools.night_school curriculum` shows it. Off with `"curriculum": false` in `work/night_school.json`.
- Security and pen testing: on herself only, by rule given to her teacher with every such lesson: her own code in
  the lab and her own server in-process (TestClient), never a network address, anyone else's system or a real
  credential; no tool that attacks other systems. A weakness found becomes a test and a fix through the lab, which
  Zac approves.
- Why: practising on herself makes her better twice, as a learner and in the code she learns on, and code grades
  her, so a lesson passed is a skill shown.
- Related: DEC-0100 (Night School), DEC-0104, DEC-0105, DEC-0106

### DEC-0108: MIA audits herself weekly, and keeps an evolving best-practices series
- Status: APPROVED
- Proposed by: zac, 2026-11-07 ("a regular process of auditing her own code and files and searching for ways to
  improve or beef up whatever she is doing, make it more efficient, more well designed"; "a regular audit for
  seeing how any of her existing infrastructure can be more effectively interconnected"; "an evolving best practices
  series of documentation" for "everything she does") · Built by: claude, 2026-11-07
- Decision: once a week, from Night School (`core/self_audit.py`, `python -m tools.audit`):
  1. **The code audit** reads her own code (core, server, tools, modules, gui) for functions too long, with too many
     parameters or nested too deep, the same body written in two places, errors swallowed silently, very big files
     and TODOs.
  2. **The interconnection audit** checks every personal and household store for five connections (it records life
     events, can be linked, the Assistant can read it, it's in the life state, a web page shows it), following one
     import into core, and lists events nobody hears or nobody sends. Connections a store goes without on purpose
     are written down with why (`BY_DESIGN`).
  3. **The best-practices series** (`docs/practices/`, `core/practices.py`): ten areas (building AI, development,
     testing, security and privacy, design, documentation, interconnection, monitoring, operations, teamwork), each
     with principles and every confirmed Knowledge Vault lesson about it, regenerated each week, so it grows as the
     team learns.
  The top finding of each audit that nobody has looked at opens a task (one each a week, `source: audit:...`) for the
  usual paths. `dev.audit_code` and `dev.connected` watch the results.
- Why: built from the code, so the same code gives the same findings and nothing is guessed; one task a week each
  keeps it steady work, not a flood; a finding is a place to look, and the task says so.
- First run, 2026-11-07: 187 places to look, 49% of store connections made (only 15 of 73 stores record life
  events, 8 can be linked); tasks T-0052 (server/app.py's create_app) and T-0053 (the energy store).
- Related: DEC-0094, DEC-0101, DEC-0104, DEC-0105, DEC-0107

### DEC-0109: Specialists: workers that develop and maintain each area of what MIA knows
- Status: APPROVED
- Proposed by: zac, 2026-11-07 ("she should be able to specialize agents for each area of skill she is developing,
  like one that is catered towards construction knowledge, one towards radio technologies, one towards military
  strategy, one towards homesteading skills, one towards research, one towards testing and auditing, etc. She could
  essentially specialize workers for developing and maintaining her knowledge and skills") · Built by: claude,
  2026-11-07
- Decision: `core/specialists.py` holds nine specialists to start: construction, homesteading, radio and
  communications, strategy and preparedness, making and fabrication, outdoors and fieldcraft, research, testing and
  auditing, and software and AI engineering. Each has a charter (what it covers, the skill-tree areas and curriculum
  tracks it develops, the loops it watches), limits, and the questions it starts from; a test checks every name in
  a charter is real. Each keeps a workbook (`work/specialists/<id>.json`, pages in `docs/specialists/`) of notes,
  every one with its sources: a model's note stays **derived** until a person confirms it, and a wrong one is
  withdrawn. Night School's study hall has one specialist a night (the one that studied longest ago) get new notes
  for its open questions from her teacher. MIA answers from them by voice (`ask_specialist`), always saying the
  sources and whether a person has confirmed the note; a question no note answers goes on the right specialist's
  list. `python -m tools.specialists` lists, shows, asks, studies, confirms and withdraws. `specialists.confirmed`
  watches the share confirmed.
- Limits written into the charters: strategy is history, principles, planning, logistics and protecting a
  household, never how to hurt people, make weapons or target anyone; radio transmits only within licence and band
  plan; construction names what needs a licence or a permit; testing attacks only MIA herself; every note says
  where it's from and where the answer depends on local law.
- First study, 2026-11-07: the radio specialist's first three notes (licences, Meshtastic range, a 2 m dipole).
- Related: DEC-0100 (Night School), DEC-0105, DEC-0107, DEC-0108

### DEC-0110: A change to the code is a change to its documentation
- Status: APPROVED
- Proposed by: zac, 2026-11-07 ("Now when anything is changed it needs to be reflected in that file's documentation
  as well") · Built by: claude, 2026-11-07
- Decision: whoever changes code (Claude, Codex, MIA's own coder, anyone) updates the documentation that describes
  it in the same change: the docstring of every class, function and method whose behaviour changed, the file's
  opening when what it holds changed, and any doc, guide or vault entry that describes it. `core/doc_freshness.py`
  finds what may have been missed: every definition whose code changed while its docstring stayed word for word
  the same, changed parameters first. It's run before every commit (`python -m tools.docs stale`, which exits 1
  when something needs a look), given to every lab reviewer for the change they review (a stale docstring is a
  problem to name), and watched weekly by `dev.doc_freshness`. A docstring that still holds after a change needs
  no edit: the check is a prompt to read, not a rule that every change touches its words. Generated docs (the
  atlas, the loops, the events, the practices) are regenerated with the code, as before.
- Why: documentation that says what the code used to do is worse than none: MIA answers from it (`self_docs`) and
  would rebuild from it (DEC-0104).
- Related: DEC-0104, DEC-0105, DEC-0108

### DEC-0111: MIA teaches guitar the way she teaches herself
- Status: APPROVED
- Proposed by: zac, 2026-11-07 ("I want to learn guitar and would like for MIA to be able to help teach me as well as
  track my progress and assign missions like homework to be able to develop my skills ... being able to verify and
  test a user's skills just like it would do for itself. One thing i like a lot about MIA is she is essentially
  using herself the same way the user is") · Built by: claude, 2026-11-07
- Decision: `core/guitar.py` is a five-stage program (first sounds, the open chords, rhythm and first songs, barre
  and power chords, lead basics), each with lessons (steps, why, what to watch for, chord shapes verified in code
  to make their chords' notes) and skill checks that have to be passed: **heard** (MIA listens to a WAV recording,
  `core/guitar_ear.py`: the chord's notes rang and nothing stray did; each string in tune), **counted** (one-minute
  chord changes, a tempo held, at or over the mark) or **said** (what can't be measured yet). A stage opens when
  the last one's checks pass. Each person's own coach store (`guitar`, personal) keeps their goal in their own
  words, their plan, every practice session and check attempt. Each week MIA assigns homework as a mission
  (practice days, minutes, the open checks) whose progress comes from the log and which completes itself. Checks,
  stages and homework earn XP in the Music skill. By voice: start_guitar, guitar_lesson, log_guitar_practice,
  guitar_check, get_guitar_progress; the Guitar page (`web/guitar.html`) records the heard checks
  (`POST /api/guitar/listen`; the recording isn't kept); `guitar.practice` watches the week against the plan; a
  music specialist (DEC-0109) studies the area.
- Why: it exercises every part of her at once on a real goal: understanding the desire, planning, teaching,
  tracking, statistics, missions, and verifying a skill by evidence. The same shape as her own growth: skills,
  missions, and checks that must be shown, not claimed.
- Honest limits: her ear hears notes, not technique (the right notes can ring from the wrong fingers); its
  thresholds were set on synthesized strings and may need adjusting from real recordings; the counted checks
  trust the person's count.
- Related: DEC-0020 (fitness plan, the same mission machinery), DEC-0107, DEC-0109

### DEC-0112: Learning paths: the same loop for every desire
- Status: APPROVED
- Proposed by: zac, 2026-11-07 ("That whole principle for the guitar path we just discussed and built should be a
  principle she uses repeatedly when understanding a desire or interest, planning steps for implementing or
  improvement, tracking progress, monitoring statistics, completing missions as progress is made and being able to
  verify and test") · Built by: claude, 2026-11-07
- Decision: `core/paths.py` is the engine, and guitar (DEC-0111) is its first program. The loop: **understand the
  desire** (the goal in their words, the time they have) → **plan the steps** (a program of stages, lessons and
  skill checks) → **teach** the next lesson → **practise and log** → **homework as a weekly mission per path**
  whose progress comes from the log → **statistics** (the week against the plan, streak, hours, checks, bests) →
  **verify by evidence** (a program's verifier in code, like guitar's ear; counted against a mark; or said, and the
  record says which) → **the next stage** when every check of this one passes; XP in the program's skill. Programs
  are built in (registered in code, like `core/guitar.py`) or **drafted** for a new interest by her local model,
  grounded in her specialists' notes and checked in code (`problems()`), kept as the person's draft until they say
  "start it", and always said to be drafted. Each person's paths are their own store (`paths`). By voice:
  start_learning, learning_lesson, log_practice, learning_check, learning_progress; `GET /api/paths`,
  `POST /api/paths/<id>/verify`, the page `web/guitar.html?path=<id>`; `paths.practice` watches the weeks; the
  life state's areas count them. Guitar's own store and tools from DEC-0111 became this engine the same day.
  The principle is written into her best practices ("Learning and growth") and CLAUDE.md.
- MIA herself, on the same engine (done the same day): each of her ten curriculum tracks (DEC-0107) is a Program
  (`core/curriculum.PROGRAMS`: stages by level, each objective a check verified "tested" by Night School's grading,
  which nothing sent can pass); her own PathBook (`data/dev/mia_paths`) keeps each lesson as practice and an
  attempt, each track's stage and her stats; an objective passes at mastery (two lessons passed), as before; Night
  School reads what to study next from it. She learns through the same code a person does.
- Why: one way of growing, proven on guitar, used for everything: a person and MIA learn the same way.
- Honest limits: a drafted program is only as good as the local model and the specialists' notes behind it; that's
  why it's a proposal, checked in shape by code, never in truth.
- Related: DEC-0094, DEC-0107, DEC-0109, DEC-0111

### DEC-0113: Experience Maturity, Phase 1: identity, design system, flagship Workout and Kitchen
- Status: APPROVED, amended (2026-11-07)
- Proposed by: zac with chatgpt (H-0087), 2026-11-07 · Plan: claude (H-0088) · Approved by: zac, 2026-11-07 ("I am in
  love and can't wait to use this app ... Lets keep building"; chose: approve, the canvas is the reference; build
  everything, in order)
- Amendment (zac, 2026-11-07): the ChatGPT concept round is skipped; the "MIA Core Screens" design canvas (H-0092,
  `docs/design/MIA_DESIGN_STANDARDS.md` §13) is the reference for every screen. Colors as the canvas draws them
  ("Cyan but with some words and graphs and things with their own pops of color. It should stay how you have built
  so far"): cyan means MIA everywhere; an app's own data, numbers, charts and header motif may carry its accent
  (`--atmo`: Workout orange, Kitchen cream, Workshop steel; homestead apps stay cyan). Dark only, high contrast as
  the alternative. Build order: shared pieces, Home and Talk, Workout, Kitchen, then every other app.
- Decision (proposed): MIA's emphasis moves from capability to finished experience. Sequence: (1) investigation
  (done: `docs/EXPERIENCE_MATURITY_AUDIT.md`); (2) visual identity (`docs/design/MIA_VISUAL_IDENTITY.md`, concept
  rounds with ChatGPT through the repository library, `docs/design/VISUAL_COLLABORATION.md`) and the design system
  (`docs/design/MIA_DESIGN_SYSTEM.md`); (3) the shared shell (one orb component, named surfaces and controls, Home,
  navigation); (4) Workout (`docs/design/applications/workout.md`); (5) Kitchen (`kitchen.md`); (6) the rest, by the
  18-part template. The maturity standard (1 Exists, 2 Functional, 3 Integrated, 4 Polished, 5 Trusted) is used and
  measured from real use. Open choices in H-0088: per-app atmosphere as a secondary layer (`--mod-*` given their
  own values), dark only with high contrast, the image pipeline (library and ChatGPT by hand now, the PC's local
  model for variations, the OpenAI Images API only later, with a key, a cap and approval), and round one before any
  visual change.
- Why: MIA can do far more than she feels like she can; the gap is finish and proof, not capability (the audit).
- Related: DEC-0012, DEC-0017, DEC-0018 (superseded look), DEC-0023, DEC-0055, DEC-0094, H-0087, H-0088

### DEC-0114: The Highest Self is MIA's personality foundation
- Status: PROPOSED
- Proposed by: zac with chatgpt (H-0089), 2026-11-07 · Plan and measurement: claude (H-0090) · Approved by: — (only Zac approves)
- Decision (proposed): `docs/design/MIA_HIGHEST_SELF.md` (The Intellectual Sanctuary & The Highest Self) is the
  foundation of MIA's character. (1) Her foundational values (the nine Fruits as behavior, the seven pillars, her
  statement) live in `core/personality.py` and change only by a decision: a test pins their fingerprint.
  (2) The Fruits guide every person's MIA as behavior; the scriptural source is named in the doctrine and her own
  docs, and she speaks of Christian faith when someone asks or shares it, respecting every tradition (section 7).
  (3) Three explicit modes for the states with none yet: Intellectual, Counselor, Creative. (4) The prompt measured
  on the corpus (tune2) is kept, with Zac's ratings of the new cases deciding the next tuning.
  Built ahead of the decision, all reversible: the two short CHARACTER clauses and one tone example, the
  faith-and-meaning line, the integrity rules counted by the corpus, twelve corpus cases, and the routing fix that
  stopped feelings being answered as data questions.
- Related: DEC-0067, DEC-0014, DEC-0029, DEC-0052

### DEC-0115: MIA is for Zac and his household
- Status: APPROVED
- Decided by: zac, 2026-11-07 ("I think at this point I have decided MIA is really just for me and my house")
- Decision: MIA is built for Zac and the people in his house, not for any person or household. Supersedes the
  "for anyone" part of DEC-0001 and its reason ("hundreds of different people may use MIA").
- What stays: each person in the house has their own account and their own data, shared only through the household
  (`core/personal_data.py`); child accounts; the privacy between household members; real personal data never in the
  repo (DEC-0002, since the repo is on GitHub), so code and prompts still don't hardcode anyone's names or places.
- What changes: new work no longer has to generalise for strangers (other kinds of lives, other countries'
  conventions beyond what's built, onboarding for people Claude has never met). What's built for that stays and
  keeps working; nothing is torn out. DEC-0114's faith question gets simpler: the Highest Self is this household's
  foundation, and MIA still respects each member's own beliefs.
- Related: DEC-0001, DEC-0002, DEC-0114, `docs/future/MIA_YOUTH_INITIATIVE.md` (parked)

### DEC-0116: A test named as a sentence is documented by its name
- Status: APPROVED
- Decided by: zac, 2026-11-07 (asked how to document the ~4,500 test functions: "Name is enough")
- Decision: under DEC-0104, a `test_` function in tests/ whose name has at least four words after `test_`
  (`test_list_alarms_returns_all`) counts as documented: its name says what it proves. A test with a vaguer name
  (one to three words), and every test helper, fixture and class, still gets a real docstring.
  `core.code_atlas.named_as_sentence()` is the rule; `tests/test_documentation.py` checks it.
- Related: DEC-0104, DEC-0110


### DEC-0117: MIA has her own browser, and is taught tasks by being shown
- Status: APPROVED
- Decided by: zac, 2026-11-07 ("MIA needs access to a browser and to be able to safely operate within the browser
  and be taught how to do tasks in the browser"; then chose: her own Edge profile, read and navigate freely,
  show her then she practises)
- Decision: MIA drives Microsoft Edge through Playwright in a profile of her own, one per person, in their folder,
  with none of their own sign-ins. She reads, searches, follows links and types into ordinary fields by herself.
  Anything that commits (submit, buy, send, sign in or up, delete, download, accept, and any button not plainly
  harmless) waits as the action `browser.commit` with a screenshot, approved by the person on a screen or by a yes in
  code, never by the model. She never types into password, card, bank or ID fields: the person signs in themselves.
  Tasks are taught by doing them once in her window (steps kept by label, passwords never), replayed with each
  commit waiting, and learned after two clean runs in a row (`browser.runs` loop).
- Where: `core/browser_safety.py`, `core/browser.py`, `core/browser_routines.py`,
  `core/assistant_browser_actions.py`, `docs/BROWSER.md`, `tests/test_browser.py`
- Related: DEC-0012 (the web front end and its actions), DEC-0094 (loops), DEC-0112 (learning paths: the same practise-until-verified shape)

### DEC-0118: Humor she can turn up or down, and a plans shelf in the Library
- Status: APPROVED
- Decided by: zac, 2026-11-07 ("I also want her to be funny sometimes... it would be nice to be surprised by it";
  "she can adjust her humor level if asked to in a chat"; "MIA should have in her Library references for all kinds of
  stuff like woodworking plans, structure blueprints, material lists")
- Decision: (1) Code decides when a light turn gets a nudge toward one line of wit, by chance and in a random flavor,
  never on heavy, worried, grieving, urgent, faith or private turns (`core.personality.humor_for`). Each person sets
  how often by asking (off, rare, sometimes, often, lots; `set_humor`), and "off" means no jokes at all.
  (2) The Library gains a plans shelf (`core/plan_library.py`): built-in plans whose material lists and cut lists are
  worked out in code for any size (`core/build_calcs.py`: stud wall, floor, deck, raised bed, fence, slab, gable shed,
  workbench), plans the household keeps, and plan files dropped into `reference_library/plans/`; checked against the
  workshop's materials for what to buy; a project started from a plan; links to free public-domain and extension
  plans. Structural sizes are rules of thumb, always with "check your local code and a span table".
- Related: DEC-0114 (personality), DEC-0115, DEC-0017 (the Library's web page)

### DEC-0119: MIA is for Zac alone, never for children
- Status: APPROVED
- Decided by: zac, 2026-11-07 ("MIA will never be for children. Shes really just for me"; "we can also remove all
  info regarding child accounts")
- Decision: MIA is built for Zac only. No new work for child accounts or for other people in the house: new modules
  and tool domains no longer need a place in `CHILD_APPS` / `CHILD_BLOCKED_DOMAINS`, and design briefs leave child
  and household-member states out. Narrows DEC-0115.
- What stays for now: the code already built for accounts, households and children keeps working and its tests
  stay; removing `core/child_accounts.py` and the per-person plumbing is a separate cleanup Zac approves on its own.
  No personal data in the repo still holds (DEC-0002).
- Related: DEC-0115, DEC-0001, DEC-0002

### DEC-0120: MIA reads Zac's own mailbox for receipts, and receipts do things
- Status: APPROVED
- Decided by: zac, 2026-11-07 ("I want MIA able to read my emails so she can use it to gain context on things
  getting done, being purchased... see my receipt and know I got my oil changed or bought groceries and stock my
  pantry with what's on the receipt, and same for Lowe's receipts and materials")
- Decision: (1) The inbox's email intake gains an everyday-mailbox mode (`core/inbox_mail.fetch_receipts`): the
  folder is opened read-only and messages fetched with PEEK, so nothing is marked read, moved or deleted; only
  receipts, orders and service confirmations are taken, judged from sender and subject, and other mail is never
  downloaded. (2) A receipt's meaning is worked out in code (`core/receipt_effects.py`): groceries stock the pantry
  and tick the grocery list, a car service is marked done on the vehicle (with the odometer when shown), building
  supplies add to the workshop's materials at the price paid. (3) As with everything in the inbox, nothing happens
  until Zac files it; the effects come ticked and he can untick any.
- Also: DEC-0119's child-account code stays (Zac: "fine to leave"); it reaches MIA's prompts only when a child is
  signed in, so it can't confuse her.
- Related: the inbox (2026-09-28), DEC-0030 (receipt lines), DEC-0119

### DEC-0121: Emailed receipts file themselves; every filing can be undone exactly
- Status: APPROVED
- Decided by: zac, 2026-11-07 ("I want the actions from reading the emails to not need my approval every time... that
  feature should be automated, but should still have a clear way to undo them if it gets it wrong")
- Decision: an emailed receipt is filed on MIA's own (`InboxManager.auto_file`): its expense and ticked effects
  (pantry, service done, materials) happen without a proposal. It waits instead when the same amount is already
  logged (a forwarded copy, or an order email and its receipt), when it's an invoice (a bill still to pay), or when
  automatic filing is turned off (`inbox.auto_file`, by asking her). Every filing keeps exactly what it did, so Undo
  (`inbox.unfile`: the Inbox's "Filed by MIA" list, or "undo the Kroger receipt") takes back just that, any time,
  leaving later changes alone, and the receipt waits again. An undone automatic filing counts as correcting her
  (core/corrections.py). Amends DEC-0120's "nothing happens until filed" for emailed receipts.
- Related: DEC-0120, DEC-0012 (actions), DEC-0094 (loops)

### DEC-0122: MIA's browser types and searches only the person's own words
- Status: APPROVED
- Decided by: zac, 2026-11-07 (his review of DEC-0117: "ordinary text fields can potentially send information to a
  website before a commit gate is reached. I'd tighten this so MIA only types information you've authorized for that
  task")
- Decision: on her own, MIA's browser types, chooses or searches only words the person said to her in the last 30
  minutes (`core/browser.Browser.hear`, fed every turn, never a private journal turn) or words from a task they taught
  her by doing it. Anything else, a search they didn't word, or an address carrying such words after a `?`, waits as
  a `browser.commit` with the exact text shown. Closes the known limit in docs/BROWSER.md.
- Related: DEC-0117

### DEC-0123: One way to teach MIA anything: taught procedures (now "taught skills")
- Status: APPROVED (Zac, 2026-11-15: "we will say yes to taught skills as well as her ability to write code in the
  development lab, then testing and getting my approval for skills she doesnt already have"); named **taught
  skills**; part of MIA's one skills system with learning paths (DEC-0112) and the lab (DEC-0058), see DEC-0167
- Proposed by: claude, 2026-11-07, from Zac's review ("Browser routines are now teachable, but they're not yet the
  same thing as a universal skill system that can teach MIA workflows across desktop apps, phone features, and
  other tools")
- Proposal (`docs/PROCEDURES_PROPOSAL.md`): one engine for taught procedures: a trigger (asked, scheduled, or an
  event), steps of any kind she can already do (her tools, action kinds, her browser, questions, steps only the
  person can do; later phone features and desktop apps), each through the gate that already governs it, practised
  with the person watching until two clean runs, then learned and allowed to run unattended. Taught by doing it
  with her ("watch me"), by telling her, or by her offering after seeing a repeat. Browser routines and workflows
  fold into it. Phases: engine and chat teaching; triggers; phone steps; desktop apps (its own decision); glasses.
- Open: the direction, the name (Skills and Routines are taken), phase 1 first, which desktop apps matter.
- **Phase 1 is built** (claude, 2026-11-15; `core/taught_skills.py`, K-0227): tool, action, ask, you and tell
  steps; taught by "watch me" or by writing the steps; a run that stops for the person; practising until two clean
  watched runs. Paying, buying, sending, publishing, deleting and profile changes ask every time, learned or not.
  Not built yet: triggers (a schedule or an event), browser, phone and desktop steps, her offering after a repeat,
  folding browser routines and workflows in, and running unattended (nothing calls it yet).
- Related: DEC-0092 (workflows), DEC-0112 (learning paths), DEC-0117, DEC-0121, DEC-0122

### DEC-0124: The desktop opens on the web front end
- Status: APPROVED
- Decided by: zac, 2026-11-07 ("the only way I am able to view most of MIA is through the Home Preview app. I think a
  lot of her isn't really presented and usable in this state")
- Decision: MIA's desktop window opens on the web front end edge to edge (web mode: no classic header or character
  panel; the web's own sidebar, Talk and screens). The window itself stays, for what it does beyond the page
  (notifications, the email draft dialog's Send, apps opened by voice, kiosk mode, switching person). The Qt screens
  are the classic view: Ctrl+Shift+C, or opening an app that lives only on the PC (Power, Toolbox, The Lab, Field
  Kit), which the web Apps page now offers as "Open on this PC" inside the desktop. "Main screen" or Ctrl+Shift+C
  goes back. `gui.web_first` false keeps the old start. Carries DEC-0017 to the desktop.
- Related: DEC-0012, DEC-0013, DEC-0017, DEC-0023

### DEC-0125: Full use both ways, on every device
- Status: APPROVED
- Decided by: zac, 2026-11-07 ("MIA should be absolutely 100% voice capable but I also want 100% capable for use on
  the phone too. I want full use when I feel like talking and full use when i don't on all devices glasses, phone,
  pc, etc. We will just have to adjust how we present it for each devices specs")
- Decision: every feature can be used fully by voice and fully without it, on the PC, the phone and the glasses (and
  voice-only). Every action has twins: a tool she can use when asked, and a control on a screen. A device changes
  how a feature is presented (the glasses get a card and an ask, the phone a page sized for a thumb), never whether
  it can be used. `core/parity.py` measures it app by app (voice, PC, phone, glasses); every gap is decided in
  `work/parity.json`, to build or deliberately not, and a test fails on one nobody decided about, so parity only
  grows. `docs/PARITY.md` is the table. The one exception (Zac, 2026-11-07: "yes keep passwords screen only"):
  passwords, PINs and card numbers are never spoken, heard or shown on the glasses; they stay on a screen.
- **Glasses cards for every app (Zac, 2026-11-08: "build out the glasses screens as much as possible"; claude):** the
  18 apps that only had an ask on the glasses got readout panels (core/glasses_cards.py), each from the app's own page
  assembler; What's Next, Your Campaign, My Directions and Connections joined the Greenhouse, Play, Operating Journal
  and Observations cards. The new cards change nothing but an open promise (`life_note.done`); money, cameras, browser
  steps and filings stay readouts. Only Passwords (never on the display) and Look (the glasses' camera) have no card.
- Related: DEC-0017, DEC-0062, DEC-0124

### DEC-0126: MIA encrypts her own data at rest
- Status: APPROVED (Zac, 2026-11-08: "lets knock these out", on the list this headed), with DPAPI and no passphrase
  for now; the optional passphrase stays open
- Proposed by: claude, 2026-11-08, from Zac's ask ("fortify our security measures to industry standards and beyond so
  that users can safely trust this AI and the app having access to their most private data") and the check that this
  PC's drive isn't encrypted (Windows 11 Home, BitLocker protection 0)
- Proposal (`docs/SECURITY.md` section 4, step 2): every store's file encrypted with AES-256-GCM under one data key,
  in the one place stores already write through (`core/atomic_write.py`) and a matching read; the data key protected
  by Windows DPAPI on the PC (tied to the Windows sign-in: nothing to type at start) and the Android Keystore on the
  phone, with an optional MIA passphrase on top. Moved store by store, the most private first (journal,
  conversations, memories, money, people), each readable both ways until it's moved. Separately, Zac turns on disk
  encryption (Device encryption, BitLocker with Windows Pro, or VeraCrypt).
- Open: whether to add the optional passphrase (asked at each start, or only for the most private stores); the
  order of stores.
- Built, stage 1 (2026-11-08, `core/at_rest.py`): conversations, memories, notes and life notes sealed with
  AES-256-GCM in `atomic_write_text`, read both ways by `at_rest.open_text`; the key protected by DPAPI in
  data/.keys/; a recovery key (`python -m tools.data_key recovery`) for another Windows account or PC; a file that
  won't open is copied aside before its store can start empty; sync and the account export carry the real content.
  The private journal and the password vault were already encrypted with their own passphrases.
- Built, stage 2 (2026-11-08): people and pets, financial snapshots, insurance, GPS tracks and the operating journal;
  every sealed store tested to start empty (copy kept) rather than stop MIA when its file won't open, which caught
  three stage-1 stores that would have.
- Built, stage 3 (2026-11-08): turn traces, health (DEC-0129), and the rest of the private personal stores — reasons
  (intents), the communication log, the freedom-fund log, recreation, learning paths and browser routines. A
  structural test now fails if any file naming a sealed file reads it without `open_text`, so no reader is left
  behind when a name joins SEALED. Next: the budget's files (after the Plaid work in budget_manager.py), any
  remaining personal stores, the phone's Keystore. **2026-11-08 (claude, engine): the most private remaining stores sealed** —
  email drafts, places, the work dungeon (pay and hours), notifications, workouts (exercises, templates, sessions) and
  fitness now read through `open_text` and are written sealed; an unreadable one starts empty with a copy kept aside
  (the at-rest tests hold each). Existing plain files still read and seal on their next write. Left on purpose: the
  private journal and the password vault (their own encryption), and the append-only `.jsonl` logs. **Then the rest
  of their own stores** (same day): the reward shop, boss battles, questlines, world map, classroom (subjects, courses,
  lessons), answer ratings, creations, record sets, online reminders, art, the loop, training and cooking sessions and
  the Chronicles' moments. Still plain on purpose: the journal and passwords (own encryption), the `.jsonl` logs, and
  the saga's development records (Night School's, not the person's). Next: the `.jsonl` logs, the phone's Keystore.
  (Looked at 2026-11-08: `failures.jsonl`, `memory_corrections.jsonl` and the person's `life_events.jsonl` append raw
  lines, so sealing them needs a per-line sealed format, and the phone and the PC merge these logs line by line under
  different keys (DPAPI on the PC). That's a design change to the history every view reads, so it waits for its own
  careful pass; `memory_corrections.jsonl` holds only a category and an age, and is the least urgent.)
  **The Fix-It Log sealed (claude, engine, 2026-11-08 afternoon):** a per-line format wasn't needed: sync already
  carries each file's opened content (`open_bytes`) and writes the merge back through `atomic_write_text`, so each
  device seals with its own key. `failures.jsonl` (what was said, redacted) is now rewritten whole, sealed, on each
  stumble (lines still only added, the newest three fifths kept past 5,000), and `failure_state.json` with it. Those
  writes happen inside `undo_log.outside_undo()`, so "undo that" never takes a stumble back. **The history sealed a
  line at a time (same afternoon):** a scan found nearly every sealed store writing its records' names into the plain
  `life_events.jsonl` ("Added a person: ...", places, policies, goals, journal titles), so the history broke the seal's
  promise. Each line is now its own envelope as it's appended (`at_rest.LINE_SEALED`, `seal_line`: never rewritten,
  CLAUDE.md), read line by line (`open_lines`: a plain line from before still reads, one that won't open is kept as
  it is and skipped, never the history), and a sync merge written back is sealed line by line. Measured: opening all
  2,247 lines of the household's log takes about 5 ms. Lines written before today stay plain until the file is
  rewritten once with MIA closed (Zac's call: WAITING_ON; built, `python -m tools.data_key seal --history`, refusing
  while MIA is open). New sealed stores' history lines name no details (K-0150).
- Related: DEC-0035 (the password vault), DEC-0125

### DEC-0127: MIA becomes a product, sold by subscription, local-first
- Status: PROPOSED
- Proposed by: zac, 2026-11-08 ("We should plan for what it would take to get this polished and built to standards so
  that it is ready for selling... something that connects to a users phone and pc and doesn't store any of their
  data anywhere else... a paywall for access on a monthly subscription"; "Her files should be safe so that someone
  couldn't just bypass the paywall or copy her")
- Proposal (the plan: https://claude.ai/artifact/CXMdLtnXhy4XzUMAW4aLLR): MIA is sold as a monthly subscription that
  keeps each customer's data only on their own PC and phone; we run only billing (a payment provider), a tiny
  license check, and static downloads. Licenses are signed and checked offline with a grace period and a device
  limit; release builds are compiled, signed and self-checked; updates and new connectors need a valid license.
  Reverses DEC-0119 (MIA for Zac alone): Zac's own copy stays his.
- Open: price and trial; platforms at launch; bank linking (a small Plaid server, or CSV only); Tailscale or a relay
  away from home; the payment provider; a trademark search on the name.
- Related: DEC-0115, DEC-0119 (reversed if approved), DEC-0126, docs/SECURITY.md


### DEC-0128: MIA across your technology — Field Kit grows up
- Status: PROPOSED
- Proposed by: claude, 2026-11-08, from Zac's ask (MIA should "intuitively be able to communicate with other
  technologies… recognize them… install herself, and operate on my device," with real "cyber security" and the
  ability to "access and manipulate / merge with other technologies"), sharpened by the Echo Show turning out to be
  unconvertible — the lesson being that reliable interop comes from protocols and credentials you hold, not exploits.
- Proposal (`docs/DEVICE_FABRIC_PROPOSAL.md`): grow the existing Connected Device Framework (USB/serial, built) to
  the whole network. Four layers on `context.devices`: **perceive** (mDNS/SSDP/ARP/BLE discovery → a device
  inventory store), **identify** (make/model + capability profile + known CVEs, reusing the dependency-audit vuln
  pattern), **speak** (per-protocol adapters: Cast, DLNA, Home Assistant/MQTT, SSH to Zac's own hosts), **extend**
  (install MIA onto the Pi via the existing kiosk service, cast her panel to a screen, flash+provision behind the
  built flashing safety rails). Security role split: **defensive** home-network audit always on through the comms
  gate; **offensive/authorized testing** only against an owner-authorized target list, every intrusive action a
  person-approved `fabric.commit` (modelled on `browser.commit`), logged — no third-party targets, mass scanning,
  DoS or evasion (out of scope, not gated). First build is the read-only defensive half (discovery + identify +
  audit + a Field Kit screen), which needs no gate decision.
- Open: inventory scope (household vs device-level); how far into active testing and against which devices; Smart
  Home via Home Assistant or direct adapters; whether the inventory is sealed at rest (DEC-0126) — proposed yes.
- Related: DEC-0117 (the browser gate this copies), DEC-0126, DEC-0094/0101 (loops); ROADMAP 11 (Field Kit), 13
  (Smart Home); `core/dependency_audit.py`, `core/device_framework.py`, `core/port_scanner.py`


### DEC-0129: Areas and hubs — how MIA's apps are organized
- Status: ACCEPTED
- Decided by: Zac, 2026-11-08 00:14–00:25 (in conversation with claude), replacing the audit's seven-area proposal
  (Claude Doc 56xyaTxEQThT1vrYh484Ay).
- Decision: the sidebar is the **Dashboard**, then fifteen areas: Home, Garage, Plants and Animals, Health and
  Fitness, Recreation (Zac's rename of Adventures; Music goes here too), Security, Browser, Settings and
  Diagnostics, Finances, Business, Personal, Learning, Missions, Projects, Communications. Each area has its own
  **hub** screen (`hub.html?area=<id>`). An app can belong to more than one area and appears in each hub:
  Calendar (Personal, and on the Dashboard), Skills (Missions and Learning), Real Estate and Compliance (Finances and
  Business), Workshop (Business and Projects), Kitchen with its meal plans (Home and Health and Fitness, 00:27).
- Placements Zac named: Toolbox and Look in Garage (Look is also a button in the chat with MIA), Files in Personal,
  Good News Radio in Personal and as a Dashboard card, Music in Recreation. Pets move out of People into Plants and
  Animals; Maintenance shows the house's upkeep in Home (Home Upkeep: Real Estate's Home & Appliances tab, where buildings and appliances have lived since 2026-10-16) and the vehicles' in Garage (the Garage app is their upkeep).
- The Dashboard gains now playing, today's good news, recent pictures and the current or next trip. Communications
  becomes one screen (email drafts and mailbox, MIA's messages and her held-back ones, the message limit, people).
- Health and Fitness gains sleep, doctor and dentist visits, medications and supplements, and health records (Zac,
  00:25), kept in the person's own profile, sealed at rest (DEC-0126), never on a shared screen.
- Also raised (00:25): an ID wallet in Security for IDs, passports, insurance cards and registrations.
- How: `core/web_areas.py` holds the areas (one place to change), `shell()["areas"]` feeds the sidebar and the Apps
  page, `/api/hub/<area>` the hubs. Every app keeps its own page; only how they're found changed.
- Related: DEC-0113 (the canvas), DEC-0125 (parity), DEC-0126 (sealed data), DEC-0119


### DEC-0130: The Nexus — MIA's spatial home, and area colors
- Status: ACCEPTED
- Decided by: Zac, 2026-11-08 00:41–00:45 (his handoff "MIA — Spatial Interface & Nexus Design Architecture", a
  reference image, and his answers to the four questions in `docs/design/NEXUS_PLAN.md`).
- Decision:
  1. **The Nexus opens first**: a dark chamber with tall portals in an arc, one per area, around MIA's orb on a glowing
     platform, smoky RGB vapor drifting on black, the HUD along the top (Browser, Settings, MIA, Search; portrait,
     level, XP, missions). The Dashboard's day is one step in.
  2. **Portals:** DEC-0129's fifteen areas **plus Kitchen** (its own portal as well as inside Home and Health).
  3. **Area colors amend DEC-0023:** each area has a hue for its portal's frame, its light and its environment's
     ambient glow only. Buttons, selection and focus stay cyan; amber, red, green and gold keep their meanings (needs
     you, errors and destructive, ok, reward) and are never an area's hue. Where Muse set an atmosphere (H-0093) the
     area uses it: Kitchen cream, Health and Fitness the Workout orange, Garage the Workshop steel, Plants and
     Animals stays cyan (homestead, never green). The rest are Claude's picks for Muse to refine.
  4. **Style:** the 90s/2000s underground and liquid-morphing feel lives in motion (portals forming, environments
     flowing in) and the Nexus's backdrop (vapor, texture); panels and text stay Stark-clean and legible.
  5. Built as shared components (`web/spatial.css`, `web/spatial.js`), 2.5D first, every device at its own depth,
     reduced motion respected. Muse refines the art direction.
- Plan and milestones: `docs/design/NEXUS_PLAN.md`.
- Confirmed by Zac, 2026-11-08 06:31 ("go with your recommendations"): the area hues stay as above even though his
  concept images burned Garage orange and Plants and Animals green; the warmth lives in the portal pictures (Muse,
  H-0097), and amber stays the one "needs you" signal.
- Related: DEC-0023 (amended: area hues), DEC-0014, DEC-0017, DEC-0129

### DEC-0131: Compound maintenance triggers (meter OR calendar, whichever comes first)
- Status: APPROVED (Zac, 2026-11-08: "yes build compound triggers")
- Proposed by: claude, from the John Deere Z315E seed import (docs handoff): manufacturer schedules read "every 50
  hours OR annually, whichever comes first", but a MaintenanceTask had one trigger_type, which would force two
  independent recurring tasks and risk duplicate service.
- Decision (`core/maintenance_manager.py`): a meter task (runtime/mileage/cycles/condition) may carry an optional
  `calendar_fallback_days`. It is then due when the meter interval OR that many days since last completion is
  reached, whichever comes first (`calendar_fallback_due_date` / `calendar_fallback_days_until`; folded into
  `task_urgency` and `next_occurrence_date`). One `mark_complete` already resets both the meter baseline and the
  calendar date, so it stays one task with one service event. Backward compatible: no fallback = the exact prior
  behavior; serialization defaults the field to None. Tested store-by-case in `tests/test_maintenance_manager.py`
  (compound section), including the brand-new-mower case (annual reminder fires with zero hours logged).
  **On the screens 2026-11-08 (claude, design session):** the task form's "Or every (days), whichever comes first"
  (`calendar_fallback_days` on the maintenance_task record, so by voice too), and the due line says both sides
  (core/web_equipment.task_status / due_words).
- Related: ROADMAP 11 (Field Kit), the asset-intelligence seed import; `data/_import/` (private, uncommitted).

### DEC-0132: Generated environments — MIA builds the place around you
- Status: PROPOSED (Zac's direction, 2026-11-08; scope and tiering await his answers to H-0094's open questions)
- Proposed by: muse, from Zac's direction of 2026-11-08 — his study of AETHER's (@ae.t.he.r) orb and
  room-transformation reels — and his two extensions in the same conversation: shared generated places
  (a virtual bar at home, alone or with friends; friends cut into the same scene, each seeing it from
  their own perspective; meeting people in virtual places) and live people-editing (filters and
  accessories applied live; everyone in a scene dressed digitally for a style or theme).
- Decision:
  1. **Environment generation is a named MIA capability**: speak, and MIA generates the environment
     around you. Generation is an engine capability, never a surface fork — the PC builds; Quest is
     the dive surface; the Nexus (DEC-0130) is where generated places live as destinations (portals);
     glasses get the glance layer and, on Orion-class hardware later, generated overlays in real space.
  2. **Tier 1 — she builds it, you step in (near-term).** Spoken request → MIA composes/builds a scene
     on the PC from a room scan or a Nexus environment brief (minutes, honestly labeled) → step in on
     Quest. First scenes are places with jobs: walk the walipini before digging it, stand in a workshop
     layout before buying lumber, a focus room, a bar's first rough cut. Generated places persist in
     the Nexus and can be re-entered and revised by voice.
  3. **Tier 2 — shared generated places.** Friends present in the same generated scene, each from their
     own perspective. Everyone present is opted in. MIA hosts: scene coherence across viewers, the
     ambience, a presence in the place. The scene dresses its people too — filters, accessories and
     themed outfits on each person's presence, governed by the Public Square rule (point 5).
  4. **Tier 3 — real-time generation (frontier, no dates).** Speak and the room re-renders around you
     live; objects and characters persist across transformations; live overlays on co-located real
     people (the mustache on the friend across the table). Generation latency and Orion-class hardware
     decide when this tier opens; Tiers 1–2 build toward it.
  5. **Guardrails — light by design (Zac, 2026-11-08).** Restrictions stay light so the simulation stays
     general-purpose: MIA bans no genre or theme — any kind of game or environment can be simulated,
     combat, horror and mature worlds included. The control is **warnings before use**: every generated
     place carries content descriptors shown before entry (violence, mature themes, horror, flashing /
     photosensitivity, public or social), the host sets who may enter, and entering is always the
     person's informed choice — a rating at the door, not a ban list. What remains is not content
     restriction but protection: DEC-0002 holds absolutely: room scans/geometry of Zac's home stay local, never in
     this repo; public demos use a sample persona's room. Cloud generation is opt-in per service
     (DEC-0053 pattern); local GPU generation is the default. People are not props: no real person's
     likeness generated into a scene uninvited; no recording a shared space without everyone knowing.
     Live styling follows Zac's **Public Square rule** (set 2026-11-08): in a shared scene, styling
     anyone present is allowed by default, as filming in public is — the hard line is mocking or
     degrading edits, prohibited for everyone; anyone can lock their own look or strip an overlay off
     themselves instantly; a host's private scene runs on the host's stated policy, seen before entry.
     Tier 2 is friends-only; public social worlds need their own decision
     (DEC-0119 boundary). Generated places are entered by choice, never ambient interruption
     (DEC-0014). Generation costs beyond the local GPU stay visible; subscription questions stay with
     DEC-0127.
- Open (Zac's calls, in H-0094): approve direction/tiering; Tier 1's first scene; local-only vs one
  approved cloud generation service; Tier 2 friends-only as drafted.
- Related: DEC-0130, DEC-0128, DEC-0123, DEC-0127, DEC-0119, DEC-0114, DEC-0002, DEC-0053, DEC-0014; H-0094

### DEC-0133: MIA watches your email (and later payments) to fill records from life
- Status: PROPOSED (Zac approved in principle 2026-11-08 "I approve"; greenlight the scope/privacy before wiring)
- Proposed by: claude, 2026-11-08, from Zac ("why I want MIA able to watch my emails and payment info... to get info
  like that"), after Muse built the life-data pack by hand from his Gmail.
- Proposal (`docs/EMAIL_WATCH_PROPOSAL.md`): a read-only Gmail connector (OAuth `gmail.readonly`) polled on a
  schedule; code-defined extractors turn order confirmations, service receipts, bills, warranties and deadlines into
  typed proposals through `core/actions.py` (model parses, code decides, nothing applied without approval). Reuses
  core/connectors.py, core/inbox_classify.py, the maintenance/finance/real-estate managers. Privacy model is the
  point: read-only (never send/delete), local-first (raw bodies never stored — only extracted facts + message-id;
  parsing on the local model, nothing to the cloud), the OAuth token sealed at rest (DEC-0126), secrets stripped and
  never logged, opt-in/revocable per source, every fact a logged, undoable proposal. Payments come through Plaid, not
  by scraping card/account numbers from email.
- Open: gmail.readonly vs metadata scope; keep only facts vs optionally file receipts; which extractors first (orders
  + service receipts highest value); polling cadence; later providers.
- Related: DEC-0128 (device fabric), DEC-0126, DEC-0127; core/connectors.py, core/inbox_classify.py, core/actions.py
- **Parser and preview committed 2026-12-09** (claude, built 2026-11-08 and left uncommitted on the PC): `core/email_extract.py`
  (purchases, services, bills with a due date, warranty notices, deliveries, card and account numbers stripped), `core/email_inbox.py`
  (a read-only IMAP fetch) and `python -m tools.watch_email` (a preview that writes nothing). Not wired into any record.
  Since then DEC-0120's Inbox mail reader (`core/inbox_mail.fetch_receipts`, a sealed password, filing with Undo) already
  takes receipts, orders, services, invoices and warranties from the everyday mailbox, so the wiring left is the part it
  doesn't: a bill notice ("your bill is ready") updating his own bill, through that reader rather than a second IMAP path.
  Status stays PROPOSED until Zac says yes to that.

### DEC-0134: Living Worlds & The Convergence (interactive RPG / world-sim / experiential learning)
- Status: APPROVED for Phase 1 (Zac, 2026-11-08: "approve Living Worlds Phase 1 and start building the world/character
  data models"); later phases still proposed. **Phase 1 built 2026-11-08** (`core/living_worlds.py`): the data models
  — Universe, Campaign, Character and per-universe CharacterVersion — created and persisted through a sealed personal
  store (`living_worlds.json`, DEC-0126), with save/resume, id validation, independent per-version growth, and a
  life-event on every create. The model writes nothing (only code does). Not yet wired into PERSONAL_STORES/the app
  or the DM turn loop — that's the next step. Tested in `tests/test_living_worlds.py`.
  **Wired 2026-11-08 (claude, design session):** in PERSONAL_STORES, with a screen (`web/worlds.html`, core/web_worlds.py:
  worlds, campaigns, the character and its versions, quests, created through `world.*` actions) and voice tools
  (core/assistant_world_actions.py). Playing a turn (core/dungeon_master.py) is not exposed: it waits on Phase 2's approval.
  **Phase 2 APPROVED (Zac, 2026-11-08, when it was offered: "Lets build it and continue") + its core built** (claude,
  engine, commit 62b12952): `core/dungeon_master.py` — `take_turn` (the model proposes narration and typed intents,
  `validate` rolls d20 + the version's edge against each contested intent's check, `commit` writes only what passed),
  `model_proposer` on the local model with narration-only fallback, every turn a fictional life event, never real XP;
  `tests/test_dungeon_master.py`. This record wasn't updated when it was built (corrected 2026-11-08 overnight), so
  playing a turn is unblocked: its screen and voice tool are the design and parity sessions' to build on `take_turn`.
  The story so far (2026-11-08 overnight): each turn is kept in its campaign (`LivingWorldsBook.record_turn`/`turns_in`:
  what was done, what was narrated, what changed, what failed; the newest 200), and the last 5 go back to the DM each turn
  (`state["recent_turns"]`) so the story stays continuous.
  **Playing built 2026-11-08 overnight (claude, design session):** the action `world.turn` (core/web_worlds.py: a
  campaign in play, the character's version in it, what they do; runs `take_turn` with `model_proposer`, undoable),
  The Story So Far and "What do you do?" in the opened campaign on `web/worlds.html`, and the voice tool
  `play_world_turn` ("in my campaign I pick the lock"). The page's story is the book's turn history (`_story` reads `book.turns_in`).
- Proposed by: claude, 2026-11-08, from Zac's "MIA — Living Worlds" handoff (the Convergence multiverse saga).
- Proposal (`docs/LIVING_WORLDS_PROPOSAL.md`): a major subsystem turning MIA into a persistent-world DM, world
  simulator and experiential-learning guide, with an overarching cross-universe narrative (the Convergence) and a
  user-defined "Highest Self". Assessment finding: ~60% reuses/extends existing MIA infrastructure — the hardest rule
  (narrative model proposes, authoritative code validates/commits) is already MIA's core pattern (core/actions.py;
  "model phrases, code decides"); the game layer (DEC-0028: world_map, party/guild, missions), learning paths
  (DEC-0112), Chronicle Archive (DEC-0084), typed links, life_events event log and the store/seal pattern all map
  directly. Genuinely new: a provider-agnostic generative-artwork engine (local SDXL on Zac's RX 7900 XTX), the
  world-simulation loop, and the Convergence orchestration. Phased (8 phases); recommended first step is Phase 1
  (core data models as new stores + save/resume + character/world creation through the actions gate), small and fully
  testable. Privacy: local-first, opt-in reflection, never diagnoses (safety_floor stance), facts kept distinct from
  fictional mechanics.
- Open: near-term goal (recommend a playable solo DM, Phases 1-2, before the multiverse and art); rules system
  (custom vs SRD-like); local vs hosted image generation; how much autonomous sim compute is acceptable locally;
  multiplayer scope vs DEC-0119 (Zac-alone).
- Related: DEC-0028, DEC-0084, DEC-0112, DEC-0091, DEC-0126, DEC-0130

### DEC-0135: Two looks, picked per person: Spatial and Cards
- Status: ACCEPTED
- Decided by: Zac, 2026-11-08 05:29 ("we are building a cool new look for MIA but I also liked the previous designs
  ... and loved how that looked in the phone app. Maybe we can have selectable themes that change which variant of
  display you get? The spatial portal design or the organized cards design").
- Decision:
  1. **Spatial** opens on the Nexus (DEC-0130) and draws each area with its own room as a 3D room
     (`web/nexus3d.js`); **Cards** opens on the Dashboard and shows each area's hub as organized cards (the
     DEC-0113 canvas design). Every screen and feature is the same in both; only how you arrive and move around
     differs.
  2. **By device** is the default (Claude's pick, Zac's to change): spatial on the computer, cards on the phone.
  3. Each person's own setting (`display.style`, `core/display_style.py`): in Settings ("Look") and by voice
     ("switch to the cards look", `set_display_style`), per DEC-0125. The glasses keep their own flat look.
  4. The Nexus stays one tap away in the cards look (the sidebar and the bottom bar), and the Dashboard stays one
     tap away in the spatial look (Today).
- Related: DEC-0130, DEC-0113, DEC-0125, DEC-0017

### DEC-0136: Themes on top of the two looks, as data
- Status: ACCEPTED
- Decided by: Zac, 2026-11-08 05:35 (handoff "MIA — Selectable Interface Experiences & Multi-Theme Architecture":
  "One MIA. Multiple interface experiences. Unlimited visual possibilities.").
- Decision:
  1. Three layers: **MIA Core** (`core/`, the same for every look), **Experience** (DEC-0135: Spatial or Cards: where
     MIA opens and how you move around) and **Theme** (colours, type, materials, light, motion). Any theme works with
     either experience; no app is duplicated for a look.
  2. **A theme is data** (`core/themes.py`): the design tokens it sets, its panels' material (`web/themes.css`) and the
     3D room's light. Built-in and future custom or imported themes go through the same check: only allowed tokens,
     nothing that can break out of CSS or fetch from the network.
  3. **Meaning never changes with a theme:** amber (needs you), red (errors, destructive), green (ok), gold (rewards),
     rarity colours and area hues aren't tokens a theme can set; high contrast overrides every theme.
  4. Starter themes (Claude's first cuts, Muse refines): **Stark** (default, DEC-0023), **Y2K Cyber**, **Cyberpunk**,
     **Glass**. Picked per person in Settings' Look section or by voice (`set_theme`); applied live, cached on the
     device so pages open already themed.
  5. The Theme Studio comes in steps (preview and tweak, make and share with import and export, MIA designs one from a
     description, sound sets): `docs/design/EXPERIENCES_AND_THEMES.md` section 5.
  6. Zac, 05:48: the four starter themes yes; Y2K's loud graffiti yes (behind panels, faded where you read). The
     Theme Studio's step 2 (preview, tweak, save your own) is built; an accent that reads as a meaning colour or
     text under 4.5:1 contrast is refused in core.
  7. Zac, 06:31 ("all of the above"): Theme Studio steps 3 and 4 built: export and import as `mia-theme/1` files
     (`theme.import` through the same checks), and MIA designing a theme from a description, read in code
     (`core/theme_design.py`; `design_theme` by voice).
  8. Built 2026-11-08 overnight (the rest of section 5 and the devices line, under 7's "all of the above"): **Mix
     Two** (one theme with chosen parts of another, `core/themes.combine`, checked before saving; `mix_themes`),
     **sound sets** (a theme's chimes, one of five, every theme starting on classic so it's opt-in), and **the glasses
     take a theme's accent** lifted to read on the lens (`glasses_accent`).
- Related: DEC-0135, DEC-0023, DEC-0130, DEC-0017, DEC-0014, DEC-0125

### DEC-0137: Living Systems Framework — generalize the existing foundation, don't rebuild it
- Status: Approach APPROVED (Zac, 2026-11-08: generalize + isolate, don't build a new layer; prove reuse with
  missions). **Phase A + B built 2026-11-08.** Phase A — the real-vs-fictional boundary (`core/environment.py`):
  real|fictional|simulated with `require_real` raising `DomainLeak` at any real-authority sink, and an `environment`
  tag on every life event (default real) so real-life views filter to real and a campaign's events never read as
  real. Phase B — reuse proven: Living Worlds now has fictional **quests** (`assign_quest`/`complete_quest`) with the
  same assign-and-track shape as a real `Mission` (assigned_by), but tagged fictional and XP-free; a test shows a
  completed quest records only fictional events and earns no real XP. Real-life views (2026-11-08 overnight):
  every one reads the history through `events_for()`, real-only by default (the Life State, the Chronicle, the
  glasses' feed, the seasons, the Operating Journal, the Memory Vault, creations); the one direct reader, the
  household leaderboard (`core/party.py`), now checks `is_real` too, and a test fails on a new direct reader that
  doesn't. Next: the scenario engine (Phase C) when a concrete need appears.
- Proposed by: claude, 2026-11-08, from ChatGPT's "MIA — Living Systems Framework" handoff (a universal
  context/state/simulation/progression/intelligence foundation unifying Living Worlds and the real-world domains).
- Assessment (`docs/LIVING_SYSTEMS_ASSESSMENT.md`): MIA already implements ~80% of the proposed framework as working
  systems — context_assembler (memory/Life State), life_events (event/timeline), the store pattern + links (entities/
  relationships), mission_manager/pathway_manager/paths (goals/progression/learning), loops/benchmarks/corrections
  (continuous improvement, the doc's §9), and actions.py/safety_floor/communication_gate (validation — "reasoning is
  not authority", already enforced). So the recommendation is NOT a new universal abstraction layer or microservices
  (the handoff itself warns against those), but: (A) name the existing shared foundation and add the one genuinely
  missing guarantee — an explicit `environment` tag (real|fictional|simulated) on events/XP/scenario output, with a
  test that no fictional/simulated record reaches a real store or the real XP ledger (the §7 isolation requirement);
  (B) prove cross-domain reuse with Living Worlds + one real domain (homestead or projects) on the same primitives;
  (C) a small scenario/what-if engine over the existing calculators (build_calcs, finance, maintenance projection),
  everything tagged `simulated`, never auto-committed; (D) planning/orchestration only where a concrete need appears.
  Generalizes DEC-0134 (Living Worlds), doesn't replace it.
- Open: confirm "generalize + isolate, don't build a new layer"; second domain to prove reuse (homestead vs projects);
  timing of the scenario engine.
- Related: DEC-0134, DEC-0094/0101, DEC-0112, DEC-0092, DEC-0126

### DEC-0138: "Do you prefer this response, or this one?" — learning the person's answer style
- Status: APPROVED + built (Zac, 2026-11-08: "MIA needs a do-you-prefer-this-response-or-this-one function to better
  train how I prefer her to respond... experiment with different communication styles and info layouts and adjust").
- Decision (`core/response_style.py`): now and then MIA offers the same answer two ways, differing on one style
  dimension — **length** (brief/standard/detailed), **format** (prose/bulleted/mixed), **tone** (warm/neutral/direct),
  **lead** (answer-first/context-first). The person picks; `StyleBook` records it (sealed personal store), derives the
  preferred value per dimension and how settled each is (`confidence`), chooses the least-settled dimension to A/B
  next (`next_experiment`), and emits a plain-words `style_instruction` for the phrasing layer. Facts never change —
  only phrasing/layout ("the model phrases, code decides"). Events are real (DEC-0137). Built + tested; the surface
  (rendering the two variants and the A/B choice) and feeding `style_instruction` into the model prompt are the
  wiring step.
- Related: DEC-0067 (answer ratings 👍👎), DEC-0137 (environment), DEC-0126 (sealed at rest); core/person_settings.py

### DEC-0139: One map of everything that makes MIA (docs/MIA_MAP.md)
- Status: APPROVED + built (Zac, 2026-11-08: "everything she learns and does needs to be organized and categorized and
  mapped into a distinguishable map of the total system architecture, capabilities, decisions, loops, user
  preferences, etc… so MIA and everything that makes her is easy to understand").
- Decision (`core/system_map.py`): one generated page, `docs/MIA_MAP.md`, that gathers the already-existing but
  scattered sources into one categorized picture — architecture (the code atlas), decisions (docs/DECISIONS.md, by
  status), capabilities (the Assistant tools), improvement loops (DEC-0094/0101, by area), the dev-knowledge she
  writes as she's built, her night-school learnings (DEC-0100), what she keeps (personal/household stores and what's
  sealed, DEC-0126), and how the person shapes her (the answer-style dimensions, DEC-0138). `assemble()` returns the
  structured map (so MIA can answer "what are you made of?"), `render()`/`main()` write the page; every source is read
  defensively so a broken one is a noted gap, never a crash. Regenerated on demand: `python -m core.system_map`.
- Related: DEC-0104 (code atlas), DEC-0094/0101 (loops), DEC-0105 (dev knowledge), DEC-0100 (night school),
  DEC-0126 (sealing), DEC-0137 (living-systems assessment), DEC-0138 (style preferences)
### DEC-0140: MIA paints, on the PC's own graphics card, and uses what she paints
- Status: ACCEPTED
- Decided by: Zac, 2026-11-08 06:47 ("She should also be able to be prompted to generate art assets and use them in her
  program, like if you wanted the background to show a fantasy castle/village scene").
- Decision:
  1. **Local first:** MIA paints through ComfyUI on the PC (RX 7900 XTX, ROCm on Windows; setup in
     `docs/ART_ENGINE.md`), reached only at `art.engine_url` (127.0.0.1:8188 by default). Nothing is sent to a cloud
     service (DEC-0053: one only once Zac approves that service).
  2. **Her style, code-held rules:** the prompt is built in code around the person's words for the use (a backdrop:
     a wide atmospheric environment; a portal: a framed scene), always without text, logos or people. She refuses
     sexual content, gore and a real person's likeness (`core/art_studio.problem`).
  3. **Kept as theirs:** each picture goes in the person's own folder (`art.json`, `art/<id>.png`; a personal store)
     with what it was painted from; deleting is an action (`art.delete`), the file kept aside so undo works.
  4. **Used in MIA:** a picture can be a theme's **backdrop** (DEC-0136): behind every page, faded where you read, and
     on the 3D room's far wall. Asked for by voice as the background ("paint me a fantasy castle village for my
     background"), it goes up by itself when it's done, on the person's own copy of their theme, undoable. In the
     Theme Studio: paint, pick one of yours, set its strength.
  5. **One worker thread per painting**, scoped to `core/art_studio.py` (CLAUDE.md): it only talks to the engine and
     writes a staging file; finished paintings are taken in on the main thread (`settle`, when the shell is read).
- Portal pictures built 2026-11-08 (overnight, claude): **Portal Pictures** (`web/portals.html`,
  `core/portal_pictures.py`): each area's Nexus portal shows the person's own painting if they put one there (a personal
  setting, `nexus.portal_pictures`; the action `portal.picture`, undoable), else Muse's; "paint a misty forest for the
  Plants portal" paints one and it goes in that portal when done; `set_portal_picture` by voice.
- Next uses (not built): a generated place's
  backdrop (DEC-0132), sound and more asset kinds.
- Related: DEC-0136, DEC-0130, DEC-0053, DEC-0132, DEC-0002

### DEC-0141: Standing directions — values MIA holds and gently encourages
- Status: APPROVED + built (Zac, 2026-11-08: "MIA should be aware of my goal to go from consumer to producer and
  encourage me to produce — make stuff myself, clean up and restore before buying new, 3D print, upcycle, thrift and
  design my own clothes, produce my own natural foods and eliminate processed, produce in every way possible").
- Decision (`core/direction.py`): a person can set standing **directions** — the values they're steering their life by.
  Each is a title, the value in their words, and how MIA should encourage it. A `DirectionBook` (sealed personal store,
  DEC-0126) holds them; `context_block()` puts the active ones into "what you know about this user" on every chat turn
  (`build_user_context_block`), framed so MIA leans her suggestions that way when it genuinely fits — the make/restore/
  upcycle angle before buying, the from-scratch natural-food version — but never preachy and never at the cost of the
  quick answer they asked for. The directions live only in the person's own profile; none are hard-coded. Zac's first
  direction (consumer → producer) is set in his profile. Built + tested. A proactive nudge is also built: `_check_direction_nudge` raises one of a direction's short
  prompts through the communication gate at most every few days (topic `produce`), so she gently encourages without nagging.
- Related: DEC-0054 (life notes), DEC-0067 (what she remembers), DEC-0137 (environment), DEC-0126 (sealing)

### DEC-0142: MIA describes herself from facts, not guesses
- Status: APPROVED + built (claude, 2026-11-08, on the Night School self-knowledge directive).
- Decision (`core/self_knowledge.py`): when asked "what are you / what can you do / what are you working on / what do
  you know about me", MIA answers from real data, never the model improvising (the self-description drift the
  capabilities doc warns of). `about_me()` reports her real scale from the system map (DEC-0139) — files, ~tools,
  loops, decisions, how much is sealed; `my_focus()` reflects her Night School directive (DEC-0100); and
  `what_i_know_about_you(context)` is grounded in the person's own stored directions, memories and learned answer
  style, honest about how little it knows when there's little. Every source is read defensively, so a gap is quiet,
  never a crash. Next: feed these into the "how-to question about MIA" grounding so her spoken answers use them.
  **Done 2026-11-08 (claude, engine):** a how-to question about MIA herself (`about_herself`: how she works, learns,
  remembers, is built, what she's working on; not a how-to about one of her apps) gets `grounding_block()` in its
  system message: her scale, her focus and what she knows about the person, "answer about yourself from these, never
  from a guess". The scale is kept ten minutes for answers (half a second to read); the About page reads it live.
- Related: DEC-0139 (system map), DEC-0100 (night school), DEC-0141 (directions), DEC-0138 (answer style)

### DEC-0143: MIA reminds you of what you can already go do, and seeds the made life
- Status: APPROVED (Zac, 2026-11-08) + built (claude). Two proactive encouragements, both grounded, both paced by the
  communication gate so they stay gentle and never nag.
- Decision — **capability reminders** (`core/capability_reminders.py`): now and then, "did you know you could go do X
  right now?" — a subtle, affirming redirect that meets Zac where he is and helps get him on track, never a new task
  or a value to live up to. The daily check (`_check_capability_reminder`) gathers a real, right-now ability from
  live state — a learning path he's a step from advancing (`core/paths.py`), a project he started and parked
  (`core/project_manager.py`) — and the composer wraps one in a warm, low-pressure frame. Empty in, empty out, so it
  never fires without a true thing behind it. Every few days, through the gate (topic "capability", auto-covered by
  the `checks.dismissed` loop).
- Also — **whimsy seeds** (`core/whimsy.py`, committed 2026-11-08): Zac's standing directions (DEC-0141) become a
  concrete daily invitation toward the slow, made, artsy life — composed from real facts (the season, the workshop
  shelf, his own words), the direction nudge preferring a seed over the canned line. Facts in code, the model only
  phrases; nothing personal hard-coded; only fires for a direction he actually set.
- Related: DEC-0141 (directions), the communication gate (`core/communication_gate.py`), DEC-0112 (learning paths)

### DEC-0144: Development Intelligence & the Convergence — a thin strategic coordinator, not a rebuild
- Status: APPROVED (Zac, 2026-11-08: "build the first slice"; proving domain **homestead, then the rest**) +
  **Phase 1 built**: `core/development_engine.py` — a development profile read from real state, a transparent score
  with compounding value (what a project unlocks), and `next_step` (the highest-value doable move with its reasoning,
  or a seasonal wait / savings target / prerequisite), all `simulated`, never committing; seeded with a homestead
  catalog grounded in `plan_library`. The Zero-to-Something benchmark is `tests/test_development_engine.py` (11
  tests). Development edges on `links.py` were left for Phase 2: candidates carry their own requires/provides/unlocks
  graph, which was enough to prove prioritisation, so the stored graph waits until real projects are linked.
  Next: "what should I do next on the homestead?" as a tool and a screen control (DEC-0125), then Phase 2.
  **Deep next steps (Zac, 2026-11-08: "processes built in that ensure the steps it recommends are truly the best next
  steps... going straight to selling plant starts without any kind of building the infrastructure... wouldn't be a good
  idea"):** `next_step` now looks ahead — each goal's whole path (`path_to`, made or upcycled before bought), weighed
  value against money and hours (`_worth`, so an unknown budget never makes an $800 build look cheap), and the first step
  of the best path recommended with its path and checks (`readiness`). The catalog gained the seed-starting chain
  (toilet-roll cups / bought trays, a scrap shelf / a bought one, seed mix, a first batch as proof, a stand built after
  the proof), and tests hold the rules: revenue needs proof and an outlet, an outlet needs proof, every need has a way to
  get it, every candidate has a path. `plan()` carries `next.goal`, `next.path`, `next.checks` for the What's Next screen.
  **Deeper chains (2026-11-08 overnight):** the flock the same way (a coop, then a feed bin and a small laying flock in
  spring, eggs before selling them; a flock in the records means the coop and the bin exist), and a compost bin's first
  finished compost as made seed mix, slow, so a path takes it only when nothing quicker meets the need. Compounding
  value is now a step's share of the work to reach what it unlocks (a $25 bin isn't credited with a flock that also
  needs a $300 coop), and seasonal income is spread over the year (selling starts: spring only).
  **And the year (same night):** preserving (a canning setup in harvest season, a first batch put up), food sold only
  after the state's cottage-food rules are checked, and that check only once there's something to sell; a greenhouse
  waits for a level, drained site. A path's value is discounted by the months until its seasonal steps can happen, so
  summer says preserve the harvest, winter says build the seed shelf, and September with jars on hand says check the
  rules and sell them rather than starting toward spring seedlings. **And (same afternoon, walking the year again by
  hand):** what's already on hand is never recommended again (`met`: compost going means no compost bin), and a stand
  for selling food waits for the cottage-food rules (`needs`: a stand for jars the state won't allow is money for
  nothing), while one for seedlings doesn't.
- From: ChatGPT's two handoffs, pasted by Zac 2026-11-08 — "Real-World Development Intelligence" (Homestead/Business
  Architect) and "The Convergence" (unified progression + living campaign). Both ask, in their own section 11, to
  inspect the architecture and propose before building, reusing MIA's mission/progression/memory/campaign systems.
- Finding (`docs/DEVELOPMENT_INTELLIGENCE_PROPOSAL.md`): these are a sharper restatement of DEC-0137's Living Systems
  Framework, which Zac already approved (generalize + isolate, don't rebuild; `docs/LIVING_SYSTEMS_ASSESSMENT.md`
  found ~80% exists). MIA already has the Mission/Execution system (`mission_manager`, `questlines`), Progression
  (`leveling`, `skill_manager`, `achievements`), the Project Architect (`project_manager`, `plan_library`,
  `build_calcs`), the campaign spine (`intent_manager`, `why_graph`, `life_events`+`links`), a real-life Dungeon
  Master (`work_dungeon` DEC-0046, `questlines`, `living_worlds`), and the Two-Layer Reality Model already enforced
  (`core/environment.py`, DEC-0137). The genuinely-new work is a **Development Intelligence Engine** (development
  profile → compounding-value prioritizer → logical-next-step), a **cross-domain dependency/opportunity graph** (new
  edge kinds on `links.py`), a thin **unified Campaign** view over `intents`, and later a **Business** domain. All
  advisory/`simulated` — nothing commits a real change except through `actions.py` with the person's approval.
- Proposed first slice: `core/development_engine.py` (read-only advisor over existing state) + development edges on
  `links.py` + a Zero-to-Something **benchmark as a test** (the docs' §10/§12 acceptance test, executable). No new
  progression/mission/memory/campaign engine.
- Decided: (1) Phase 1 approved and built; (2) homestead proves reuse first, then the other domains (Zac chose it
  over claude's workshop recommendation, and merged the homestead repo in: DEC-0145). Still open: (3) timing of the
  later phases vs. the device fabric (DEC-0128) and filling MIA with his life.
- Related: DEC-0137, DEC-0134, DEC-0046, DEC-0112, DEC-0118, DEC-0109, DEC-0143, DEC-0145

### DEC-0145: MIA Homestead becomes part of MIA (homestead/)
- Status: APPROVED (Zac, 2026-11-08: "merge the homestead repo into the MIA repo honestly because that's just another
  part of her"). **Merged locally, waiting on Zac's OK to push** (the safety check holds back publishing another
  repository's history onto master without his explicit yes).
- What: `github.com/TheKingCS/mia-homestead` (greenhouse/aquaponics control, simulation-first, no hardware yet) is
  brought in with `git subtree add --prefix=homestead`, all 94 commits of its history kept. The merged tree is
  byte-identical to GitHub's (same tree hash), and the PC's lab copy matched GitHub exactly, so nothing newer was
  left behind.
- How it fits: a self-contained subsystem. `homestead/` keeps its own `CLAUDE.md`, `requirements.txt` (PyYAML),
  database and scenario suite, run from inside `homestead/`; its `core/` is its own package. MIA's `core/` never
  imports it; the two talk through snapshots (`core/homestead_manager.py`), as before. A root `pytest.ini`
  (`testpaths = tests`) keeps MIA's suite to `tests/` so the two `core` packages can't collide: collection is
  unchanged (5,700 in the clean tree; the main tree's 9 more are the uncommitted email tests). MIA's atlas and
  documentation scanners are scoped to MIA's own folders, so `homestead/` doesn't touch them.
- Checked: in a separate venv its scenario suite runs 242 of 245; the 3 that fail are the rsync sync scenarios,
  because rsync isn't on Windows (they pass on Linux and the Pi). The self-audit adds only "run main.py once first"
  on a fresh database.
- Where it is: branch `homestead-merge` in the worktree `C:\Users\zacrh\MIA-merge-homestead` (commits `2e1b500f`,
  `fd71cb15`). On Zac's yes: `git merge homestead-merge` into master and push; then remove the worktree. Afterwards,
  update `core/homestead_manager.py`'s docstring (it still names the separate repo) and regenerate the atlas.
- Next: decide whether homestead's own pieces (its assistant, scenarios, the hardware drivers) become MIA modules
  over time, or stay a subsystem MIA reads; the development engine's homestead catalog can then read its real
  state.
- Related: DEC-0144, DEC-0137, DEC-0015 (the Pi comes later)

### DEC-0146: The magic is in the connections: MIA ties what you say to what you started
- Status: APPROVED (Zac, 2026-11-08: "MIA needs some loop to identify ways her systems can interconnect and become
  more seamless. The magic is in the connections.") + built (claude).
- Decision (`core/connections.py`): before each everyday turn (after the danger check, never in a private or personal
  conversation) MIA looks for a tie between what was said and something open that began at least a week ago: a
  project, goal or mission, or an idea or goal set aside (`life_notes`). First through the link graph, from a thing
  the words name (an asset, a material, a skill) to an open project on the far end; then by a distinctive shared word.
  A thing named outright is the topic, not a connection, and finished things never come back. One per thing is kept
  (`connections.json`, sealed), held back two hours so it lands in a later conversation, and carried into the
  everyday conversation's system message only (never the "talk it out" path or a turn about faith or meaning),
  framed "only if it fits naturally, one sentence, then let it go." Her next reply settles it: named → mentioned;
  two weeks unmentioned → expired; not raised again for a month.
- The loop Zac asked for, two of them (`core/loops.py`): `connections.landed`, the share she brings up rather than
  lets expire (floor 0.3 from 5); and `connections.unlinked`, the system side: ties found only by shared words between
  a named thing and an open project, counted by kind pair (material↔project...), never by name. Those are places her
  link graph doesn't connect her systems yet; more than 3 in a month opens a task to teach it.
- Not yet: researching a new possibility before raising it (Night School or her browser). **"Don't bring that up"
  built 2026-11-08 (claude, design session):** `ConnectionBook.decline`/`allow` and a quiet list `_recent` respects;
  the Connections page in Personal (web/connections.html, core/web_connections.py: `connection.decline`,
  `connection.allow`) and the voice tools dont_bring_that_up and list_connections. **Derived links (claude, engine,
  2026-11-08 overnight):** ties the stores' own fields already say are now in the graph (`core/links.py`: a mission
  PART_OF its project and trip, a skill BUILDS_ON its prerequisites, a trip PART_OF its expedition, a job USES its
  workshop recipe, a recipe USES the materials its lines name, a policy RELATED_TO its asset, a project RELATED_TO the
  skills it trains), so a remark about a skill or a trip ties through the graph to the project or mission behind it.
  USES and BUILDS_ON are new relations, never the waiting words, so the Life State's "what waits on what" stays the
  person's own stated dependencies. **Research before raising one (claude, engine, 2026-11-08 overnight):** a kept
  connection carries what MIA found about it in her own offline sources (`connections.research`): a plan on the plans
  shelf only when it really is one (two shared words, or all of a one-word name), the best sourced note in her
  specialists' workbooks with its source (said "not yet confirmed" when it isn't), an article about it in her offline
  reference library when packs are installed (its title must name the thing), and what's on the workshop shelf
  that it names; at most two, never the network, said with the connection so she brings something new with it.
- Related: DEC-0054 (notes from conversation), DEC-0108 (interconnection audit), DEC-0094/0101 (loops), DEC-0126

### DEC-0147: The Woodworking Studio — one design of real parts, and one Make pattern for every craft
- Status: PROPOSED (claude, engine, 2026-11-08), awaiting Zac. Nothing built.
- From: ChatGPT's "MIA Development Handoff: Woodworking Studio", pasted by Zac, plus his note that baked goods,
  produce, the flock "and more could share this same structure". The handoff's own sections 7-8 ask for the audit,
  structure, data model, interface, MVP, risks and tests before building, and not all five phases at once.
- Finding (`docs/WOODWORKING_STUDIO_PROPOSAL.md`): about two thirds exists — workshop recipes with materials, cut
  lists, tools and steps checked against stock (`core/craft_recipes.py`), cut lists packed in code with kerf and waste
  (`core/build_calcs.py`), 15 sized plans (`core/plan_library.py`), materials and receiving, projects and jobs, pricing
  and margins (`core/business_book.py`), goods by batch, local vision for "how is this built?" (`core/sight.py`). The
  missing core: actual lumber sizes (today only 2× widths are real), a design made of parts that every output derives
  from, 2D drawings, a printable plan, and per-part structural labels (verified / estimate / assumption, a
  professional flag for anything load-bearing).
- Proposed first version: `core/lumber.py` (nominal → actual, used by build_calcs too) → parts on a recipe and
  `core/design.py` (cut list, bill of materials, stock check, cost from parts) → SVG front/side/top views → the
  structural flag and labels → the design session's Studio page and a printable plan, the parity session's voice tools.
- Open for Zac: (1) approve that first version; (2) a woodworking-only Studio, or one shared Make space for the
  workshop, kitchen and bakery, garden and flock with woodworking first; (3) 2D views first or wait for 3D; (4) a
  print-ready page or a generated PDF.
- Related: DEC-0030, DEC-0036, DEC-0118, DEC-0120, DEC-0141, DEC-0144

### DEC-0148: Natural Momentum — help good mornings happen again, and stay out of their way
- Status: APPROVED (Zac, 2026-11-08: "Yes and go with all your recommendations"): the first slice; Faith only
  through the shared grocery list and a message MIA drafts that he sends (no account for her, DEC-0119 holds); MIA
  learns from what's logged plus "I did X" by voice, never a daily "what did you get done?"; the flow guard holds her
  non-urgent messages. **And (same message):** "anything I talk about or say I did X today should be evaluated for
  how MIA can incorporate it into missions or track it": every activity he says he did is recorded in his history and
  checked against his routines (counted), open tasks and mission objectives (offered to tick off), and what he keeps
  doing untracked (offered as a routine).
  **Built (claude, engine, 2026-11-08 evening):** `core/did_it.py`: a message that's only what he did is answered by
  code before the model (after the workout and meal commands, and stepping aside for a passing mention about a kept
  record): each activity a `did` line in his history, a routine it names counted through `routine.log`, one offer
  for the first other one (an open task: `task.done`; a mission's tally objective: `objective.tick`; said on another
  day lately, or "I've been ...": `routine.add`), done on a yes as him, undoable. With a question in the message the
  model answers and the activities are kept after, routines not counted there. `core/momentum.py`: runs (3+ within
  45 min each), findings as counts (what started them, the time of day, a day off, a full night before), chains (B
  after A 3+ times and half of A's times), flow (2 done in 30 min), one easy start in his usual hour, tomorrow's prep
  before a shift; the gate holds everything but the urgent while he's in flow; the daily check `momentum` offers
  the easy start and the prep through the gate, once a day each. Faith: nothing built for her (DEC-0119 holds).
  **Screen built (claude, design, 2026-11-09):** How Your Good Runs Go on the Operating Journal (`core/momentum.picture`)
  and Good Runs on the glasses' Operating Journal card; counts only.
- From: Zac's handoff "Natural Momentum & Flow State Optimization" (a morning where waking naturally and coffee led
  to the dishes, laundry, the kitchen, the dev list and getting ready, without forcing it). Its section 10 asks to
  find what exists first and not duplicate it.
- Finding (`docs/NATURAL_MOMENTUM_PROPOSAL.md`): most of it exists — rhythms (The Loop, Work Dungeon shifts),
  sleep (Health), routines, the Operating Journal, the history, "you could go do X" (capability reminders), Presence,
  the communication gate (5 a day, no nagging), the dismissed loop, the dev agents (missions, council), the Kitchen
  and her browser. Missing: momentum windows, task chaining, recognizing flow, tomorrow's prep.
- Proposed first slice, from records already kept (no new tracking): `core/momentum.py` (windows of 3+ things done
  within ~90 min, what began them, counts never rules), chains as counts offered once through the gate, a flow guard
  in the gate (2+ done in 30 min: non-urgent offers held), one easy start in his usual momentum hours, one evening
  prep line from tomorrow's schedule and prep he's done before, feedback through the dismissed loop; no scores.
- Open for Zac: (1) approve the slice; (2) Faith and delegation vs DEC-0119 (recommended: the shared grocery list and
  a drafted message he sends, no account for her); (3) how MIA learns what he did (recommended: what's logged, plus
  "I did X" by voice); (4) the flow guard (recommended: yes).
- Related: DEC-0047, DEC-0097, DEC-0119, DEC-0141, DEC-0143, DEC-0044

### DEC-0149: Trade Master — professional job procedures, diagnoses and apprentice programs for every trade
- Status: APPROVED (Zac, 2026-11-08): (1) yes; (2) first the greenhouse, the coop, the workshop and cold storage,
  "and then all home building with a loop for constantly adding more depth to the knowledge base"; (3) licensed work
  walked through where a homeowner may legally do it under a permit, with the stop rules; (4) "MIA needs to be held to
  a high standard to be able to provide thorough and complete instructions": a quality standard in code that every
  job must meet (a test fails on one that doesn't), each job still marked drafted until a person confirms it; (5) one
  specialist per trade.
  **Built (claude, engine, 2026-11-08 evening):** `core/trades.py` (jobs and diagnoses as data; nine stop rules in code;
  `problems()`, the standard: a scope, a permit note pointing to the local office, hazards, PPE, tools, materials, a
  planning phase first and an inspection phase last, 12+ steps each with why, what to watch for on half, hold points
  through the job, the stop rules its own steps call for, 2+ sources; a diagnosis's every branch ends at a check, a
  cause or a professional; `WANTED`, Zac's order, 46 to write), `core/trade_jobs.py` (the hoop house, the coop, the
  workshop on a slab, the cold room, and the running toilet; all drafted), `core/trade_session.py` and
  `core/trade_actions.py` (step by step, holds refused until "checked", why and watch-for from the step, a stop rule's
  words end it, `trade.*` actions, the voice in code, a job planned as a mission with a phase per objective counted
  step by step, the model's context grounded in the job and step), `core/carpentry.py` (the apprentice program, three
  stages), six trade specialists, and two loops: `trades.depth` (opens a task for the next wanted job weekly) and
  `trades.finished`.
  **Screen built (claude, design, 2026-11-09):** `web/trades.html` (`core/web_trades.py`, `/api/trades`) and the
  glasses' Workshop card panel "The Job" (`core/glasses_cards._trade_job`).
- From: Zac, 2026-11-08 ("just like Homesteading is Construction ... walk me through step by step of any home
  construction, repair, or diagnosis jobs with industry standard professional steps so nothing is missed ... She
  should become a Trade master and be able to teach an entry level Apprentice": carpentry, plumbing, HVAC,
  electrical, appliances, siding, roofing, "and more"; "this same idea should be implemented for many other
  processes").
- Finding (`docs/TRADE_MASTER_PROPOSAL.md`): the pieces exist (the Construction specialist's sourced notes, the plans
  shelf and calculators, learning paths, cooking and training sessions, missions, maintenance, Sight, the reference
  library). Missing: a professional job procedure (stop rules, permits, hazards, tools, materials, phases, steps with
  why and watch-for, hold points), diagnosis trees, an apprentice program per trade, and conversation grounded in them.
- Proposed first version: `core/trades.py` (jobs and diagnoses as reviewed, sourced data; stop rules in code), a job
  session (step by step, hold points waiting for "checked"), a job as a mission (phases as objectives, materials to the
  shopping list), diagnosis sessions, apprentice programs on `core/paths.py` (Carpentry stages 1-3 first), one
  specialist per trade; ~10 starter jobs and 6 diagnoses across trades.
- Open for Zac: (1) the direction and first version; (2) which jobs first; (3) licensed work (recommended: walk
  through it where a homeowner may legally do it under a permit, with the stop rules); (4) who checks the content
  (recommended: a licensed tradesperson for electrical, gas and structural, Zac for the rest); (5) one specialist per
  trade.
- Related: DEC-0109, DEC-0112, DEC-0118, DEC-0123, DEC-0144, DEC-0147

### DEC-0150: The aquaponics greenhouse: build it with MIA, then hand it to her
- Status: APPROVED (Zac, 2026-11-08): (1) "Yes safely merge homestead into MIA" (merged locally and verified: MIA's
  suite unchanged at 5,955 passing, the node's scenarios 242 of 245 as before, the 3 needing rsync; the push itself
  was held by the session's safety check and waits for Zac to push or allow it); (2) the first version; (3) the
  snapshot by hand and fetched over the home network or Tailscale now, a live link later; (4) MIA monitors and
  proposes, the node and its safety MCU act; (5) the pilot cell first. **And (same message):** "MIA needs to be able
  to flash/program the pi and other components and help me set them up when it comes time. Maybe have like preloaded
  configs set up and all internal info able to be pushed by MIA": provisioning (flashing the safety MCU's firmware
  from the PC over USB, preparing the Pi, configs generated in advance from the node's own templates, pushed to the
  node), each step a person-approved action with the stop rules, secrets from the vault and never typed by a model.
  **Built (claude, engine, 2026-11-08 evening, committed locally on top of the merge; it all goes up with Zac's
  push):** three Trade Master jobs for the pilot (`aquaponics_system`, `aquaponics_controls`, `aquaponics_commission`,
  an Aquaponics systems trade, each to DEC-0149's standard); `homestead/viewer/serve_exports.py` (the node serves its
  two exports, read-only, nothing else); `core/greenhouse_link.py` ("take over the greenhouse [at <address>]": every
  sensor a monitor, new critical alerts urgent and warnings timely through the gate, once each, readings into the
  grow lab's series every half hour a sensor, a status line, the node known from its own generated FEATURES and BOM
  documents, only from an address on his own network; a dropped dashboard_state.json works too);
  `core/greenhouse_provision.py` ("flash the safety MCU": the ESP32 found by its USB chip, PlatformIO's upload on a
  "yes, flash it"; "prepare the Pi": an SSH key, preloaded configs from the node's own templates with every comment
  kept and the SMTP password left empty, the Imager steps with the Wi-Fi password typed by him; "push the greenhouse
  to <host>": the node and its configs over SSH and its install, on a "yes, push it"); the `greenhouse.reporting`
  loop. The live link (answer 3c) is built too (2026-11-09: the node's dashboard and digital twin served read-only by its export server; "show me the greenhouse live", and "how's the greenhouse?" read fresh). Not yet: a screen (the design session's). The vault-to-node secret push is built (2026-11-09, below).
  **And (2026-11-08 night):** `core/greenhouse_setup.py`, the whole setup as one ten-step sequence: "let's set up
  the greenhouse" and "what's next?" name the step, its device, what it needs and the words to say, each step done
  from the record (a job finished, `mcu_flashed`/`node_pushed`, PlatformIO found, the Pi prepared, the node read).
  **And (2026-11-09):** the node's email password from the vault (`greenhouse_provision.push_secret`): "send the greenhouse its email password" names the vault login by title, "yes, send it" sends it over SSH on standard input into the node's config (owner-only), the vault never unlocked by MIA, the password never in a command, log or reply; step 8 of the setup sequence.
- From: Zac, 2026-11-08 ("walk through and execute the steps for building out the aquaponics greenhouse ...
  understand what technologies go into it, what she is able to connect to and configure ... build it and essentially
  pass her to it, so that she can integrate and monitor everything she has set up for monitoring").
- Finding (`docs/AQUAPONICS_HANDOFF_PROPOSAL.md`): most of it is MIA Homestead (`homestead/`, waiting on the DEC-0145
  push): the Pi brain and ESP32 safety MCU, aquaponics/climate/power modules that declare their capabilities and
  hardware (a live BOM and features list), Atlas Scientific drivers, a simulator, a device setup convention, day-one
  readiness, experiments behind approval, auto-revert, its own assistant. MIA has snapshot ingestion (by hand), the
  grow lab, What's Next, Trade Master. Missing: the build as Trade Master jobs, MIA reading the node's registry, an
  automatic link, and the node's sensors and alerts as MIA's monitors.
- Proposed first version: three Trade Master jobs (build the system, install the controller and sensors, commission
  and cycle), the node's registry as her knowledge, "take over the greenhouse" (snapshots fetched over the home
  network or Tailscale, every sensor a monitor, critical alerts urgent through the gate, readings into the grow lab, a
  daily line), control staying with the node and its safety MCU (MIA monitors and proposes).
- Open for Zac: (1) the homestead push (DEC-0145, needed first); (2) the first version; (3) how MIA reaches the node
  (recommended: fetching snapshots over the home network or Tailscale now, a live link later); (4) MIA monitors and
  proposes, the node acts (recommended: yes); (5) the pilot cell first (recommended: yes).
- Related: DEC-0030, DEC-0128, DEC-0144, DEC-0145, DEC-0149

### DEC-0151: What MIA runs on, and what breaks without it (the personality plan's phase 3)
- Status: PROPOSED (built, read-only and removable, under Zac's /goal of 2026-11-09: "build it out to full
  functionality ... without stopping for my input"; it waits on his approval like any decision)
- Proposed by: claude, 2026-11-09
- Decision: phase 3 of `docs/PERSONALITY_AND_ECOSYSTEM_AUDIT.md` (T-0007), as `core/service_map.py`: every
  service, device and package MIA relies on (her local model and the models that run in it, speech in and out, OCR,
  the reference packs, her browser, private search, the internet, bank sync, Tailscale, the phone, the glasses,
  the greenhouse node, PlatformIO, an email account), what each powers, what still works without it, and what each
  needs, as derived DEPENDS_ON links in core/links.py's shape, kept apart from the life graph. "What breaks if
  Ollama stops?", "what does bank sync need?" and "what do you run on?" are answered in code in a turn. Checks only
  look (an executable on the PATH, a package installed, a store's state, OCR's and PlatformIO's own finders); nothing
  starts a process or opens a connection.
- To undo it: delete `core/service_map.py` and `tests/test_service_map.py`, and the `_service_reply` lines in
  `core/assistant_turn.py`.
- Related: DEC-0057 (status per capability), DEC-0067 (phase 1), DEC-0142 (core/self_knowledge.py: what she is)

### DEC-0152: Projects and Missions, connected (one record each, progress derived)
- Status: APPROVED in principle (Zac's architecture handoff, 2026-11-09: "Projects represent what the user is working
  toward. Missions represent how MIA helps the user accomplish it."); the concrete choices below are Claude's, for
  Zac to adjust.
- Proposed by: zac (handoff, written with ChatGPT); built by claude, 2026-11-09
- Decision: a mission names its project (`Mission.project_id`, which already existed); nothing is copied. A project's
  missions are the missions naming it; both pages read the same records. `mission.project` (Part Of A Project, and by
  voice `set_mission_project`) changes it on purpose, recorded in the history; the general edit still can't (the
  2026-09-11 "pick it at creation" rule gave way because a mission can join a project after it exists). Project
  progress is derived, never stored: each task done or not, each mission's share of objectives (all once completed;
  set-aside missions don't count), weighed by `modules.projects.progress_weights` (1 and 1); Complete is 100.
  Missions stay standalone unless joined. Guided execution is `core/mission_guide.py`: a mission shows the step it's
  on from whatever guides it (a Trade Master job, the greenhouse setup), with the buttons that move it, so a new kind
  of guided mission is one more guide, not a new system. The greenhouse setup's mission joins the one unfinished
  project with "greenhouse" in its name.
- Not done yet (the handoff's later capabilities): camera checks of progress, estimated times, pictures per project
  and mission, mission dependencies, participants on a shared project; Zac's concept for the screens is with Muse
  (H-0101).
- Related: DEC-0125, DEC-0149, DEC-0150, K-0182, K-0183

### DEC-0153: Eight destinations; the Nexus is for Living Worlds only
- Status: APPROVED in principle (Zac's navigation handoff, 2026-11-11, `docs/specs/NAVIGATION.md`: "The following
  eight primary destinations are my preferred structure. Treat this as the intended direction and source of truth.";
  and the same day: "we have decided on 3 main screens for the glasses view. The orb, the menu, and the nexus."). The
  concrete architecture (`docs/NAVIGATION_ARCHITECTURE.md`) is Claude's proposal, for Zac to review before anything
  moves.
- Proposed by: zac (handoff, written with ChatGPT); architecture by claude, 2026-11-11
- Decision: MIA's everyday navigation is eight destinations: Dashboard, Home, Garage, Finances, Health + Fitness,
  AI Tools, Missions, Settings, each with subdashboards (Home: Kitchen, Smart Devices, Homestead, Recreation, Personal
  Tools, Learning; Finances: Businesses, each business its own). Every feature has one canonical owner; other places
  show widgets and shortcuts, never copies. Missions reach across everything but own no other area's data. The
  Dashboard is an overview. Talk, Search and notifications stay in the frame on every page. The Nexus stops being
  navigation and becomes the gateway to Living Worlds and the Convergence, with portals for worlds, timelines and
  stories. The glasses have three screens: the orb, the menu (the eight, then subdashboards, then apps) and the Nexus
  (the worlds).
- Supersedes: DEC-0129's fifteen areas, DEC-0130's Nexus as MIA's home and Kitchen's own portal, and the eight rooms
  proposed in `docs/ORGANIZATION_REVIEW.md` section 4. App ids, routes, stores, tools and action kinds stay.
- Zac's answers (2026-11-11, same day):
  - Weather: she may fetch it online.
  - Agent Activity: both her own actions and the development agents.
  - The Nexus: opens from Living Worlds in Recreation on the PC and
    phone, and is the third screen on the glasses; it has no sidebar
    entry.
  - Toolbox, Trade Master, the Lab and Field Kit: he's unsure, so they
    stay as proposed for now.
  - Personal Tools: includes Memories, no split.
  - Cameras: in Smart Devices.
  - Home upkeep and asset maintenance: become scheduled missions,
    attached to their property or asset, shown in the Calendar and on a
    Your Week tab on the Dashboard.
  - Businesses: a subdashboard under Finances with a quick view of each
    business, each opening its own dashboard, and orders and quotes
    belong to each business.
- Later the same day Zac moved Trade Master to Home › Learning ("I think Trade Master should be a part of Learning in
  Home but the rest is great, lets build it").
- Built 2026-11-11: the registry, hubs, sidebar, voice, the glasses' three screens, and the Nexus as Living Worlds
  (`docs/NAVIGATION_ARCHITECTURE.md`, "What's built"). Not done yet: the Dashboard's Your Week, Agent Activity and
  weather (built the same day), upkeep as scheduled missions (built the same day), the Businesses page and per-business orders and
  quotes (built the same day), Health's meals.
- Related: DEC-0129, DEC-0130, DEC-0134 (Living Worlds), DEC-0152 (Projects and Missions)

### DEC-0154: MIA OS — the intelligence stays OS-independent; the OS is an environment for it
- Status: APPROVED (Zac, 2026-11-16, answering Q-47: "yes")
- Proposed by: claude, 2026-11-13
- Decision: MIA Core (`core/`) never gains OS-specific imports. Everything host-specific goes behind platform
  adapters (keys, service manager, notifications, power, audio), each an interface with one implementation per host,
  as `core/voice_manager.py` and `core/llm_manager.py` already do. Windows, Android and the Pi keep running MIA; MIA
  OS is the deployment where she is native.
- Why: the engine already runs on Windows, headless and on Android because it never knew its host; keeping that is
  what makes an OS reachable without a rewrite.
- Related: `docs/mia_os/preliminary/MIA_OS_TARGET_ARCHITECTURE.md`

### DEC-0155: The MIA Runtime — a long-running service, extracted first, on Windows
- Status: APPROVED (Zac, 2026-11-15: "Let's do the runtime extraction first. I want MIA OS asap"); next build step
- Proposed by: claude, 2026-11-13
- Decision: grow `core/core_runtime.py` into the MIA Runtime: one process per data folder that owns the stores and
  the store lock, runs a plain-Python scheduler (replacing the 10 Qt timers and their ~43 daily checks), hosts the API
  server, supervises the model server and serves `/api/health`. The Qt window, the web shell, voice and the CLI
  become its clients. Windows: started at sign-in. Linux and the Pi: a systemd user service.
- Why: today closing the desktop window stops reminders, backups, the Loop and the phone's server. This is the first
  step of MIA OS and is valuable on Windows on its own.
- Related: `docs/mia_os/preliminary/MIA_OS_INITIAL_IMPLEMENTATION_PLAN.md`
- **Built so far** (claude, 2026-11-15; K-0232, K-0233): the jobs and daily checks (`core/background_jobs.py`) on a
  plain scheduler (`core/scheduler.py`); the full tool registry (`core/assistant_tools.py`); one builder of every
  service (`core/runtime.build_services`) used by the desktop and by `core.runtime.Runtime`, the MIA with no window
  (`python -m core.runtime`); `/api/runtime/health`; a systemd user unit and installer (not yet run on a machine).
  Not yet: the window as the runtime's client, autostart on Windows, the model server's supervision.
- **Her home is one setting** (claude, 2026-11-15; K-0234): `MIA_HOME` (`core/data_root.py`). Unset, MIA's files stay
  in the code's folder as before; set, everything she writes goes under it and nothing into the code's folder (a
  test checks). `tools/move_home.py` copies and verifies, deleting nothing.

### DEC-0156: Capabilities and grants for every tool and action
- Status: APPROVED (Zac, 2026-11-15, answering Q-31: "Yes")
- Proposed by: claude, 2026-11-13
- Decision: every tool and action declares a capability and a tier (observe, suggest, act-with-approval,
  act-within-grant, never), checked by code in the action contract. Grants are per person, revocable, listed on one
  screen. System capabilities start at observe or never. Untrusted text can never grant. A test fails on an untagged
  tool.
- Why: an OS-level MIA needs permissions finer than child gating; the development platform's tiers (DEC-0069)
  already work.
- Related: `docs/mia_os/preliminary/MIA_OS_SECURITY_MODEL.md`
- Built so far, changing nothing MIA does (2026-11-15, Fable, M4's first part; K-0246): the tiers themselves in
  every app's manifest, the test that fails on an untagged tool or action, and the check in watching-only mode
  (`core/grants.py`).
- Built on his yes (2026-11-15, Fable, M4's second part; K-0247): the check enforced where MIA's own initiative
  reaches a change (a taught skill's step, a workflow's add); a grant is a learned skill or a published workflow,
  listed in one place (the Apps page, `list_grants`) and taken back there (`grant.take_back`); nothing gives a
  grant but earning or approving it. M5 (2026-11-15, Opus; K-0248): each app's status from one place. Still to do: system capabilities (they arrive with the OS work, at observe or
  never), and each app's network and device permissions.

### DEC-0157: The PC image — Fedora Atomic (bootc), a cage MIA session plus KDE, dual boot first
- Status: APPROVED (Zac, 2026-11-16, answering Q-47: "yes"), with its MIA session's compositor amended by DEC-0191 (test both, lean to KDE's; Q-48)
- Note: Superseded in part (Prompt 17): the cage session by DEC-0191 and DEC-0227 (KWin); dual boot by DEC-0272 (one M.2 slot: a drive swap); SDDM by DEC-0278 (Plasma Login Manager). Fedora Atomic stands (DEC-0189).
- Proposed by: claude, 2026-11-13
- Decision: MIA OS on the PC is a Fedora bootc image built from `os/Containerfile` in the repo, signed, with atomic
  updates and rollback. Two sessions: MIA (cage + Chromium on the local MIA shell) and KDE Plasma. Ollama on ROCm,
  LUKS2 unlocked by TPM2 plus a PIN, Flatpak apps, podman/bubblewrap for agents. Prototyped in a VM, then installed on
  its own drive beside Windows. No new distribution, kernel or ROM.
- Why: reproducible from files (DEC-0104), recoverable, and no years-long distribution work.
- Related: `docs/mia_os/preliminary/MIA_OS_TECHNOLOGY_EVALUATION.md`

### DEC-0158: System management only through a narrow privileged helper
- Status: APPROVED (Zac, 2026-11-16, answering Q-47: "yes"); refined by DEC-0194
- Proposed by: claude, 2026-11-13
- Decision: MIA Core never runs as root. On MIA OS, system actions (processes, apps, updates, network, drives) go
  through a separate System Manager process with a fixed list of D-Bus methods, each authorised by polkit and reached
  only through the capability framework. Read-only methods come first; each action family is approved by Zac on its own.
- Why: least privilege; prompt injection or a bad tool call can't reach a shell.
- Related: `docs/mia_os/preliminary/MIA_OS_SECURITY_MODEL.md`, DEC-0156

### DEC-0159: MIA OS's five foundations, and who it's for
- Status: APPROVED (Zac, MIA OS Master Directive §3; logging approved 2026-11-15: "Yes and yes")
- Proposed by: zac
- Decision: (1) MIA OS is Linux-based; no custom kernel without compelling evidence. (2) The experience is MIA-first,
  with a conventional desktop always available. (3) Intelligence is hybrid and local-first, useful offline, with cloud
  models when they help. (4) MIA is proactive, and consequential actions need approval (observe, recommend, prepare and
  execute stay distinct). (5) The computer boots into MIA by default, with a conventional desktop, a recovery
  environment, a safe or diagnostic mode and a way to work when MIA's AI is unavailable. MIA OS is for Zac; it may
  later extend to close friends (Zac, 2026-11-15), so nothing should rule out more than one person, but nothing is
  built for strangers.
- Related: `docs/mia_os/prompts/00_MASTER_DIRECTIVE.md`, DEC-0119, DEC-0154 to DEC-0158

### DEC-0160: Retire the Companion app; the phone app's signing key comes from secrets
- Status: APPROVED (Zac, 2026-11-15: "Yes we can retire the older phone app"; the signing change: "Yes")
- Proposed by: claude, 2026-11-15 (Prompt 01 audit, R-03 and R-19)
- Decision: `android/` (the thin "MIA Companion" client and its `android.yml` build) is removed; `android-phone/`
  (MIA's own engine and screens) is MIA's one Android app. The phone app is signed with a key held in the
  repository's secrets (`MIA_SIGNING_KEYSTORE_B64`, `MIA_SIGNING_PASSWORD`, optionally `MIA_SIGNING_ALIAS`), decoded in
  CI; until they're set, builds fall back to the legacy key so nothing breaks. Changing to the new key needs one
  reinstall of the phone app (Android won't update across keys).
- Related: `.github/workflows/android-phone.yml`, `android-phone/app/build.gradle.kts`

### DEC-0161: The Life Enrichment Protocol is a major MIA subsystem
- Status: APPROVED as direction (Zac's handoff, 2026-11-15); the design comes through MIA OS Prompt 02 and its own plan
- Proposed by: zac (handoff, written with ChatGPT)
- Decision: LEP helps the person discover and plan experiences (local events, recreation, dates, seasons, travel),
  budget-aware through the finances, remembered through the Memory Vault, with a long-term destination objective
  (Japan first) kept as a persistent project. It reuses MIA's calendar, money, places, weather, maps, the communication
  gate and Memory Vault, and never books or buys without the person's approval. Personal places and names live in the
  person's data, never in the repo.
- Related: `docs/specs/LIFE_ENRICHMENT_PROTOCOL.md`, `docs/mia_os/MIA_OS_FEATURE_ECOSYSTEM.md`

### DEC-0162: Smart Closet
- Status: APPROVED (Zac, 2026-11-15: "an inventory of my clothes ... suggest outfits, let me rate them ... think of
  what an ai integrated smart closet would be useful for and implement that")
- Proposed by: zac; design by claude
- Decision: a personal store of clothes (what, colour, warmth, formality, season, condition, photo, last worn),
  outfits built from them, ratings, and outfit suggestions worked out in code from the weather, the day's calendar and
  what hasn't been worn lately; the model only phrases them. Later: photos of the pieces together, laundry and care,
  what to buy or let go of. Design in `docs/specs/SMART_CLOSET.md`.

### DEC-0163: MIA tells who's talking when two people speak to her
- Status: APPROVED as a requirement (Zac, 2026-11-15: "My wife and I might both speak to MIA at the same time and it
  should be able to tell who is talking")
- Proposed by: zac
- Decision: shared conversation needs speaker identification, on the device, from voice samples each person gives
  with consent. Each person's turn runs as that person (their data, their approvals); when MIA can't tell, she asks
  rather than guesses, and nothing consequential is approved on an unidentified voice. The technology is chosen in
  MIA OS Prompt 07. Supersedes the "Zac alone" part of DEC-0119 only for being heard as a second voice; DEC-0119's
  other limits stand.
- **Priority lowered (Zac, 2026-11-17):** "I am not too concerned about MIA knowing who is talking to her." MIA is for Zac alone (DEC-0119), so speaker recognition is not planned; the requirement stays recorded but nothing is built for it unless he raises it.

### DEC-0164: MIA's tools on anything you select, in any app
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED (Zac's idea, 2026-11-15: "highlight a section and right click it and be able to assign MIA to
- Note: Absorbed into DEC-0165 (Prompt 17 reconciliation).
  research it, build a skill around it, convert it to another format, draft an email around it")
- Proposed by: zac
- Decision: a "Send to MIA" action on selected text (and later files and images) everywhere: on Android through the
  system's text-selection menu (PROCESS_TEXT) and share sheet; on Windows through a hotkey or context-menu entry; on
  MIA OS as a system service in every app. Each choice (research, make a skill, convert, draft an email, remember)
  becomes a proposal through the action contract, never a silent action. The selection is untrusted text.
- Related: DEC-0117 (`untrusted()`), DEC-0009

### DEC-0165: The Universal Action Layer is a foundational MIA OS subsystem
- Status: APPROVED as direction (Zac's handoff, 2026-11-15: "a foundational MIA OS subsystem"); the build plan
  (`docs/mia_os/MIA_OS_UNIVERSAL_ACTION_LAYER_PLAN.md`) waits for Zac's approval of its phases
- Proposed by: zac (handoff); integration plan by claude
- Decision: MIA's actions are reachable from anywhere (a selection, a file, an image, code, a page) through one
  shared registry and execution path. That path is the existing action contract (`core/actions.py`) and tool registry, given
  input types, tiers (read, prepare, act), outputs, reversibility and where it may run. Every front door (the phone's
  text-selection menu and share sheet, a Windows hotkey, a browser extension, MIA OS's portal shortcut and AT-SPI,
  the glasses) only captures context, marked untrusted, and offers the same actions; nothing is executed by a front
  door. "Build a skill" is either a learning path for the person or, for MIA, a proposal that becomes a taught
  procedure or a tested lab task, registered only after approval. Absorbs DEC-0164.
- Related: `docs/specs/UNIVERSAL_ACTION_LAYER.md`, DEC-0009, DEC-0058, DEC-0117, DEC-0123, DEC-0156
- Update 2026-11-15 (Zac): UAL phases U1–U3 approved to build now ("11 yes"); scope is system-wide ("it should be
  over all apps, files, code, etc system wide"): every app through layered capture (selection and clipboard,
  accessibility, files, terminal and editor, OCR on request), not a chosen list of apps.
- Update 2026-11-15 (Zac, Q-12): cloud use is options B and C. Research and verify may search the web with short
  queries (not the whole selection) when the person picks them. Outside AI (the council, a cloud model) only after
  MIA shows exactly what would be sent and to whom, and the person says yes. Finances, health, the private journal
  and passwords never leave the device.
- **U2 built** (claude, 2026-11-15): "MIA" in Android's text-selection menu and "Do with MIA" in the Share menu
  open a card over the app (`SelectionActivity.kt`, `web/selection.html`), the same offer as Ctrl+K. A selection
  from an app whose name says money, health or secrets counts as sensitive (`core/ual._SENSITIVE_HINTS`).
- **U3, first part, built** (claude, 2026-11-15): Explain, Summarise, Translate, Explain This Code, Pull Out Tasks And
  Dates, Draft An Email, on the device's own model; read and prepare only, so the model's words never change a record.
- **U3, second part, built** (claude, 2026-11-15): Learn This Myself (`path.draft`, on a yes) and Build A Skill For MIA
  (a prepared draft whose one `follow` is Teach It To MIA or Build It In The Lab, proposed only when pressed).
- **U3, third part, built** (claude, 2026-11-15): Research This and Verify These Claims (online, Zac's "B"), behind the
  per-person switch `ual.online` (off by default; Settings and voice). Verify's "supported"/"contradicted" needs one of
  that claim's own sources, checked in code.

### DEC-0166: Which Claude model does which work
- Status: APPROVED as direction (Zac, 2026-11-15: "lets designate those tasks going forward and we will switch models
  when needed"); the list itself is Claude's recommendation for Zac to adjust
- Proposed by: claude, 2026-11-15
- Decision: Claude Fable 5.2 for the cross-cutting MIA OS prompts (05, 08, 13, 14, 16, 17), security-sensitive design
  and review, foundational refactors (the runtime extraction, key backends), independent review of Opus-built
  foundations, and hard root-causing; Claude Opus 5.5 for everyday building on existing patterns, the bounded
  prompts, docs and hub upkeep, tests and CI. NEXT_SESSION marks each task (Fable) or (Opus); a task isn't switched
  mid-way; two failed attempts escalate to Fable. Reviewed after a month of use.
- Related: `docs/mia_os/MIA_OS_MODEL_ASSIGNMENTS.md`

### DEC-0167: One skills system, for the person and for MIA; "Build a skill" extends it
- Status: APPROVED (Zac, 2026-11-15: "shouldn't this be an extension of the skills system she already has? ... yes to
  taught skills as well as her ability to write code in the development lab, then testing and getting my approval for
  skills she doesnt already have. To me thats the only way this makes sense or else her capabilities are limited to
  what she is already capable of")
- Proposed by: zac; worked out by claude
- Decision: the Universal Action Layer's "Build a skill" doesn't start a new system. It extends the learning-path
  loop MIA already has (DEC-0112: understand, plan stages, practise, verify by evidence, next stage), which was
  built for a person and for MIA learning to build herself (Night School, DEC-0107). When the learner is MIA, the
  path ends in one of two kinds of new skill, chosen by what the skill needs:
  1. **A taught skill** (DEC-0123) when it can be made from what she can already do (her tools, action kinds, browser
     routines, workflows, questions to the person): practised with the person watching until two clean runs, then
     allowed to run on its own within its permissions.
  2. **A built skill** when it needs something she can't do yet: she writes the code in the development lab's own
     worktree (DEC-0058), with tests and a review by another model, and it joins her only on Zac's approval of the
     merge.
  Either way it's verified by evidence before it's offered (tests passing, clean runs), the source she learned from
  is kept, and what she has read, verified and tested stay distinct. When the learner is the person, it's a learning
  path as today. Browser routines and workflows become kinds of taught skill rather than separate systems.
- Related: DEC-0058, DEC-0092, DEC-0107, DEC-0112, DEC-0117, DEC-0123, DEC-0165
- **Built** (claude, 2026-11-15): "Build A Skill For MIA" (core/ual.py `_build_skill`) ends in a taught skill when the
  drafted steps hold, else a lab proposal; "Learn This Myself" ends in a learning-path draft (`path.draft`).

### DEC-0168: MIA OS as soon as possible, on two machines: the PC (dual boot) and the Pi 5
- Status: APPROVED
- Note: Superseded in part (Prompt 17): the PC's dual boot by DEC-0272.
- Decided by: zac, 2026-11-15 ("I want MIA OS asap. I intend to dual boot in on my pc and also I am going to connect a
  claude code session on my pi5 with AI HAT and some other connected devices and we are going to boot MIA OS on it")
- Decision: MIA OS is now the objective. Its first two homes: the PC, dual booted beside Windows, and a Raspberry Pi 5
  with the AI HAT+ and other connected devices, worked on from a Claude Code session on the Pi itself. The Pi has
  phone-like parts and is the start of the **Zeta Astralis**, a wrist-mounted computer and phone; the full Zeta
  Astralis build is a later project.
- Consequences:
  - The order of work: the runtime extraction (DEC-0155) first, then the OS images. New features go only into the
    engine (`core/`) and the web front end; the Qt desktop app and Windows-only parts get fixes only.
  - Supersedes DEC-0015's "the Pi is priority 4" for MIA OS: the Pi is now one of the two first OS targets.
  - **Answered (Zac, 2026-11-15): "Raspberry Pi OS for the Pi, Fedora for the PC, whichever will run best for
    android."** The Pi's base is Raspberry Pi OS (Debian 13, 64-bit); the PC's is Fedora Atomic (DEC-0157). On
    Android, MIA stays an app on the phone's own Android (no custom ROM, as DEC-0157 said): that runs best and keeps
    the phone's radios, camera and updates working. What was open (Q-15): the Pi's base system. Fedora's Raspberry Pi 5 support is a working minimum in Fedora 44/45 without
    sound yet, and the AI HAT+ 2's drivers are official only on Raspberry Pi OS (Debian 13 "Trixie"). DEC-0157 chose
    Fedora bootc for the PC; the Pi may need Raspberry Pi OS. DEC-0154 keeps MIA itself the same on either.
- Related: DEC-0154, DEC-0155, DEC-0157, DEC-0015, DEC-0166

\n
### DEC-0169: On Linux, the system keeps the key to MIA's sealed files (the TPM where there is one)
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED (built 2026-11-15 so the dual boot isn't blocked; Zac to approve or change)
- Note: Built 2026-11-15 and still proposed (Prompt 17): included in the batch of Q-110.
- Proposed by: claude, 2026-11-15, from the finding that files sealed on Windows (DEC-0126) can't be opened on
  Linux, which blocks MIA OS using the PC's data (DEC-0168)
- Proposal: on Linux the data key is wrapped under an unlock secret that systemd keeps encrypted for the person's
  account on that machine (`systemd-creds`, systemd 256 or later), bound to the machine's TPM chip where it has one.
  This matches what DEC-0126 chose for Windows: nothing to type when MIA starts, and the key file is useless on
  another computer. The recovery key stays the way in from another computer or after a reinstall.
- What it doesn't cover: a machine with no TPM and no disk encryption (the Pi as it ships) keeps the system's own
  key on the same drive as the data, so a stolen drive can be read. There it protects copies of MIA's folder
  (backups, sync), not the drive. The PC image has an encrypted drive unlocked by TPM and PIN (DEC-0157).
- The alternative, not built: a passphrase typed at every start. Stronger on the Pi, but MIA couldn't come back by
  herself after a power cut, and DEC-0126 left the passphrase open. It can be added on top later.
- Consequences: `core/key_unlock.py` (where the secret comes from), `core/at_rest.py` (each key entry says how it's
  protected; a system opens its own and keeps the others, so one key file serves Windows and Linux),
  `python -m tools.data_key protect` and `restore`, `deploy/install_runtime.sh` and the unit
  (`LoadCredentialEncrypted=`). A MIA with no window exits with 3 rather than start over sealed files she can't
  open. Not yet run on a real Linux machine.
- Related: DEC-0126, DEC-0155, DEC-0157, DEC-0168

### DEC-0170: World Intelligence, a thin subsystem over what MIA already has
- Status: APPROVED (Zac, 2026-11-15: "Dec 0170 yes"), with DEC-0171's changes
- Proposed by: claude, 2026-11-15, from Zac's handoff "World Intelligence, Opportunity Discovery &
  Demonstration-Based Browser Automation" (prompt 18, kept verbatim), which asked for an investigation first
- Proposal (`docs/mia_os/MIA_OS_WORLD_INTELLIGENCE_PROPOSAL.md`): standing **watches** the person sets up (the
  "asked" of DEC-0053), read by **source adapters** in the runtime's schedule (feeds, official APIs, SearXNG,
  browser skills where a site's terms allow, and capture of what the person opens), kept in one **discovery store**
  with provenance and change history, and scored by a **relevance engine in code** from the person's intents,
  projects, equipment, budget, places and the development engine's needs. The model only phrases reasons the code
  produced. Finds are pulled on a World page; only the top few go through the communication gate. A find becomes a
  project resource, mission, purchase consideration, learning path or lab proposal through links and the action
  contract. Browser skills are taught skills with browser steps (DEC-0123 phase 2), with parameters, extraction
  rules, versions and repair.
- Conflicts resolved: DEC-0053 (a watch is the asking), DEC-0122 (a watch's words are the person's), the gate's
  limit (pull, not push), facts in code. Open: website terms (Q-17); grants (DEC-0156) built for this subsystem first
  and reviewed by Fable before any unattended browser run.
- Phases W0–W8, beside the MIA OS work (DEC-0168: engine and web only).
- **Built, W1 (2026-11-15):** watches and finds (`core/world_intel.py`, sealed `world_intel.json`), the checked feed
  catalog and the feed and search adapters (`core/world_sources.py`), six actions with undo, the World page
  (`web/intel.html`: Finds, Watches, Sources), eight voice tools, a glasses card, and the `world_intel` job every
  10 minutes (fetching on one worker thread; the store changes on the job's thread). Every find names its source.
  Off until switched on (`world.on`). Items over 14 days old are skipped. K-0236.
- **Built, W2 and W1b (2026-11-15):** relevance from his own records (`core/relevance.py`: goals, projects, missions,
  the homestead plan's next step, learning paths, equipment), each fit a reason naming the record, re-ranked as the
  records change; and MIA's own watches, one per open record, made daily, matched on the PC with no search, stopping
  with their record and never remade once he stops one. Each feed is fetched once per run for every watch. K-0238.
- **Built, the source loop (2026-11-15):** each source's last 30 days on the Sources tab, muting suggested for one he
  keeps setting aside and never saves, a mute action and voice tool, and the `world.sources` loop. Trying new
  candidate sources isn't built yet. K-0239. Next: procurement (P1), listings (W3).
- Related: DEC-0053, DEC-0096, DEC-0117, DEC-0122, DEC-0123, DEC-0144, DEC-0156, DEC-0165, DEC-0166, DEC-0167,
  DEC-0168

### DEC-0171: Zac's answers on World Intelligence and MIA's own messages
- Status: APPROVED (Zac, 2026-11-15: "There shouldn't be a limit on messages she starts herself for her os. But
  should learn what you do interact with to adapt to you. Also it should also automate watching for things not just
  ones I set. Also MIA would only be repeating steps i showed it how to do and could do myself so I am sure its fine
  for Marketplace and Craigslist and ebay and sights like that. Its just taking down public info." and "Maybe 4
  finds a day.")
- Decision:
  1. **No fixed daily limit** on the messages MIA starts herself, on MIA OS. The communication gate learns her pace
     from what Zac does with each kind of message (opened, acted on, answered raise it; dismissed or ignored lower
     it). Spacing, "nothing new", the busy check and urgent-always stay. Supersedes the owner's 5-a-day for her own
     messages.
  2. **MIA makes watches herself** from his projects, the development engine's next steps, intents, learning paths
     and equipment, each marked as hers with its reason, stopping when the reason does; he can stop any.
  3. **Marketplace, Craigslist, eBay and similar sites** are read by browser skills he demonstrates, at a person's
     pace, never past a CAPTCHA or block, never committing anything. Claude noted the sites' terms appear to forbid
     automated collection and that Marketplace sees his own account; Zac decided. An official API (eBay's) is used
     where there is one.
  4. **About four finds a day** to start, moving with what he does with them.
  5. **The sources:** Claude's checked starting list (the proposal's section 5b) and a source loop that keeps
     improving it.
  6. **Auction sites too** (Zac, 2026-11-15: "It should watch auction sights too"): GSA Auctions through its API,
     the rest (surplus, farm and heavy equipment, local auction houses, estate sales) by browser skill; total cost
     with the buyer's premium, tax and pickup; offers timed to the end; never a bid without his press.
  7. **Retail and import marketplaces too** (Zac, 2026-11-15: "She could also look on things like Alibaba, Tem,
     Wish ... I would eventually like to use this for home building materials and stuff too and like lowes, home
     depot, etc."): home stores, lumber yards and ReStores, and Alibaba, Temu, Wish, AliExpress, by browser skill;
     a plan's material list priced per store; code-and-safety, shipping and seller checks on imported parts.
  8. **Every find always names its source** (Zac: "It should just always list the source"), in every view, card,
     message and spoken answer; enforced by a test.
  9. **Amazon, Walmart, Target, Kroger and similar** (Zac: "This will be helpful for grocery shopping and deal
     buying"): the grocery list and everyday wants priced per store, with deals checked against observed prices.
  10. **Distance (Q-20):** listings and stores within **360 miles** of his home place (Zac: "you could do within 360
      miles"), nearer ones scoring higher and every trip's cost counted; the home place is kept in his own data,
      never in the repository.
  11. **The free API keys are skipped for now** (Zac: "Skip the keys for now"): eBay, Kroger, Walmart, GSA and FRED
      wait; their sites are read by browser skill meanwhile.
  12. **Trip costs from his own figures (Q-22):** cost per mile learned from his fill-ups (bank transactions,
      receipts) and the miles he drives (the phone's tracks now; his vehicle later, through its OBD-II port, which
      every US car since 1996 has); until there's enough data, MIA asks for his usual miles per gallon. MIA running in
      his vehicle is a later device step (the phone or a Pi with a screen), recorded in his own data.
  13. **His grocery and everyday stores (Q-23):** Kroger, Walmart, the dollar stores, and three local and regional
      stores (a meat market, a grocery and a farm-and-home store) named in his own data, not here, so the public
      repository doesn't give away where he lives.
- Consequences: the gate's change is W1's first step. **Built 2026-11-15:** no fixed cap by default
  (`communication.daily_budget` 0; a person can still set one), each kind paced by `learned_allowance()` from its last
  eight messages (opened, useful or acted on double it; mostly passed over halves it; a kind dismissed three times in
  four is still paused), World Intelligence's finds starting at four a day and every other kind at two; "Useful" on
  her messages (`notification.useful`, the `mark_message_useful` tool) and `note_engagement()` for anything that sees
  the person act. This PC's saved cap of 5 was set to 0 at Zac's word. `CLAUDE.md` updated.
- Related: DEC-0053, DEC-0094, DEC-0117, DEC-0170; `docs/mia_os/MIA_OS_WORLD_INTELLIGENCE_PROPOSAL.md`

### DEC-0172: Procurement & Opportunity Intelligence, World Intelligence's listings half
- Status: APPROVED (Zac, 2026-11-15: "Yes I approve lets build")
- Proposed by: claude, 2026-11-15, from Zac's handoff "Procurement & Opportunity Intelligence System" (prompt 19,
  kept verbatim), which asked for an integrated proposal before any scraper or app
- Proposal (`docs/mia_os/MIA_OS_PROCUREMENT_PROPOSAL.md`): no new pipeline. World Intelligence's watches, sources,
  discoveries, relevance and gate, plus four new pieces: **requirements** per project made in code from plans
  (`build_calcs`), the development engine, the grocery list and his words, marked owned from inventory and equipment;
  **product specifications** read in code, with identical / equivalent / similar / not suitable decided by numbers;
  **price observations**, so a discount is checked against prices she has seen and no history is invented; and an
  **acquisition plan** per project (best option per line, trips, budget, missions). Inventory gains specs, condition,
  consumable and "last confirmed". Buying, bidding, offering and messaging are never done without his press.
- Phases P1–P6, slotted after World Intelligence's W phases.
- **Built, P1 (2026-11-15):** what each project needs (`core/requirements.py`, a household store under the epistemic
  contract): a project started from a plan lists the plan's materials with its quantities; what's in the workshop and
  inventory is marked off; he adds, changes, ticks off and removes needs (five actions, four voice tools, the World
  page's Needs tab); open needs rank finds and get MIA's own watches. K-0240.
- **Built, P2 (2026-11-15):** products compared by their specs in code (`core/product_specs.py`: identical,
  equivalent, similar, not suitable, with reasons), prices remembered per product with store and time
  (`core/price_book.py`, sealed), a price judged only against what's been seen (never with fewer than three), total
  cost with every unknown part named, his own cost per mile; four voice tools, prices on the Needs tab. K-0241. Next:
  P3 (finds linked to needs, the opportunity score, the Procurement view).
- Related: DEC-0118, DEC-0144, DEC-0152, DEC-0156, DEC-0170, DEC-0171

### DEC-0173: The Living System doctrine, adopted as invariants on what MIA already is
- Status: APPROVED (Zac, 2026-11-15: "Yes, copilot, Claude, ChatGPT and muse should be fine to use as independent checkers but not for everything we are doing building MIA OS out, Fable will be used to review all the work we are doing with Opus especially through development. And yes Mia should slow herself down but make a notice about it.")
- Proposed by: claude (Opus), 2026-11-15, from Zac's handoff "The Living System: Identity, Continuity, Awareness,
  Adaptation & Evolution" (prompt 20, kept verbatim), which asked for an audit with repository evidence first
- Proposal (`docs/mia_os/MIA_OS_LIVING_SYSTEM.md`): the doctrine becomes MIA OS's foundation without a new "Living
  System" service, app or agent (the doctrine forbids one, and DEC-0137 chose the same). The audit maps its ten
  characteristics and ten shared services onto existing code with evidence: identity, continuity, integrated
  knowledge, self-development, adaptability and human purpose exist; awareness, agency, health and permissions are
  partly there. What it adds: (G1) grants and the six autonomy levels enforced (DEC-0156, Fable); (G2) homeostasis v1
  in the scheduler (essential and deferrable jobs, deferral when busy, offline or on low battery, backoff for a job
  that keeps failing); (G3) one epistemic contract (source, when, how: said, observed, inferred, computed; last
  checked) for new stores; (G4) cross-domain ranking of objectives, with World Intelligence's relevance; and the ten
  invariants guarded by tests, three of them new. Later MIA OS prompts (04, 05, 07, 08, 13, 14, 16) carry the
  invariants as acceptance criteria.
- Answered: homeostasis acts by itself and says so (Q-26); the checkers are DEC-0174 (Q-25). Still to come: Fable's
  challenge review, which the doctrine asks for (L5).
- **Built 2026-11-15:** L1, the three missing invariant tests (`tests/test_living_system.py`: no new file gives MIA an
  identity of her own; switching the model changes neither the stores nor the assembled life state; every new store
  declares the epistemic contract, World Intelligence's first). L2, homeostasis v1 (`core/homeostasis.py`, the
  scheduler's `defer` and backoff): deferrable work waits while the computer is busy, on a low battery, offline or
  nearly out of disk; a job failing three times in a row backs off up to six hours; each time she starts easing off
  or a job starts backing off she says so once, with why, through the gate; `/api/runtime/health` shows it. K-0237.
- Related: DEC-0137, DEC-0094, DEC-0101, DEC-0155, DEC-0156, DEC-0158, DEC-0166, DEC-0170

### DEC-0174: Who checks the work: Fable reviews Opus's; four others as independent checkers where it fits
- Status: APPROVED (Zac, 2026-11-15: "Yes, copilot, Claude, ChatGPT and muse should be fine to use as independent checkers but not for everything we are doing building MIA OS out, Fable will be used to review all the work we are doing with Opus especially through development. And yes Mia should slow herself down but make a notice about it.")
- Decision: **Fable reviews all the work built with Opus**, development above all, as a standing step (DEC-0166's
  "the reviewer is not the author", made the rule for every Opus build, not only foundational merges). **Copilot,
  Claude, ChatGPT and Muse** may be used as independent checkers for some work, chosen per piece, not for everything
  in the MIA OS build. Codex, named in the Living System doctrine, isn't added.
- Consequences: `docs/NEXT_SESSION.md` keeps a queue of Opus work awaiting Fable's review; a Fable session works it
  first. `docs/mia_os/MIA_OS_MODEL_ASSIGNMENTS.md` says so.
- Related: DEC-0166, DEC-0173

### DEC-0175: Capability-first application model; MIA's own apps stay in the runtime
- Status: APPROVED (Zac, 2026-11-15), as the direction of his handoff "MIA Runtime-Owned Application Ecosystem &
  Canonical Application Manifest" (prompt 22, kept verbatim): MIA owns the ecosystem, applications own their internal
  functionality, the runtime governs their integration; every app has one authoritative manifest. The plan is
  `docs/mia_os/MIA_OS_APPLICATION_REGISTRY.md`; its format and folder choices are DEC-0178.
- Proposed by: claude (Opus), 2026-11-15
- Proposal (`docs/mia_os/MIA_OS_APPLICATION_FRAMEWORK.md` §5): an application is a manifest over capabilities (tools
  and action kinds), with surfaces, stores and jobs, assembled from code (AF-1); MIA's own apps run in the MIA Runtime
  as today; only capabilities act, through the action contract, whoever asks (app, agent, skill, extension).
- Related: DEC-0125, DEC-0155, DEC-0156, DEC-0165, DEC-0173

### DEC-0176: Code that isn't MIA's runs out of process, sandboxed, through the capability contract
- Status: APPROVED (Zac, 2026-11-15: "0176 yes"); the proof of concept approved for when grants exist (Q-28: "yes")
- Proposed by: claude (Opus), 2026-11-15
- Proposal (`docs/mia_os/MIA_OS_APPLICATION_EXTENSION_ARCHITECTURE.md`): extensions run in their own process in a
  bubblewrap or systemd sandbox, reaching MIA only through the local API with grants (DEC-0156); "Add Module" stays
  first-party only until then (R-04). WebAssembly is the alternative to prototype later.
- Related: DEC-0058, DEC-0156, DEC-0158

### DEC-0177: MIA in the OS image, Flatpak for GUI apps, signed extensions, no marketplace
- Status: APPROVED with Zac's clarification (2026-11-15, verbatim in prompt 22): MIA ships as an integrated,
  first-class part of the MIA OS image, the primary operating environment and intelligence layer, not an ordinary
  Linux app. Two categories: **MIA-native applications** (Home, Greenhouse, Finances, Garage, Health & Fitness,
  Missions, Learning, AI Tools...), managed by the MIA Runtime and its Application Registry, each with its own
  manifest, never dependent on Flatpak; and **conventional Linux applications** (Firefox, LibreOffice, GIMP, Blender,
  VS Code...), installed with Flatpak preferred and other Linux package mechanisms where appropriate, which MIA
  discovers and works with through integrations, permissions and automation capabilities. No app store (Q-27: "the
  only marketplaces will be the ones i shop from"). The coexistence with the Linux underneath is
  `docs/mia_os/MIA_OS_APPLICATION_REGISTRY.md` section G.
- Proposed by: claude (Opus), 2026-11-15
- Proposal (`docs/mia_os/MIA_OS_APPLICATION_DISTRIBUTION_AND_UPDATES.md`): MIA and her apps ship in the signed OS
  image (bootc, cosign) on the PC and as the runtime service on the Pi; ordinary GUI apps come from Flathub; MIA
  extensions are signed by Zac's key; installs by voice are proposed actions run by the System Manager helper with
  fixed arguments, never generated shell commands.
- Related: DEC-0119, DEC-0157, DEC-0158, DEC-0168

### DEC-0178: Application manifests as JSON in apps/<id>/, a registry that reads them, code moved app by app later
- Status: APPROVED (Zac, 2026-11-15, answering Q-30: "Yes")
- Proposed by: claude (Opus), 2026-11-15, planning prompt 22 (DEC-0175's direction)
- Proposal (`docs/mia_os/MIA_OS_APPLICATION_REGISTRY.md` B, C, F): one `apps/<id>/manifest.json` per MIA-native app
  (JSON, as MIA's other machine-readable files; no YAML dependency), validated by a JSON Schema and against the code;
  `core/app_registry.py` reads them and becomes the one source of the app list (replacing `core/web_surfaces.APPS`
  as the source); manifests generated from today's code first, so nothing changes behaviour; an app's engine code
  moves into its own `apps/<id>/` package only later, one app at a time (Greenhouse first, Fable), after the registry
  registers stores, jobs and capabilities so `core/` imports no app (CLAUDE.md's layering). Phases M1–M8.
- Built: M1 (2026-11-15, Opus): `core/app_registry.py`, `docs/schema/app_manifest.schema.json`, 57 manifests
  generated by `tools/app_manifests.py`, `tests/test_app_registry.py` (K-0242). Fable reviews it.
- Built: M2 (2026-11-15, Opus): `core/app_ecosystem.py`; tools list_my_apps, describe_app, which_app, check_my_apps
  (the Apps app's); the Apps page's "Her apps, checked" section (K-0243).
- Built: M3 (2026-11-15, Opus): `core/web_surfaces.APPS` and `RETIRED` read from the manifests (new fields `order`,
  `ask`, `domains`); the hand-kept list is gone; the phone app bundles `apps/*/manifest.json` (K-0244).
- Related: DEC-0155, DEC-0156, DEC-0166, DEC-0175, DEC-0176, DEC-0177

### DEC-0179: What MIA OS is
- Status: APPROVED (Zac, 2026-11-15, answering Q-32: "Yes")
- Proposed by: claude (Opus), 2026-11-15, Prompt 04 (`docs/mia_os/MIA_OS_SYSTEM_PHILOSOPHY.md` §1)
- Decision: MIA OS is a personal, AI-native operating environment on a standard Linux image, which is one node of a
  distributed personal intelligence. Three layers with one-way dependencies: the OS (boots, runs conventional apps,
  knows only how to start MIA), the MIA platform (the runtime: stores, capabilities, the action contract, grants), and
  MIA's apps and surfaces; the model beside the platform, proposing and phrasing. Not a new kernel or a distribution
  for others, not an assistant bolted onto a desktop, not an app store.
- Why: it is what DEC-0154 to DEC-0178 already describe, stated once so later prompts stop reinterpreting the vision.
- Related: DEC-0154, DEC-0155, DEC-0157, DEC-0159, DEC-0173, DEC-0175

### DEC-0180: How MIA OS requirements are judged
- Status: APPROVED (Zac, 2026-11-15, answering Q-33: "Yes")
- Proposed by: claude (Opus), 2026-11-15, Prompt 04 (`docs/mia_os/MIA_OS_SYSTEM_REQUIREMENTS.md` §1 to §3,
  `MIA_OS_SYSTEM_PHILOSOPHY.md` §3)
- Decision: every requirement is a `REQ-<CAT>-<nnn>` row with a MoSCoW priority, a release tier (MVP, R1, Mature,
  Later), a status checked against the code (Exists, Partial, Planned, New), a verification and an owner prompt; the
  traceability matrix is generated (`tools/requirements_matrix.py`) and tested. When principles conflict: human
  authority and safety, then security and privacy, then reliability and the no-AI path, then local-first, then respect
  for attention, then maintainability.
- Why: a requirement that can't be checked or traced is a wish; the order turns the principles into a decision rule.
- Related: DEC-0104, DEC-0159, DEC-0173

### DEC-0181: The autonomy model: five tiers, plus reversibility, reach and one stop
- Status: APPROVED (Zac, 2026-11-15, answering Q-34: "We need to specify what stopping everything really means";
  the stop specified in `docs/mia_os/MIA_OS_AUTONOMY_AND_TRUST_REQUIREMENTS.md` §4 and confirmed 2026-11-16,
  answering Q-40, with one change: "MIA absolutely should be able to adjust greenhouse controllers but stop shouldnt effect this like you said." See DEC-0185.)
- Proposed by: claude (Opus), 2026-11-15, Prompt 04 (`docs/mia_os/MIA_OS_AUTONOMY_AND_TRUST_REQUIREMENTS.md`)
- Decision: keep DEC-0156's five tiers (built in M4) for the prompt's seven levels (observe and inform are one tier,
  recommend and prepare another). Add to every action kind its reversibility (undoable, compensable, irreversible,
  shown before approval) and its reach (his records, a device, the system, outside: anything reaching the system or
  outside is at least act_with_approval). Add one stop ("MIA, stop", always on screen) that halts every running skill,
  workflow and agent at its next step.
- Why: the seven levels mix how far she may go with who started it; the two properties catch what tiers alone miss.
- Related: DEC-0156, DEC-0123, DEC-0092

### DEC-0182: The first MIA OS (the MVP)
- Status: APPROVED (Zac, 2026-11-15, answering Q-35: "Yes")
- Proposed by: claude (Opus), 2026-11-15, Prompt 04 (`docs/mia_os/MIA_OS_MVP_DEFINITION.md`)
- Decision: the MVP is the signed Linux image on the PC with MIA's session by default and KDE Plasma beside it;
  everything MIA does today (her web front end, every app, the registry, grants); local models on the GPU and no cloud;
  her data moved from Windows with nothing lost; the phone and glasses working as now; nightly backups, atomic updates
  with rollback, a USB recovery path. The Universal Action Layer on any selection, meaning search, workspaces and
  cross-app plans come in R1, the first daily-use release.
- Why: the smallest whole MIA-first computer, built mostly from what exists; everything else can follow without
  changing its identity.
- Related: DEC-0157, DEC-0165, DEC-0179, DEC-0181

### DEC-0183: Glass is MIA OS's visual identity
- Status: APPROVED as direction (Zac's handoff, 2026-11-15: "Status: Approved Design Direction"; prompt 24). Which
  preset is the default: Aquatic, based on his reference picture (Q-37, 2026-11-15: "Yes but base it on the
  picture"; kept as `docs/design/reference/prompt24_glass_dashboard.jpg`). Muse refines the values Claude builds
  (Q-38: yes). Built as the default (A4, 2026-11-16).
- Proposed by: claude (Opus), 2026-11-15, recording prompt 24 (`docs/mia_os/MIA_OS_APPEARANCE_ENGINE.md` H)
- Decision: MIA OS's identity is premium glass: frosted translucent surfaces over atmospheric backgrounds, generous
  curves, layered depth, restrained motion; no heavy neon or cluttered HUD. The default look moves from Stark
  (DEC-0023) to a glass theme; Stark stays a theme. Kept from DEC-0023: one token file, no hard-coded colours, meaning
  colours fixed. "One cyan accent" becomes "the colour scheme's accents".
- Related: DEC-0023, DEC-0136, DEC-0135, DEC-0140, DEC-0184

### DEC-0184: The appearance engine: theme, colour scheme and layout on the existing engine
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED (the default preset and Muse's part answered: Q-37, Q-38)
- Proposed by: claude (Opus), 2026-11-15, prompt 24 phase 1 (`docs/mia_os/MIA_OS_APPEARANCE_ENGINE.md` C, D)
- Decision: appearance is three independent person settings composed at render (`display.theme`: the environment and
  surfaces; `display.scheme`: accents, gradients, the chart palette, the orb's colour; `display.layout`: navigation,
  density, sidebar, the experience, Home's arrangement) on `core/themes.py` and `web/tokens.css`; no new framework.
  Five surface tiers (primary, secondary, floating, deep, interactive) with clamped ranges; an effective-contrast check
  (the panel mixed with the backdrop at the tier's transparency, 4.5:1); effects levels and reduced transparency as
  fallbacks; the orb's state from real runtime events. Meaning colours stay out of schemes (DEC-0136); a scheme may
  only tune them within their hue band through a checked function. Every theme, scheme and layout, built-in or made by
  MIA from his words or a picture, goes through the same validated builders and approved, undoable actions.
- Why: the engine already does themes as data, validation, preview, custom themes and mixing; splitting it in three
  is what makes the handoff's combinations possible without a second system.
- Related: DEC-0136, DEC-0014, DEC-0173, DEC-0183

### DEC-0185: MIA adjusts the greenhouse's controllers; a stop never touches the greenhouse
- Status: APPROVED (Zac, 2026-11-16, answering Q-40: "MIA absolutely should be able to adjust greenhouse controllers but stop shouldnt effect this like you said.")
- Amends: DEC-0150's answer 4 ("MIA monitors and proposes, the node and its safety MCU act").
- Decision: MIA may adjust the greenhouse's controllers (targets, schedules, modes) as device commands through
  capabilities: each one asked for unless Zac granted that kind for the greenhouse (DEC-0156), applied by the node
  within its own hard limits enforced by the safety microcontroller (which may refuse), and reported only once the
  node confirms it (REQ-AI-002); every adjustment is in the history with how to put it back. "Stop" and "stop
  everything" never affect the greenhouse: its control loop keeps running and settings in place stay; only an
  adjustment of hers not yet sent is cancelled.
- Not built yet: `core/greenhouse_link.py` only watches today (REQ-FUN-103, R1); the node's command interface and its
  limits come first, tested against the node's simulator (`homestead/`).
- Related: DEC-0145, DEC-0150, DEC-0156, DEC-0181

### DEC-0186: Gold is allowed as an accent; rewards are legendary orange
- Status: APPROVED (Zac, 2026-11-16, answering Q-41: "Allow gold")
- Amends: DEC-0014 and DEC-0136's meaning colours (gold meant "a reward").
- Decision: a soft gold, champagne or bronze may be a theme's or colour scheme's accent (`core/themes.accent_problem`:
  a meaning hue reads as that meaning only from its own saturation up; amber's is 0.8). Vivid amber and orange stay
  refused: they are "something needs you". Rewards are a deep Borderlands legendary orange (`--win` `#ff8a1f`; Zac,
  2026-11-16: "A reward can be like borderlands legendary orange"), redder than the amber (`#f2b33d`) that means "needs you"; a vivid orange accent is refused.
  "Needs you" never relies on colour alone: every such item carries its word (Overdue, Soon, Needs you).
- Why: Zac chose gold accents (the Aurelia preset, "Eclipse with gold accents"); a warm look without gold felt wrong.
  The cost is that a gold accent sits near amber, and the reward orange sits near it too; the words carry the
  meaning (rewards appear in their celebrations with their labels; "needs you" items always say so).
- Related: DEC-0014, DEC-0136, DEC-0183, DEC-0184

### DEC-0187: Each app gets its own atmosphere colour, outside the meaning colours
- Status: APPROVED (Zac, 2026-11-16, answering Q-42: "I like your proposed colors"); Muse may refine the values
- Amends: `docs/design/MIA_DESIGN_SYSTEM.md`'s per-app atmosphere proposal (2026-11-07), whose orange, amber-cream and
  leaf green now collide with the meaning colours (orange is a reward, amber needs you, green is done: DEC-0186).
- Decision: the `--mod-*` tokens in `web/tokens.css`, which all point at the accent today, take their own colour, used
  only for the app's own data and header glow: Workout rose `#e0679f`, Kitchen soft cream gold `#d8c28e`, Finance
  indigo `#8f92f2`, Estate (and the homestead) olive `#a9bf72`, Skills plum `#bb8fe3`, and a Workshop token in steel
  `#93a7bc`. Missions keep the accent (their rarity colours already carry them). The accent still means MIA, active
  and selected everywhere. Each passes `core/themes.accent_problem` and reads at 6:1 or better on the background; a
  test holds that for every theme (`tests/test_appearance.py`). Built the same day: `--rgb-atmo-*` in `web/tokens.css`,
  set per page from `<body data-app>` (workout; kitchen; workshop, business, made; budget; real_estate, greenhouse,
  flock; skills, taught_skills). A theme or scheme may opt out (one colour throughout), and the high-contrast
  mode keeps its white.
- Why: Zac's handoff (prompt 24 §6) asks for each app to feel like its own place inside one system, and the plan's
  phase A6 carries it. Choosing colours is Zac's and Muse's call, so this is a proposal.
- Related: DEC-0023, DEC-0183, DEC-0184, DEC-0186

### DEC-0188: Prompt 23 (Universal Intelligence) is built by growing what exists; the run record first
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED (Claude on Fable, 2026-11-16; Zac's handoff of 2026-11-15, prompt 23)
- Decision: the handoff's capabilities are extensions of systems MIA has, with no new service: the Universal Action
  Layer (`core/ual.py`) takes the shelf, drag and drop and the PC's front doors; links, history and search take recall
  by meaning and workspaces; taught skills, workflows and browser routines share one run record, on which plans
  across apps and the stop are built; the makers and Forge are the creation system; the action contract, grants, the
  gate and undo are the floor under all of it. The five domains are groupings, not processes. Rejected as proposed: a
  separate knowledge graph, preferences engine, notification system or workflow engine. The review, with every
  feature classed, is `docs/mia_os/MIA_OS_UNIVERSAL_INTELLIGENCE_REVIEW.md`; Opus reviews it independently next.
- Why: about two thirds of the handoff is built or planned (the UAL to phase U3, teaching by demonstration twice,
  World Intelligence, the first maker). Its own instruction is to avoid new services where existing ones extend. Three
  engines already run steps; a fourth for plans, with a stop that must know the steps, is the moment to give them one
  record.
- Opus's independent review (2026-11-16, the review's section 14): agrees, with three changes: the meaning index
  is sealed in `MIA_HOME`, not a plain cache; browser routines move onto the run record first (their waiting step is
  lost on a restart today); undo by time restores each action's files together or not at all.
- Zac's answers (2026-11-16): Q-43, only what he sends; Q-46, "opus can start now". Q-44 and Q-45 open: he asked
  why, and for more detail (answered in the chat; recorded in the review's section 13).
- Related: DEC-0165, DEC-0123, DEC-0167, DEC-0117, DEC-0156, DEC-0175, DEC-0176, DEC-0181

### DEC-0189: The Linux foundation: Fedora Atomic (KDE) as a bootc image from the repository; the distribution's kernel
- Status: APPROVED (Zac, 2026-11-16, answering Q-47: "yes"), conditional on proofs of concept 1 and 2 as written; Ubuntu 26.04 LTS stays the fallback
  DEC-0157 proposed and Zac named (DEC-0168: "Fedora for the PC"). **Needs proofs of concept 1 and 2.**
- Question: which Linux, kernel and delivery mechanism carry MIA OS on the PC?
- Requirements: REQ-ARC-001, 002, 011; REQ-HW-002; REQ-OPS-001; REQ-REL-009; REQ-SEC-008.
- Options: Fedora Atomic as a bootc image; Universal Blue's Aurora as the base; Ubuntu 26.04 LTS; Debian 13;
  openSUSE's transactional desktops; NixOS; Arch; a distribution or kernel of our own.
- Recommended: Fedora's KDE Atomic desktop consumed as a bootc image built from a `Containerfile` in this repository;
  the distribution's kernel unmodified, no out-of-tree modules on the PC; MIA's own pinned Python and locked
  environment inside the image (Fedora 45's system Python is 3.15, newer than MIA supports); Raspberry Pi OS on the
  Pi as decided; Ubuntu 26.04 LTS the fallback; Aurora's build template the pattern for the pipeline.
- Reasoning and evidence: it alone has both image-based updates with rollback and, in its own repositories, the GPU
  compute stack for the RX 7900 XTX with the model runner MIA uses (`ollama-rocm` for Fedora 45). Sources and the
  full comparison: `docs/mia_os/MIA_OS_CORE_TECHNOLOGY_EVALUATION.md` §1, §9; `MIA_OS_LINUX_FOUNDATION.md`.
- Advantages: rebuilt from files, atomic, recoverable; current kernel and Mesa; no distribution of ours to maintain.
- Disadvantages: Fedora's bootc desktops are arriving, not finished; a rebase twice a year; AMD's own matrix names
  Ubuntu, not Fedora; no installing system packages by hand.
- Dependencies: PoC 1 (GPU compute on Fedora 45 from a live USB), PoC 2 (build, switch, update, roll back in a VM).
- Security: a read-only signed system; Secure Boot's stock chain kept. Operations: a build job, an offered update.
  Migration: MIA's data moves by copy and re-sealing; Windows stays on its own drive.
- Confidence: high for the direction; medium until the GPU is measured.
- Related: DEC-0157, DEC-0168, DEC-0154, DEC-0177

### DEC-0190: MIA on the OS is a modular platform with one coordinator
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED; its one question to Zac answered (Q-51, 2026-11-16: "yes": MIA keeps running on the PC when he's signed out)
- Question: independent services, one central runtime, or a coordinator with separate parts?
- Requirements: REQ-ARC-002, 004, 009; REQ-REL-003, 010; REQ-FUN-041.
- Options: independent services; one process doing everything (today); a coordinator with separate processes.
- Recommended: the MIA Runtime stays the single owner and only writer of his records and the one place a change is
  approved and recorded. Everything that can fail, hang or be attacked separately is its own process around it: the
  shell, the model server, the system helper, the capture agent, her browser, each extension, heavy jobs. No system
  unit requires a MIA unit.
- Reasoning: two writers of the stores is the fault the instance lock exists to prevent; one process for everything
  lets a hung model call or a crashing extension take reminders with it. `MIA_OS_CORE_ARCHITECTURE.md` §3, §8.
- Advantages: each part fails alone; the OS never depends on MIA. Disadvantages: the runtime is a single point of
  failure for MIA's functions (accepted: its restart takes seconds and loses nothing).
- Dependencies: DEC-0155's remaining steps (the window as a client; autostart). Security: the process that holds
  his records never parses untrusted input once workers exist. Migration: incremental; nothing is rewritten.
- Confidence: high.
- Related: DEC-0155, DEC-0176

### DEC-0191: Wayland; two sessions at login; on the PC one compositor technology for both
- Status: APPROVED as a direction (Zac, 2026-11-16, Q-48: "go with your recommendations"): test KDE's compositor and cage in proof of concept 3, lean to KDE's on the PC; cage on the Pi; final in Prompt 10
  Prompt 10.** Amends DEC-0157's "cage plus a browser" for the PC; cage stays the Pi's.
- Question: what draws MIA's session, and how do it and the conventional desktop coexist?
- Requirements: REQ-FUN-001, 063; REQ-UX-020, 022, 023; REQ-PER-002.
- Options: cage with a browser; KWin with MIA's shell as its client; a full Plasma session with MIA on top; a
  compositor of our own.
- Recommended: Wayland only. Two entries at login for the same person, MIA's the default, sharing every user-level
  service (the runtime above all) and never running at once. On the PC, KDE's compositor for both, with MIA's shell
  as a client in hers; cage on the Pi. The shell's host provisionally the Qt WebEngine host MIA has.
- Reasoning: cage shows one application, so workspaces that restore apps, and Zac's later handoffs (prompts 23, 24),
  can't be met in MIA's session; one compositor technology means one portal backend, lock screen and accessibility
  path. KWin as a single-client session is reported working and isn't a supported login path, hence the test.
  `MIA_OS_GRAPHICAL_AND_SESSION_ARCHITECTURE.md` §3.
- Advantages: ordinary windows inside MIA's session; less to maintain. Disadvantages: unproven; more memory than
  cage. Fallbacks: cage for the MVP; an existing small compositor before writing any.
- Confidence: medium.
- Related: DEC-0157, DEC-0182, DEC-0183

### DEC-0192: Communication: HTTP and SSE for surfaces, D-Bus for the OS, events as "re-read" signals, no broker
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED (Claude on Fable, 2026-11-16, Prompt 05). New recommendation; answers T-02 and T-06.
- Question: how do MIA's parts, the OS and other programs talk?
- Requirements: REQ-ARC-004, 005; REQ-SEC-004; REQ-FUN-041.
- Options: HTTP and SSE; a Unix socket; D-Bus; Varlink; gRPC; a message broker; shared memory.
- Recommended: surfaces reach the runtime by the existing HTTP API and live stream, on loopback, every request
  authenticated; local tools use the same API over a Unix socket checked by the caller's user; the runtime reaches OS
  services and the helper by D-Bus; conventional apps may only hand MIA a capture through one D-Bus name. An event
  between processes never carries the truth, it says where the truth changed; what needs a guarantee is a record.
  No broker, no gRPC.
- Reasoning: 265 routes and every surface exist on HTTP; the OS's services speak D-Bus and polkit authorises D-Bus
  callers; loopback is reachable by every local program, so nothing is trusted for being local.
  `MIA_OS_IPC_AND_COMMUNICATION_ARCHITECTURE.md`.
- Confidence: high.
- Related: DEC-0013, DEC-0158, DEC-0165

### DEC-0193: Storage: Btrfs on LUKS2; XDG layout; her code in the image, his data in his home, models in /var
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED (Claude on Fable, 2026-11-16, Prompt 05). New recommendation.
- Question: which filesystem, and where does everything live?
- Requirements: REQ-SEC-001, 002; REQ-REL-005, 007; REQ-FUN-006, 041; REQ-ARC-011.
- Options: Btrfs, ext4, XFS, ZFS; a storage service of MIA's own, or the filesystem and the stores.
- Recommended: on the PC one LUKS2 volume (TPM2 and a PIN) holding Btrfs subvolumes; MIA's code and locked Python
  environment in the read-only image (`/usr/lib/mia`); every store under `MIA_HOME` = `~/.local/share/mia`, sealed;
  caches in `~/.cache/mia` and never backed up; sockets in `$XDG_RUNTIME_DIR/mia`; models in `/var/lib/ollama` on
  their own subvolume, never backed up or snapshotted. ext4 on the Pi. No storage service: the filesystem is the
  file service and the stores are the record service.
- Reasoning: separate lifetimes on separate subvolumes without fixed sizes; standards (FHS, XDG) so any Linux tool
  understands it. ZFS is out of tree. `MIA_OS_STORAGE_AND_FILESYSTEM_ARCHITECTURE.md`.
- Confidence: high.
- Related: DEC-0126, DEC-0155, DEC-0169

### DEC-0194: Privilege: a helper only for what Linux would ask an administrator for, confirmed in the OS's own dialog
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED (Claude on Fable, 2026-11-16, Prompt 05). Refines DEC-0158. **Needs proofs of concept 5 and 6.**
- Question: how does MIA change the system without holding administrative power?
- Requirements: REQ-ARC-005, 010; REQ-SEC-003, 006; REQ-AUT-006, 007; REQ-FUN-006.
- Options: a root-running MIA; sudo rules; a setuid tool; a general helper; a fixed-operation helper behind polkit.
- Recommended: the runtime is his unprivileged user and uses what his signed-in session may already do (network,
  Bluetooth, power, his own Flatpak installs) through the services' own policies. A separate root helper exposes a
  short fixed list of typed operations (updates and rollback first), started on demand; each is a polkit action
  whose confirmation is drawn by the operating system, outside MIA's process, after his approval in MIA. Its rules
  are files in the image: changed only by a commit, never at run time, never by MIA. No "run a command" operation.
  MIA's own file reach is narrowed to granted folders by the kernel (Landlock) in worker processes.
- Reasoning: the second confirmation holds even if MIA is wrong or compromised; most "system" actions need no
  helper on a Linux desktop, so the root code can stay tiny. `MIA_OS_SYSTEM_PRIVILEGE_BOUNDARIES.md`.
- Advantages: a trusted path MIA can't fake; little privileged code. Disadvantages: two confirmations for a system
  change (Q-50); Landlock unproven for Python workers.
- Zac's answer (2026-11-16, Q-50: "yes at first"): every system change asks his password in the operating
  system's dialog; loosening any named action later is a reviewed change to the image.
- Confidence: high for the model; medium for Landlock.
- Related: DEC-0158, DEC-0156, DEC-0176, DEC-0181

### DEC-0195: Resources and observability from Linux's own mechanisms
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED (Claude on Fable, 2026-11-16, Prompt 05). New recommendation.
- Question: how are resources shared and the system observed without building our own managers?
- Requirements: REQ-PER-008, 009; REQ-REL-003, 004, 011; REQ-OPS-003; REQ-TRU-005, 006.
- Options: our own supervisor, limits and monitoring; systemd's control groups, the kernel's accounting, the journal.
- Recommended: systemd slices (the runtime protected and small; heavy jobs and her browser low and killed first;
  extensions with hard ceilings; the model server its own ceiling); the kernel's pressure readings as the "busy"
  signal for homeostasis on Linux; the journal as the one log; readiness and watchdog signals from the runtime;
  every system action's result read back from the system; a diagnostic snapshot on request. No metrics stack.
- Reasoning: Linux already accounts for and limits every service; MIA's value is her own pacing (built), not a
  second resource manager. `MIA_OS_SYSTEM_RESOURCE_MANAGEMENT.md`, `MIA_OS_SYSTEM_OBSERVABILITY_ARCHITECTURE.md`.
- Confidence: high; the ceilings' figures are to be measured.
- Related: DEC-0173, DEC-0155

### DEC-0196: One browser: MIA's browser becomes Zac's everyday browser
- Status: APPROVED (Zac, 2026-11-16: Q-45, "My browser and MIAs browser should be the same i think"; Q-52, the four
  rules below, "Yes to all"). Amends DEC-0117's "her own profile, none of your sign-ins".
- Decision: one browser profile per person, used by both. He browses in it as his everyday browser (a normal Edge
  window on the PC; the same browser on MIA OS), with his bookmarks and passwords imported into it once; MIA works in
  the same profile, in her own tabs. Its history is his browsing, so Recall (prompt 23, G2) reads it. The other way
  round (MIA driving his existing everyday profile) is rejected: Chromium-based browsers refuse automation of the
  default profile because any local program could then take over a signed-in browser, and asking them to allow it
  would open that door.
- Rules that come with it (Q-52, approved), because the profile is now signed in to everything:
  1. MIA acts only in her own tabs; the tab he's using is his, unless he hands it to her ("take over this tab").
  2. Sites he marks sensitive (his bank, health, email) she reads only when he asks in that moment, never on her own,
     and they're never indexed for Recall.
  3. Private (InPrivate) windows are never recorded, read or indexed.
  4. Saved passwords stay in the browser's own password manager; she never reads them, and still never types into a
     secret field (DEC-0117).
  Unchanged: every commit (pay, buy, send, post, sign up) waits for his press (`browser.commit`); page text reaches the
  model as outside text, so a page can't steer a change.
- **Built 2026-11-16 (Opus), to try at the PC:** `browser.everyday` and `browser.sensitive_sites` (per person, in
  Settings › Browser); everyday mode launches Edge without Playwright's testing switches (`EVERYDAY_DROPS`) and opens
  her own tab; `take_over_tab`, `private_sites`, `use_everyday_browser`; a private site's text withheld unless he
  asked within two minutes. Import is Edge's own (he does it). Rule 3 rests on Playwright's design and is to be
  confirmed on the PC; recall indexing isn't built yet, so "never kept for search" is a rule for it.
- Why: Zac's answer; one history makes Recall complete; one set of sign-ins means MIA's tasks work on the sites he
  already uses without signing in twice.
- Cost: her browser holds his live sessions, so a mistake or a manipulated page reaches more than before; the four
  rules and the existing gate are what contain it.
- Related: DEC-0117, DEC-0188, DEC-0194

### DEC-0197: The specialists run on local models able to do the engineering; MIA knows what he's working on
- Status: APPROVED
- Decided by: zac, 2026-11-17, answering Q-53 and Q-44: "The specialists should be local models that are capable of
  doing the engineering. We need to do whatever work makes that possible." and "Yes, mia should know what I am
  working on."
- Decision:
  - **Q-53:** a team's specialists think on models that run on his own machines, not on the cloud models the
    council uses. Making local models capable of real engineering is now work to do, not a reason to use the cloud.
    This changes `MIA_OS_SPECIALIZED_AGENT_TEAMS.md`'s recommendation, and the proposed DEC-0197 to DEC-0199 there
    are renumbered when written down.
  - **Q-44:** MIA notes what he's working on (the app and document in front of him) to tie work to a project. The
    review's safeguards still apply unless he says otherwise: names and titles only, an indicator while it's on,
    and an erase button. It moves up from "build it last".
- Consequences (to plan, Fable): which local models can do engineering on the PC's 24 GB card, measured on
  engineering tasks, not assumed; the specialists grounded in their notes and given calculators in code for every
  number (as `core/build_calcs.py` already does for builds); a checker that compares a specialist's numbers against
  code; the Pi asks the PC's model (its AI HAT+ 2 runs only small models). Q-54 to Q-58 are still open.
- Related: DEC-0188, DEC-0168, DEC-0118, `docs/mia_os/MIA_OS_SPECIALIZED_AGENT_TEAMS.md`,
  `docs/mia_os/MIA_OS_UNIVERSAL_INTELLIGENCE_REVIEW.md`

### DEC-0198: Teams as recommended (Q-54 to Q-58); growing the specialist roster stays a priority
- Status: APPROVED
- Decided by: zac, 2026-11-17 ("Yes to all, start the specialist plan. I don't want the development of the other
  specialists to end up put way on the back end so the still needs to be a priority.")
- Decision:
  - Q-54: a team never starts by itself; MIA may suggest one and starts it only on his yes.
  - Q-55: the first team's pilot is the smart greenhouse; the hoodie second.
  - Q-56: start with the 16 specialists that exist. **And** the others are not left for "when a project needs one":
    they are added in batches on a standing schedule from the start, in the order his projects need them.
  - Q-57: electrical, battery, structural and legal output is a draft that says a qualified person must check it; a
    safety review can block a design until he's seen it.
  - Q-58: the registry and workspace (T1, T2) now; coordination (T3) after plans across apps.
- The plan for local, engineering-capable specialists: `docs/mia_os/MIA_OS_LOCAL_SPECIALISTS_PLAN.md` (for his
  review). The teams document's proposed decisions (an agent is a role in the registry; a team is a run on a
  project; review is independent only across models) stand, with "cloud model" replaced by DEC-0197's local ones.
- Related: DEC-0197, DEC-0188, DEC-0109, `docs/mia_os/MIA_OS_SPECIALIZED_AGENT_TEAMS.md`

### DEC-0199: MIA adds and refines her own specialists, learns online and works offline, and runs agents in parallel
- Status: APPROVED
- Decided by: zac, 2026-11-17, answering Q-59 to Q-62: "Yes to all. MIA should have the ability to have her models inspected by Claude to test and approve them. This is similar to the Night School detail we have discussed. You should also recommend Hardware you would suggest adding to my PC set up for this ambitious project. lets continue"
- Decision (`docs/mia_os/MIA_OS_SPECIALIST_FORGE.md`, from his request in `docs/mia_os/prompts/26_SPECIALIST_FORGE_AND_PARALLEL_AGENTS.md`):
  - Q-59: MIA drafts new specialists herself (from his ask, a project's need, or a gap she notices) and builds each
    one in the lab: charter, sources, calculators tested against cited worked examples, bench tasks, the bench run.
  - Q-60: notes, study priority, bench re-runs and model choice change without asking; new calculators, bench tasks
    and any change to a charter, limits, caveat or tools only through the lab and approval.
  - Q-61: specialists research online through his own search engine and her browser, keep what they read as offline
    packs (with date and edition), and never send his records.
  - Q-62: the Workroom: up to four of her browser agents at once, read-only research first, each with its own drawn
    cursor, shown live side by side; how many his card serves is measured first.
- Related: DEC-0197, DEC-0198, DEC-0200, DEC-0117, DEC-0196

### DEC-0200: Claude inspects MIA's models and specialists before they're used
- Status: APPROVED (his request); the split of who approves what is Claude's reading of it, for him to correct
- Decided by: zac, 2026-11-17, in the same message: "MIA should have the ability to have her models inspected by
  Claude to test and approve them. This is similar to the Night School detail we have discussed."
- Decision: an **inspection** by Claude (Claude Code, headless and read-only, as Night School's teacher already is;
  Codex when Claude is resting) is a required step for anything that changes which model does a specialist's work
  or what a specialist knows how to compute: a new specialist from the Forge, a new calculator, a change in a
  specialist's model, an adapter trained by `core/model_forge.py`. Claude runs the bench itself, reads a sample of
  real worksheets, checks calculators against their cited sources, and writes a verdict (pass or hold, with the
  evidence). Code keeps it honest: a pass can't stand against a failing bench, and every verdict is kept.
- Who approves: **Claude's pass is enough, for code too** (Zac, 2026-11-17: "Claudes pass can cover code too.").
  A model choice or adapter goes live on Claude's pass; a Forge-built specialist, calculator or charter change in
  the lab merges on Claude's pass (DEC-0058's merge, with the same suite before and after and the automatic revert
  on a new failure). Zac sees every verdict and can take any back. The rules that never move: a pass can't stand
  against a failing bench or a failing suite, the inspector only reads, and nothing MIA reads can grant her
  anything (DEC-0156).
- Pending inspections go into Night School: one a night when any wait, before its other work.
- Related: DEC-0100 (Night School), DEC-0058 (the lab), DEC-0174 (another model reviews), DEC-0199

### DEC-0201: The reference PC as built is MIA OS's first target
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 06
- Decision: Start on the PC as it is (Ryzen 7 9800X3D, RX 7900 XTX 24 GB, 32 GB, 1 TB, Mini-ITX); nothing needs buying for the MVP. Conditional on PoC 1 (the card under Fedora).
- Record: docs/mia_os/MIA_OS_HARDWARE_TECHNOLOGY_EVALUATION.md §3
- Related: DEC-0189, DEC-0190, DEC-0195, DEC-0197, DEC-0199

### DEC-0202: Grow by nodes, not cards
- Status: APPROVED (Zac, 2026-11-17, Q-64: "yes")
- Proposed by: claude (Opus), 2026-11-17, Prompt 06
- Decision: The PC has one graphics slot and two full memory slots (read 2026-11-17), so MIA's compute grows by adding machines on the network. Every device is a node with a capability record. The next AI hardware is a model-serving machine (a 128 GB unified-memory mini PC class), bought only when the bench or the Workroom shows the need. Experimental until measured (Q-64).
- Record: docs/mia_os/MIA_OS_HARDWARE_TECHNOLOGY_EVALUATION.md §3
- Related: DEC-0189, DEC-0190, DEC-0195, DEC-0197, DEC-0199

### DEC-0203: A hardware capability registry from Linux's own sources
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 06
- Decision: One record per device, built from sysfs, udev, D-Bus services and read-only helper operations, each field with its source; MIA never probes hardware.
- Record: docs/mia_os/MIA_OS_HARDWARE_TECHNOLOGY_EVALUATION.md §3
- Related: DEC-0189, DEC-0190, DEC-0195, DEC-0197, DEC-0199

### DEC-0204: Linux schedules; MIA places models and orders the GPU queue
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 06
- Decision: cgroups and the kernel schedule; MIA keeps one model job per GPU at a time, conversation first, then specialists, the Workroom, background work.
- Record: docs/mia_os/MIA_OS_HARDWARE_TECHNOLOGY_EVALUATION.md §3
- Related: DEC-0189, DEC-0190, DEC-0195, DEC-0197, DEC-0199

### DEC-0205: The device family's tiers
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED; amended by Zac's answer to Q-66 ("yes all of the above", 2026-11-17): a laptop, a tablet and a
  smart display are **planned** devices, so Prompt 12 designs for them; still nothing depends on them
- Proposed by: claude (Opus), 2026-11-17, Prompt 06
- Decision: Current: the PC, the phone (Android with MIA's app), the glasses through the phone, the homestead's Pi node and safety controller. Next: a model node, the Pi running MIA Core. Later: a laptop, a smart display, the truck. Speculative: MIA's own hardware. Nothing depends on a later or speculative device.
- Record: docs/mia_os/MIA_OS_HARDWARE_TECHNOLOGY_EVALUATION.md §3
- Related: DEC-0189, DEC-0190, DEC-0195, DEC-0197, DEC-0199

### DEC-0206: MIA is the program, not the model
- Status: APPROVED (Zac, 2026-11-17: "Yes to all your recommendations, however I am not too concerned about MIA knowing who is talking to her.")
- Proposed by: claude (Opus), 2026-11-17, Prompt 07
- Decision: Her identity (`core/personality.py`), memory (her stores), decisions and safety (code) live in MIA; any capable model can speak as her; no identity in weights.
- Record: docs/mia_os/MIA_OS_INTELLIGENCE_TECHNOLOGY_EVALUATION.md §3
- Related: DEC-0197, DEC-0200, DEC-0202, DEC-0204

### DEC-0207: One provider interface; local first; cloud only on a per-request yes
- Status: APPROVED (Zac, 2026-11-17: "Yes to all your recommendations, however I am not too concerned about MIA knowing who is talking to her.")
- Proposed by: claude (Opus), 2026-11-17, Prompt 07
- Decision: `LLMBackend` widened (structured output, embeddings, vision) with adapters for Ollama, OpenAI-compatible runners and later Hailo; a cloud adapter refuses any request without a consent token for exactly that content.
- Record: docs/mia_os/MIA_OS_INTELLIGENCE_TECHNOLOGY_EVALUATION.md §3
- Related: DEC-0197, DEC-0200, DEC-0202, DEC-0204

### DEC-0208: Routing in code from measurements
- Status: APPROVED (Zac, 2026-11-17: "Yes to all your recommendations, however I am not too concerned about MIA knowing who is talking to her.")
- Proposed by: claude (Opus), 2026-11-17, Prompt 07
- Decision: Task class, the capability registry's measured results and the device's state choose the model; a model's claims are never used; every route has a fallback ending in a computed answer.
- Record: docs/mia_os/MIA_OS_INTELLIGENCE_TECHNOLOGY_EVALUATION.md §3
- Related: DEC-0197, DEC-0200, DEC-0202, DEC-0204

### DEC-0209: MIA's own council on local models of different families
- Status: APPROVED (Zac, 2026-11-17: "Yes to all your recommendations, however I am not too concerned about MIA knowing who is talking to her.")
- Proposed by: claude (Opus), 2026-11-17, Prompt 07
- Decision: Independent answers, cross-family critique, synthesis in code where possible, disagreement kept; the development council unchanged.
- Record: docs/mia_os/MIA_OS_INTELLIGENCE_TECHNOLOGY_EVALUATION.md §3
- Related: DEC-0197, DEC-0200, DEC-0202, DEC-0204

### DEC-0210: Memory in her stores, one recall index beside them
- Status: APPROVED (Zac, 2026-11-17: "Yes to all your recommendations, however I am not too concerned about MIA knowing who is talking to her.")
- Proposed by: claude (Opus), 2026-11-17, Prompt 07
- Decision: A per-person sqlite-vec index of refs and vectors, hits re-read from the stores; nomic-embed-text now, qwen3-embedding measured; the private journal excluded by default.
- Record: docs/mia_os/MIA_OS_INTELLIGENCE_TECHNOLOGY_EVALUATION.md §3
- Related: DEC-0197, DEC-0200, DEC-0202, DEC-0204

### DEC-0211: Voice stays local; whisper.cpp measured for the PC
- Status: APPROVED (Zac, 2026-11-17: "Yes to all your recommendations, however I am not too concerned about MIA knowing who is talking to her.")
- Proposed by: claude (Opus), 2026-11-17, Prompt 07
- Decision: Vosk and Kokoro stay; whisper.cpp replaces Vosk on the PC only if it measures better on his own phrases; barge-in through the stop.
- Record: docs/mia_os/MIA_OS_INTELLIGENCE_TECHNOLOGY_EVALUATION.md §3
- Related: DEC-0197, DEC-0200, DEC-0202, DEC-0204

### DEC-0212: Three kinds of learning, each with its own gate
- Status: APPROVED (Zac, 2026-11-17: "Yes to all your recommendations, however I am not too concerned about MIA knowing who is talking to her.")
- Proposed by: claude (Opus), 2026-11-17, Prompt 07
- Decision: Remembering by his words; behaviour from evidence, undoable; weights only through the model forge, the bench and Claude's inspection; no training on his private records without his yes for that dataset.
- Record: docs/mia_os/MIA_OS_INTELLIGENCE_TECHNOLOGY_EVALUATION.md §3
- Related: DEC-0197, DEC-0200, DEC-0202, DEC-0204

### DEC-0213: The action contract is the one execution boundary
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 08
- Decision: Every change MIA makes, in her apps, the system or a device, is an action kind on `core/actions.py`'s contract (describe, grant check, approval, execute, record, undo); models only propose.
- Record: docs/mia_os/MIA_OS_AUTONOMY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0156, DEC-0181, DEC-0188, DEC-0198

### DEC-0214: One task model
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 08
- Decision: Goals become plans of steps with dependencies; every plan is a run; plans, workflows, taught skills, browser routines and teams converge on the step model gradually.
- Record: docs/mia_os/MIA_OS_AUTONOMY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0156, DEC-0181, DEC-0188, DEC-0198

### DEC-0215: Autonomy grows only by grants he gives
- Status: APPROVED as amended (Zac, 2026-11-17, Q-73: "MIA should offer an approve for now or Approve going forward option."): every approval card offers **Approve Once** and **Approve From Now On**; the second makes a standing grant for that kind (listed with his other grants, taken back there, lapsing after 90 days unused). Never offered for kinds that move money, send messages, publish, delete outside undo or change the system, or any kind tiered never. The evidence-based offer ("you've approved this five times") stays as a reminder.
- Proposed by: claude (Opus), 2026-11-17, Prompt 08
- Decision: The tiers plus grants (learned skills, published workflows); MIA may offer a standing grant with the evidence of repeated unchanged approvals; money, messages, publishing, deletion outside undo and system changes are never grantable.
- Record: docs/mia_os/MIA_OS_AUTONOMY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0156, DEC-0181, DEC-0188, DEC-0198

### DEC-0216: Risk computed in code sets the least tier
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 08
- Decision: From reach, reversibility, money, other people and physical effect; an undeclared kind is treated as needing approval; a test sweeps every kind.
- Record: docs/mia_os/MIA_OS_AUTONOMY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0156, DEC-0181, DEC-0188, DEC-0198

### DEC-0217: Proactive help only through the gate
- Status: APPROVED (Zac, 2026-11-17, Q-74 yes); no quiet hours (Q-75: "I don't need quiet hours.")
- Proposed by: claude (Opus), 2026-11-17, Prompt 08
- Decision: Every unprompted message through the communication gate, triggered by records; what he's working on shapes relevance and timing only; quiet hours.
- Record: docs/mia_os/MIA_OS_AUTONOMY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0156, DEC-0181, DEC-0188, DEC-0198

### DEC-0218: Done means read back
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 08
- Decision: After executing, code reads the effect back (the store, the page, the device, the system); a model's report of success never marks a step done.
- Record: docs/mia_os/MIA_OS_AUTONOMY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0156, DEC-0181, DEC-0188, DEC-0198

### DEC-0219: Agents propose; the coordinator acts
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 08
- Decision: Agents are roles with read-only tools writing to a project's workspace; only the coordinator in code turns their recommendations into proposals on the contract.
- Record: docs/mia_os/MIA_OS_AUTONOMY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0156, DEC-0181, DEC-0188, DEC-0198

### DEC-0220: One capability truth registry
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 09
- Decision: One registry of what MIA can do, derived from the code, tests, runtime and the Fix-It Log, with explicit states (working, partial, degraded, unavailable here, malfunctioning, unverified, planned, retired); never edited by hand or by a model.
- Record: docs/mia_os/MIA_OS_SELF_AWARENESS_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0058, DEC-0173, DEC-0195, DEC-0200

### DEC-0221: Provenance on every self-statement
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 09
- Decision: Everything MIA says about herself carries its provenance (verified, inferred, documented, planned, unknown) and only the strongest label it can prove; never "I can" from a plan.
- Record: docs/mia_os/MIA_OS_SELF_AWARENESS_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0058, DEC-0173, DEC-0195, DEC-0200

### DEC-0222: Health and performance from Linux and her own counters
- Status: APPROVED (Zac, 2026-11-17, Q-77 yes): she may restart her own services, reload a model or re-run a failed job when a check fails (no code or settings change), telling him after.
- Proposed by: claude (Opus), 2026-11-17, Prompt 09
- Decision: systemd, the journal, hwmon, SMART, psutil, the turn trace and the loops, joined in one view; no metrics server.
- Record: docs/mia_os/MIA_OS_SELF_AWARENESS_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0058, DEC-0173, DEC-0195, DEC-0200

### DEC-0223: Quality by code checks, corrections and fixed sets
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 09
- Decision: Response quality is judged by rules in code, his corrections and ratings, and fixed evaluation sets; a drop opens a finding with its evidence.
- Record: docs/mia_os/MIA_OS_SELF_AWARENESS_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0058, DEC-0173, DEC-0195, DEC-0200

### DEC-0224: Investigations end in a reproducing test
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 09
- Decision: A root cause is a hypothesis until a test that fails now reproduces it; every fix she proposes comes with that test.
- Record: docs/mia_os/MIA_OS_SELF_AWARENESS_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0058, DEC-0173, DEC-0195, DEC-0200

### DEC-0225: Self-development only through the lab
- Status: APPROVED (Zac, 2026-11-17, Q-76 and Q-78 yes): her merged changes reach him as a daily summary, each with an Undo; the protected list is shown to him and extended with grants, the stop, browser safety, action effects and her inspection.
- Proposed by: claude (Opus), 2026-11-17, Prompt 09
- Decision: No change reaches her code except through the lab (worktree, test first, suite before and after, Claude's pass, merge, automatic revert); the protected list (her safeguards, the lab, grants, the stop, browser safety, action effects, inspection) is never hers to change.
- Record: docs/mia_os/MIA_OS_SELF_AWARENESS_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0058, DEC-0173, DEC-0195, DEC-0200

### DEC-0226: New capabilities only through one path
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 09
- Decision: Gap, proposal, lab, then the registry, each new capability arriving with its tier, tests, parity decision, loop or reason, and documentation.
- Record: docs/mia_os/MIA_OS_SELF_AWARENESS_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0058, DEC-0173, DEC-0195, DEC-0200

### DEC-0227: The shell is MIA's web front end in a full-screen window under KWin
- Status: APPROVED (Zac, 2026-11-17, Q-79 yes): ordinary windows in MIA's session are switched from her own strip; KDE's taskbar stays in the Plasma session. Proof of concept 3 still confirms the compositor.
- Proposed by: claude (Opus), 2026-11-17, Prompt 10
- Decision: In MIA's session, KWin manages every window; her shell is the existing web front end in its Qt WebEngine host, full screen, restarted by a systemd user unit; ordinary Linux apps open as KWin windows beside it; KDE Plasma is a login entry and one press away. Settles DEC-0191's lean; proof of concept 3 confirms; cage is the MVP fallback.
- Record: docs/mia_os/MIA_OS_DESKTOP_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0124, DEC-0125, DEC-0189, DEC-0191

### DEC-0228: One navigation model
- Status: APPROVED as amended (Zac, 2026-11-17, Q-82: "the display is important and is for me and my wife to use"): the household display is planned for real, a shared view of household stores for him and his wife.
- Proposed by: claude (Opus), 2026-11-17, Prompt 10
- Decision: Areas, each area's dashboard, then apps; Talk from anywhere; a status strip; the same on every device, shown differently (DEC-0125).
- Record: docs/mia_os/MIA_OS_DESKTOP_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0124, DEC-0125, DEC-0189, DEC-0191

### DEC-0229: Unified search that never executes a change
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 10
- Decision: One search over her records, the recall index, the system's file index (Baloo), desktop entries and capabilities; every result typed open, find, ask, start or do; start and do only open an approval card.
- Record: docs/mia_os/MIA_OS_DESKTOP_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0124, DEC-0125, DEC-0189, DEC-0191

### DEC-0230: Context only by explicit share; workspaces restored through KWin
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 10
- Decision: She reads a window, file or selection only when he shares it through the system's portal, each shown as a removable chip; project workspaces are her records bound to KWin virtual desktops and restored from desktop entries, with no app integration needed.
- Record: docs/mia_os/MIA_OS_DESKTOP_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0124, DEC-0125, DEC-0189, DEC-0191

### DEC-0231: Ambient, Workspace and Immersive as states of one shell
- Status: APPROVED (Zac, 2026-11-17, Q-80 yes): the second monitor shows the ambient view; "MIA should be adaptable and understanding of available monitors so if I turn one off she flows with just 1."
- Proposed by: claude (Opus), 2026-11-17, Prompt 10
- Decision: Three presentation states of the same shell and session, each returning him where he was; alarms and urgent messages are never held.
- Record: docs/mia_os/MIA_OS_DESKTOP_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0124, DEC-0125, DEC-0189, DEC-0191

### DEC-0232: One notification pipeline
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 10
- Decision: Her own messages through the communication gate; apps' and the OS's through the freedesktop notification service; one history with source and why.
- Record: docs/mia_os/MIA_OS_DESKTOP_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0124, DEC-0125, DEC-0189, DEC-0191

### DEC-0233: Apps stay in the framework that suits them
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 10
- Decision: MIA's apps on the shared web frame; conventional Linux apps native through Flatpak and their desktop entries; no framework forced on either.
- Record: docs/mia_os/MIA_OS_DESKTOP_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0124, DEC-0125, DEC-0189, DEC-0191

### DEC-0234: One design system for every device
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 11
- Decision: Visual values live only in tokens (web/tokens.css), set by validated theme data (core/themes.py); the desktop, phone and glasses render MIA's web screens with the full or a reduced token set; conventional apps are offered a matching KDE colour scheme.
- Record: docs/mia_os/MIA_OS_VISUAL_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0136, DEC-0183, DEC-0184, DEC-0186, DEC-0187

### DEC-0235: The identity holds without colour, transparency or motion
- Status: APPROVED (Zac, 2026-11-18, Q-85 yes): a Light theme now; Graffiti and a Neon theme later.
- Proposed by: claude (Opus), 2026-11-17, Prompt 11
- Decision: The orb's shapes and labels, the one accent that means MIA, mono technical labels and the layered layout carry the identity; a Light theme beside the existing high-contrast setting; contrast checked for every theme and tier.
- Record: docs/mia_os/MIA_OS_VISUAL_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0136, DEC-0183, DEC-0184, DEC-0186, DEC-0187

### DEC-0236: Themes and personalisation are validated data, never code
- Status: APPROVED (Zac, 2026-11-18, Q-83 "sure"): the Theme Studio may start from one of his pictures, with a readable palette suggested, and the orb's style chosen.
- Proposed by: claude (Opus), 2026-11-17, Prompt 11
- Decision: As the Theme Studio already does: a theme is checked data (known tokens, clamped values, a backdrop as one of his pictures, a chime set), saved, exported and imported as a mia-theme/1 file; no CSS, script or URLs; a theme failing contrast is refused with the reason; meaning colours, the approval card and the orb's state shapes can't be changed.
- Record: docs/mia_os/MIA_OS_VISUAL_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0136, DEC-0183, DEC-0184, DEC-0186, DEC-0187

### DEC-0237: The orb: one component, fourteen states
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 11
- Decision: Idle, listening, processing, thinking, council, speaking, interrupted, waiting for approval, executing, background, success, warning, error, unavailable, muted; each from a real event, with its label and a distinct shape or colour, and a static glyph in reduced motion.
- Record: docs/mia_os/MIA_OS_VISUAL_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0136, DEC-0183, DEC-0184, DEC-0186, DEC-0187

### DEC-0238: Motion in three speeds, meaningful apart from decorative
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-17, Prompt 11
- Decision: 120, 240 and 480 ms; meaningful motion always shown (a fade in reduced motion); decorative motion off in reduced motion, light or no effects, when hidden and while her models generate; nothing blocks input.
- Record: docs/mia_os/MIA_OS_VISUAL_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0136, DEC-0183, DEC-0184, DEC-0186, DEC-0187

### DEC-0239: Spatial interfaces are views of the same capabilities
- Status: APPROVED as amended (Zac, 2026-11-18, Q-86: "I was thinking either an old android or the pi5"): the Zeta Astralis prototype runs on an old Android phone or the Raspberry Pi 5 with a small screen.
- Proposed by: claude (Opus), 2026-11-17, Prompt 11
- Decision: Portals open the same screens and actions as the sidebar, search and Talk; the Nexus stays Living Worlds'; every spatial feature is labelled by the hardware it needs.
- Record: docs/mia_os/MIA_OS_VISUAL_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0136, DEC-0183, DEC-0184, DEC-0186, DEC-0187

### DEC-0240: A small local audio identity
- Status: APPROVED (Zac, 2026-11-18, Q-84 yes): listening on and off, "needs you" and errors on by default; done and message chimes off; alarms always.
- Proposed by: claude (Opus), 2026-11-17, Prompt 11
- Decision: The win sounds kept; quiet listening, needs-you, error and done tones added the same way (made in the browser), each with a visual twin, all off with the existing sound setting; alarms always sound.
- Record: docs/mia_os/MIA_OS_VISUAL_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0136, DEC-0183, DEC-0184, DEC-0186, DEC-0187

### DEC-0241: One MIA per person: the PC the hub, full engines that work alone
- Status: APPROVED (Zac, 2026-11-18, Q-87 and Q-89): the Pi 5's first job is the household display on the TV (HDMI); the laptop he already has runs as a full engine, thinking on the PC when it can.
- Proposed by: claude (Opus), 2026-11-18, Prompt 12
- Decision: The PC is the hub (records of truth, big models, heavy jobs); the phone (later the laptop) runs the full engine and works alone; the glasses, the household display and Zeta Astralis are endpoints that keep no records; Pi nodes run the Core edition; controllers and sensors keep their own firmware. One codebase, told apart by profile.
- Record: docs/mia_os/MIA_OS_DISTRIBUTED_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0022, DEC-0126, DEC-0185, DEC-0192, DEC-0202, DEC-0207

### DEC-0242: Trust by pairing: one key per device
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 12
- Decision: A device is paired by the person (his password, never an account), holds its own key whose hash alone the hub keeps, is listed in Sign-ins with its kind and last contact, and can be unlinked from any trusted device; keys are scoped to their kind (a person's, a household's, a sensor's one series, a node's snapshots).
- Record: docs/mia_os/MIA_OS_DISTRIBUTED_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0022, DEC-0126, DEC-0185, DEC-0192, DEC-0202, DEC-0207

### DEC-0243: Sync stays the three-way merge by record id
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 12
- Decision: Driven by the device that travels, with the hub only answering; one base per device; the history merged by event id; a conflict on the same field keeps the losing value in the history and tells him; derived and device-only data never syncs.
- Record: docs/mia_os/MIA_OS_DISTRIBUTED_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0022, DEC-0126, DEC-0185, DEC-0192, DEC-0202, DEC-0207

### DEC-0244: HTTP and server-sent events over the home network or Tailscale
- Status: APPROVED (Zac, 2026-11-18, Q-88 yes): away from home only through Tailscale, never an open port.
- Proposed by: claude (Opus), 2026-11-18, Prompt 12
- Decision: Every request signed by a paired device; changes reach other devices as signals to re-read; no open ports, no broker; encrypted on the home network as through Tailscale away.
- Record: docs/mia_os/MIA_OS_DISTRIBUTED_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0022, DEC-0126, DEC-0185, DEC-0192, DEC-0202, DEC-0207

### DEC-0245: Thinking on the most capable reachable machine
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 12
- Decision: The hub's GPU, then a model node when one exists, then the device's own model, said each time; speech recognised where it was heard; long jobs on the hub, the asking device told when done; a cloud model only on his yes for that request.
- Record: docs/mia_os/MIA_OS_DISTRIBUTED_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0022, DEC-0126, DEC-0185, DEC-0192, DEC-0202, DEC-0207

### DEC-0246: Controllers keep their loops and their safety
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 12
- Decision: A controller's safety never depends on MIA, the PC or the network; MIA reads, explains and proposes; a change is an approved action sent to the controller's own interface and read back; stop everything never touches the greenhouse.
- Record: docs/mia_os/MIA_OS_DISTRIBUTED_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0022, DEC-0126, DEC-0185, DEC-0192, DEC-0202, DEC-0207

### DEC-0247: A lost device is unlinked from anywhere
- Status: APPROVED (Zac, 2026-11-18, Q-90 yes): an unlinked phone erases its MIA data when it next reaches the PC.
- Proposed by: claude (Opus), 2026-11-18, Prompt 12
- Decision: Its key refused at once, its data sealed with its own key and erased when it next reaches the hub; a new device is paired and filled by sync; a replaced hub is refilled from a backup or a full engine.
- Record: docs/mia_os/MIA_OS_DISTRIBUTED_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0022, DEC-0126, DEC-0185, DEC-0192, DEC-0202, DEC-0207

### DEC-0248: Authority comes only from the person
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 13
- Decision: Every change goes through the one action contract (tier, grants, card, stop, record, undo); grants come only from his own acts; nothing MIA reads can grant her anything; each trust boundary is enforced in code where it's crossed.
- Record: docs/mia_os/MIA_OS_SECURITY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0126, DEC-0156, DEC-0194, DEC-0207, DEC-0215, DEC-0242

### DEC-0249: Everything read from outside is data
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 13
- Decision: Web pages, email, documents, messages, photos, other agents' notes and model output reach the model marked as data; no proposal they lead to runs without a card or a grant he gave; an injection test set runs with the suite.
- Record: docs/mia_os/MIA_OS_SECURITY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0126, DEC-0156, DEC-0194, DEC-0207, DEC-0215, DEC-0242

### DEC-0250: Identity in layers; approvals bound and used once
- Status: APPROVED as amended (Zac, 2026-11-18, Q-92: "no but it should offer it"): two-step sign-in is offered, never required.
- Proposed by: claude (Opus), 2026-11-18, Prompt 13
- Decision: The OS's own login on MIA OS; MIA's accounts with two-step away from the PC; a key per device; an approval bound to one proposal, the exact parameters its card showed and the person, used once and expiring.
- Record: docs/mia_os/MIA_OS_SECURITY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0126, DEC-0156, DEC-0194, DEC-0207, DEC-0215, DEC-0242

### DEC-0251: Four data classes
- Status: APPROVED (Zac, 2026-11-18, Q-91 yes): sensitive data never to a cloud model, even on a yes.
- Proposed by: claude (Opus), 2026-11-18, Prompt 13
- Decision: Public, personal, sensitive (health, money, journal, location history, relationships, conversations) and secret (passwords, keys, codes), each deciding sealing, sync, model use, display and voice; sensitive and secret never to a cloud model; personal only on his yes, minimised.
- Record: docs/mia_os/MIA_OS_SECURITY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0126, DEC-0156, DEC-0194, DEC-0207, DEC-0215, DEC-0242

### DEC-0252: Encryption in three layers
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 13
- Decision: The whole drive (LUKS2 with the TPM on MIA OS), each store sealed (AES-256-GCM, the data key in the TPM, DPAPI or the Android Keystore), each vault under its own key; backups encrypted; the recovery key his, offline.
- Record: docs/mia_os/MIA_OS_SECURITY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0126, DEC-0156, DEC-0194, DEC-0207, DEC-0215, DEC-0242

### DEC-0253: Least privilege
- Status: APPROVED as amended (Zac, 2026-11-18, Q-94: "yes but should all be able to run locally by the time she is built out"): add-ons only from MIA's own repository until sandboxed, and every add-on and capability running on his own machines once MIA is complete.
- Proposed by: claude (Opus), 2026-11-18, Prompt 13
- Decision: The runtime unprivileged with systemd's sandboxing; system changes only through the fixed-operation helper and the OS's own dialog; agents read-only, delegation never raising scope; apps limited to their manifest; third-party add-ons only once sandboxed; every dependency pinned and checked.
- Record: docs/mia_os/MIA_OS_SECURITY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0126, DEC-0156, DEC-0194, DEC-0207, DEC-0215, DEC-0242

### DEC-0254: Fail closed for changes; safety outside MIA; an audit trail that can't be rewritten
- Status: APPROVED (Zac, 2026-11-18, Q-93 yes): the lockdown phrase included.
- Proposed by: claude (Opus), 2026-11-18, Prompt 13
- Decision: When a session, grant or authorization can't be evaluated, a change waits and says why; physical safety lives in hardware and controllers; the security log is hash-chained with its head copied to another device; a lockdown in one phrase.
- Record: docs/mia_os/MIA_OS_SECURITY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0126, DEC-0156, DEC-0194, DEC-0207, DEC-0215, DEC-0242

### DEC-0255: The OS boots without MIA; readiness in levels
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 14
- Decision: Nothing of MIA's is in the boot path or required for login; her runtime starts as his user service (lingering), Wanting optional services, never Requiring them; it reports core, voice, models and all ready, and the shell opens at core ready saying what isn't ready yet.
- Record: docs/mia_os/MIA_OS_RELIABILITY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0155, DEC-0157, DEC-0189, DEC-0193, DEC-0195, DEC-0222

### DEC-0256: Each part its own unit, with restart limits, a watchdog and its own slice
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 14
- Decision: The runtime, the shell, Ollama, the helper and the node link are separate systemd units; the runtime is restarted at most three times in a row then stops and says so; a watchdog catches a hang; each runs in a slice with limits.
- Record: docs/mia_os/MIA_OS_RELIABILITY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0155, DEC-0157, DEC-0189, DEC-0193, DEC-0195, DEC-0222

### DEC-0257: Whole-image updates at a restart he allows, rolled back by themselves
- Status: APPROVED (Zac, 2026-11-18, Q-95 as recommended): updates install by themselves at night when nothing's running, with a message in the morning.
- Note: Text corrected (Prompt 17): Zac's Q-95 answer governs: updates install by themselves at night when nothing is running, roll back by themselves when they fail, and the previous deployment stays one choice away; REQ-OPS-001 and REQ-REL-023 follow it.
- Proposed by: claude (Opus), 2026-11-18, Prompt 14
- Decision: The signed image (the OS and MIA's code) is checked, downloaded in the background, verified, staged, his data snapshotted, applied at a restart he allows; greenboot's health checks failing twice boot the previous deployment.
- Record: docs/mia_os/MIA_OS_RELIABILITY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0155, DEC-0157, DEC-0189, DEC-0193, DEC-0195, DEC-0222

### DEC-0258: Data reliability in layers
- Status: APPROVED (Zac, 2026-11-18, Q-97 as recommended): a UPS when convenient.
- Proposed by: claude (Opus), 2026-11-18, Prompt 14
- Decision: Atomic writes and the previous copy (built), Btrfs snapshots hourly and before updates, the append-only history, a start-time integrity check, a damaged settings file never stopping MIA, his data never pruned for space.
- Record: docs/mia_os/MIA_OS_RELIABILITY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0155, DEC-0157, DEC-0189, DEC-0193, DEC-0195, DEC-0222

### DEC-0259: Backups in two places, restored monthly by a drill
- Status: APPROVED (Zac, 2026-11-18, Q-96 and Q-98 as recommended): the second copy on an external drive and the laptop; the monthly drill runs by itself.
- Proposed by: claude (Opus), 2026-11-18, Prompt 14
- Decision: The nightly encrypted backup (built) also copied off the PC, 7 nightly, 4 weekly and 6 monthly kept; a monthly drill restores into a scratch folder, opens every store and reports.
- Record: docs/mia_os/MIA_OS_RELIABILITY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0155, DEC-0157, DEC-0189, DEC-0193, DEC-0195, DEC-0222

### DEC-0260: Plasma, safe mode and the previous deployment as the fallbacks
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 14
- Decision: Plasma at login; MIA safe mode with no jobs, models, grants or custom theme; the previous deployment in the boot menu; a recovery USB with the recovery key.
- Record: docs/mia_os/MIA_OS_RELIABILITY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0155, DEC-0157, DEC-0189, DEC-0193, DEC-0195, DEC-0222

### DEC-0261: Reliability objectives
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 14
- Decision: No records lost to a crash; at most a day if the PC is destroyed, none if the phone synced; login to Home under 10 seconds; a new PC running his MIA in about two hours; every recovery told in plain words.
- Record: docs/mia_os/MIA_OS_RELIABILITY_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0155, DEC-0157, DEC-0189, DEC-0193, DEC-0195, DEC-0222

### DEC-0262: One repository, its layers enforced
- Status: APPROVED (Zac, 2026-11-18, Q-99): the repository stays public for now, revisited when MIA OS ships.
- Proposed by: claude (Opus), 2026-11-18, Prompt 15
- Decision: One repository (core, apps, web, server, gui, homestead, android-phone, os, deploy, tools, tests, docs, work), its layering checked by tests; nothing personal, secret or describing an unfixed weakness committed; his data folders never in git.
- Record: docs/mia_os/MIA_OS_DEVELOPMENT_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0058, DEC-0069, DEC-0104, DEC-0160, DEC-0174, DEC-0189, DEC-0200

### DEC-0263: A reproducible setup
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 15
- Decision: Python dependencies locked with hashes (uv), Python pinned, the setup scripts that exist, a Fedora toolbox matching the image, models recorded by digest; any new machine reaches a passing suite by one written procedure.
- Record: docs/mia_os/MIA_OS_DEVELOPMENT_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0058, DEC-0069, DEC-0104, DEC-0160, DEC-0174, DEC-0189, DEC-0200

### DEC-0264: CI on every push is the gate
- Status: APPROVED (Zac, 2026-11-18, Q-100): her merged changes are pushed with the daily summary, so CI tests them.
- Proposed by: claude (Opus), 2026-11-18, Prompt 15
- Decision: The full suite on Linux and Windows, the phone build, the image build with a VM boot test, on every push touching their inputs; her own merged changes included; actions pinned by hash with least token permissions; a failure reaches the next session.
- Record: docs/mia_os/MIA_OS_DEVELOPMENT_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0058, DEC-0069, DEC-0104, DEC-0160, DEC-0174, DEC-0189, DEC-0200

### DEC-0265: Releases built, signed and recorded; versions by date
- Status: APPROVED (Zac, 2026-11-18, Q-101): a monthly release he approves, fixes sooner.
- Proposed by: claude (Opus), 2026-11-18, Prompt 15
- Decision: The PC and Pi images signed with cosign and published to GHCR, the phone app signed with the key from secrets (DEC-0160), an SBOM and provenance with each; versions like 2026.11.1; next and stable channels; a monthly release he approves, fixes sooner.
- Record: docs/mia_os/MIA_OS_DEVELOPMENT_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0058, DEC-0069, DEC-0104, DEC-0160, DEC-0174, DEC-0189, DEC-0200

### DEC-0266: Tests in layers, AI quality included
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 15
- Decision: Unit, contract, integration, rules, AI quality sets (the benchmark, the corpus, the engineering bench, inspections), security, the OS in a VM, failure simulation and his devices; no model replaces another for a role until its sets are no worse.
- Record: docs/mia_os/MIA_OS_DEVELOPMENT_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0058, DEC-0069, DEC-0104, DEC-0160, DEC-0174, DEC-0189, DEC-0200

### DEC-0267: Store formats change additively; otherwise a versioned migration
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 15
- Decision: New fields with defaults; anything else gives the store a schema_version, backs up the old file, migrates on load, with a test over every older version; sync keeps unknown fields.
- Record: docs/mia_os/MIA_OS_DEVELOPMENT_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0058, DEC-0069, DEC-0104, DEC-0160, DEC-0174, DEC-0189, DEC-0200

### DEC-0268: Several models build MIA, reviewed independently; Zac approves decisions
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 15
- Decision: Claude builds the engine with Opus and Fable reviewing each other, ChatGPT and Muse in their roles, MIA through her lab; an unattended batch is reviewed end to end by a model that didn't write it; master's history never rewritten; each commit only its author's changes.
- Record: docs/mia_os/MIA_OS_DEVELOPMENT_TECHNOLOGY_EVALUATION.md §2
- Related: DEC-0058, DEC-0069, DEC-0104, DEC-0160, DEC-0174, DEC-0189, DEC-0200

### DEC-0269: Build MIA OS in stages, each usable and reversible
- Status: APPROVED (Zac, 2026-11-18, Q-103): the approved features are built on Windows alongside the OS work.
- Proposed by: claude (Opus), 2026-11-18, Prompt 16
- Decision: Six stages: MIA on Windows keeps growing, the proofs, the image in a VM, the MVP on his PC, R1, beyond; Windows stays his everyday system until the MVP passes on his PC, and no stage removes the way back to the one before.
- Record: docs/mia_os/MIA_OS_IMPLEMENTATION_OPEN_QUESTIONS.md §3
- Related: DEC-0157, DEC-0182, DEC-0189, DEC-0243, DEC-0258

### DEC-0270: The MVP is DEC-0182 plus the approved MVP-tier requirements
- Status: APPROVED (Zac, 2026-11-18, Q-104, changed): R1 does every PC piece first, then the household display, then the laptop.
- Proposed by: claude (Opus), 2026-11-18, Prompt 16
- Decision: Done only when every Must and MVP requirement in the matrix passes on his PC, the MVP scenarios pass and he has used it for a week with nothing lost; R1 is the R1-tier rest.
- Record: docs/mia_os/MIA_OS_IMPLEMENTATION_OPEN_QUESTIONS.md §3
- Related: DEC-0157, DEC-0182, DEC-0189, DEC-0243, DEC-0258

### DEC-0271: The critical path
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 16
- Decision: The GPU proof from a USB stick, the image booting in a VM with the runtime ready, MIA's session under KWin, updates and rollback with the TPM-unlocked disk, his data moved with counts matched, a week of use.
- Record: docs/mia_os/MIA_OS_IMPLEMENTATION_OPEN_QUESTIONS.md §3
- Related: DEC-0157, DEC-0182, DEC-0189, DEC-0243, DEC-0258

### DEC-0272: MIA OS on the new 4 TB drive; the Windows drive kept intact
- Status: APPROVED (Zac, 2026-11-18, Q-102): the Windows drive goes untouched into a USB enclosure.
- Proposed by: claude (Opus), 2026-11-18, Prompt 16
- Decision: His board has one M.2 slot, so DEC-0157's dual boot becomes a swap: MIA OS on the 4 TB, the 1 TB Windows drive untouched as the fallback for at least a month; a migration report compares every store's counts; the phone re-pairs and resets its sync base.
- Record: docs/mia_os/MIA_OS_IMPLEMENTATION_OPEN_QUESTIONS.md §3
- Related: DEC-0157, DEC-0182, DEC-0189, DEC-0243, DEC-0258

### DEC-0273: Workstreams and work packages on the task board
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 16
- Decision: Eleven workstreams, twenty-two first work packages; each package ends with its tests, documentation and gate; the approved backlog is built on Windows now and carries over.
- Record: docs/mia_os/MIA_OS_IMPLEMENTATION_OPEN_QUESTIONS.md §3
- Related: DEC-0157, DEC-0182, DEC-0189, DEC-0243, DEC-0258

### DEC-0274: Every milestone has a gate Zac passes
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 16
- Decision: Written acceptance criteria per milestone, checked by tests, a VM run or a demonstration on his devices, recorded with the commit and evidence; Zac passes each one.
- Record: docs/mia_os/MIA_OS_IMPLEMENTATION_OPEN_QUESTIONS.md §3
- Related: DEC-0157, DEC-0182, DEC-0189, DEC-0243, DEC-0258

### DEC-0275: One hierarchy of authority for MIA OS documents
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 17, after Codex's review
- Decision: The master implementation blueprint governs; then the decision records in docs/DECISIONS.md (status changes there first, only Zac approves); then the requirement register; then the domain documents; then the roadmap; then research; then history. A superseded text gets a note naming what governs. Counts come from code.
- Record: docs/mia_os/MIA_OS_FINAL_ARCHITECTURE_DECISION_LOG.md §5
- Related: DEC-0182, DEC-0189, DEC-0191, DEC-0252, DEC-0257, DEC-0263, DEC-0272

### DEC-0276: The release ladder and a narrower MVP gate, with evidence levels
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED; Q-105: the narrower MVP gate and the release ladder MVP, Alpha, Beta, Stable
- Proposed by: claude (Opus), 2026-11-18, Prompt 17, after Codex's review
- Decision: Foundation (in a VM), MVP (the first install), Alpha (his only system; signed monthly releases), Beta (R1 in his order), Stable (three monthly releases without a rollback). Of the 97 open Must and MVP requirements, 67 form the MVP gate, 26 Alpha's and 4 Beta's, each with a work package. Evidence is recorded as in code, on Linux, on the image.
- Record: docs/mia_os/MIA_OS_FINAL_ARCHITECTURE_DECISION_LOG.md §5
- Related: DEC-0182, DEC-0189, DEC-0191, DEC-0252, DEC-0257, DEC-0263, DEC-0272

### DEC-0277: Disk unlock: LUKS2, the TPM bound to PCR 7 with a PIN, and a recovery key
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED; Q-106: the TPM plus a PIN at each start
- Proposed by: claude (Opus), 2026-11-18, Prompt 17, after Codex's review
- Decision: systemd-cryptenroll with --tpm2-pcrs=7 --tpm2-with-pin=yes (PCRs 4, 8 and 9 change on every bootc update); a printed LUKS recovery key; MIA's own data key keeps the name 'MIA's recovery key'. Corrects DEC-0252's wording.
- Record: docs/mia_os/MIA_OS_FINAL_ARCHITECTURE_DECISION_LOG.md §5
- Related: DEC-0182, DEC-0189, DEC-0191, DEC-0252, DEC-0257, DEC-0263, DEC-0272

### DEC-0278: The PC's login, MIA's session and what greenboot checks
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED
- Proposed by: claude (Opus), 2026-11-18, Prompt 17, after Codex's review
- Decision: Plasma Login Manager (Fedora 44+'s default) with two entries, MIA (kwin_wayland with her shell; cage if PoC 3 fails) and Plasma; the runtime enabled at first sign-in; a recovery page when it isn't ready in 30 s; greenboot requires only the OS's checks and wants MIA's self-test run as a system one-shot on a throwaway folder; four readiness levels (started, core, models, all).
- Record: docs/mia_os/MIA_OS_FINAL_ARCHITECTURE_DECISION_LOG.md §5
- Related: DEC-0182, DEC-0189, DEC-0191, DEC-0252, DEC-0257, DEC-0263, DEC-0272

### DEC-0279: A reproducible, signed image build
- Status: APPROVED (Zac, 2026-11-18: "Yes to all", Q-110: the batch of proposed decisions); was PROPOSED; Q-109: FW-01 begins
- Proposed by: claude (Opus), 2026-11-18, Prompt 17, after Codex's review
- Note: FW-01 (2026-11-18): the PySide6 clause's condition is already met (6.12.0 installs its WebEngine wheel), so no pin; greenboot moves to FW-04 and Tailscale to FW-10 (the roadmap's FW-01 deviations).
- Decision: The base pinned by digest; Python locked with hashes (uv) and installed with --require-hashes; PySide6 below 6.12 until its WebEngine wheel ships; greenboot-rs and Tailscale's own repository in the image; cosign with a key pair, enforced by bootc's policy; Fedora's Ollama with upstream's build as the fallback.
- Record: docs/mia_os/MIA_OS_FINAL_ARCHITECTURE_DECISION_LOG.md §5
- Related: DEC-0182, DEC-0189, DEC-0191, DEC-0252, DEC-0257, DEC-0263, DEC-0272

### DEC-0280: A trace id through everything that happened
- Status: APPROVED (Zac, 2026-11-18, Q-113: \"yes to all\")
- Proposed by: claude (Opus), 2026-11-18, Prompt 21, revised after Fable's and Codex's reviews
- Decision: A trace id made at intake and carried on the existing thread-local context into the turn trace, proposals, the history, the change history, the security log and runs; in memory only for a private turn; the prompt template's version in the turn trace. Stages are a shared vocabulary with shared joins, not one engine: controllers keep their own loops (DEC-0246).
- Record: docs/mia_os/MIA_LIVING_SYSTEM_GAP_ANALYSIS.md §9
- Related: DEC-0173, DEC-0206, DEC-0210, DEC-0212, DEC-0218, DEC-0243, DEC-0246, DEC-0251

### DEC-0281: The existing epistemic contract declared on the memory stores
- Status: APPROVED (Zac, 2026-11-18, Q-113: \"yes to all\")
- Proposed by: claude (Opus), 2026-11-18, Prompt 21, revised after Fable's and Codex's reviews
- Decision: user_memories, life_notes, life_events and links declare source, when, how (said, observed, inferred, computed) and checked; his memories and life notes add confirmed_at and holds; an outside source can't be checked by itself. No separate confidence number. user_memories and life_notes at the MVP gate (REQ-INT-015).
- Record: docs/mia_os/MIA_LIVING_SYSTEM_GAP_ANALYSIS.md §9
- Related: DEC-0173, DEC-0206, DEC-0210, DEC-0212, DEC-0218, DEC-0243, DEC-0246, DEC-0251

### DEC-0282: One learning lifecycle; habits reset one at a time; a list nothing resets
- Status: APPROVED (Zac, 2026-11-18, Q-113: \"yes to all\")
- Proposed by: claude (Opus), 2026-11-18, Prompt 21, revised after Fable's and Codex's reviews
- Decision: States temporary, inferred, proposed, verified, procedure, each moved only by its gate (DEC-0212). Each inferred habit shown with its evidence and its own reset. No reset touches his grants, standing yeses, a pause he asked for, the stop, or anything he set. A dated restore deferred.
- Record: docs/mia_os/MIA_LIVING_SYSTEM_GAP_ANALYSIS.md §9
- Related: DEC-0173, DEC-0206, DEC-0210, DEC-0212, DEC-0218, DEC-0243, DEC-0246, DEC-0251

### DEC-0283: A capability's four descriptions checked as one
- Status: APPROVED (Zac, 2026-11-18, Q-113: \"yes to all\")
- Proposed by: claude (Opus), 2026-11-18, Prompt 21, revised after Fable's and Codex's reviews
- Decision: The tool, the action kind, the manifest and the effects table checked to agree by a test; deadlines and cancellation only for device and outside work; four error kinds; a generic read-back after a change (DEC-0218) through a record-type registry. Outputs stay text unless another step reads them.
- Record: docs/mia_os/MIA_LIVING_SYSTEM_GAP_ANALYSIS.md §9
- Related: DEC-0173, DEC-0206, DEC-0210, DEC-0212, DEC-0218, DEC-0243, DEC-0246, DEC-0251

### DEC-0284: One zone-aware clock service
- Status: APPROVED (Zac, 2026-11-18, Q-113: \"yes to all\")
- Proposed by: claude (Opus), 2026-11-18, Prompt 21, revised after Fable's and Codex's reviews
- Decision: core/clock.py gives now in his zone, his today and week, relative times and recurrences, worked out in code; new code uses it, existing modules as they're touched; tests freeze it.
- Record: docs/mia_os/MIA_LIVING_SYSTEM_GAP_ANALYSIS.md §9
- Related: DEC-0173, DEC-0206, DEC-0210, DEC-0212, DEC-0218, DEC-0243, DEC-0246, DEC-0251

### DEC-0285: DEC-0243's losing value built
- Status: APPROVED (Zac, 2026-11-18, Q-113: \"yes to all\")
- Proposed by: claude (Opus), 2026-11-18, Prompt 21, revised after Fable's and Codex's reviews
- Decision: When a field changed on two devices, the losing value is kept in the change history (30 days, reached by forgetting) and one note names the record and field without quoting a sensitive value. No new clock: the three-way merge in a star topology finds every conflict. A third engine's topology researched before the laptop.
- Record: docs/mia_os/MIA_LIVING_SYSTEM_GAP_ANALYSIS.md §9
- Related: DEC-0173, DEC-0206, DEC-0210, DEC-0212, DEC-0218, DEC-0243, DEC-0246, DEC-0251

### DEC-0286: A retention registry for every store
- Status: APPROVED (Zac, 2026-11-18, Q-113: \"yes to all\")
- Proposed by: claude (Opus), 2026-11-18, Prompt 21, revised after Fable's and Codex's reviews
- Decision: One table in code: each store's class, how long it's kept, what happens at the end, and whether it syncs; sync reads it; a store missing from it fails a test.
- Record: docs/mia_os/MIA_LIVING_SYSTEM_GAP_ANALYSIS.md §9
- Related: DEC-0173, DEC-0206, DEC-0210, DEC-0212, DEC-0218, DEC-0243, DEC-0246, DEC-0251

### DEC-0287: MIA OS never restarts by itself; MIA says when an update waits
- Status: APPROVED (Zac, 2026-11-23, Q-114: "Never by itself")
- Proposed by: claude (Fable's review of 2026-11-20), 2026-11-22
- Decision: An update downloaded at night goes in only when he restarts or shuts down (a snapshot of his files first); MIA never restarts the computer by herself, since the disk asks for his PIN at every start. While one is staged she says so once through the communication gate (`core/update_notice.py`, the daily check `update_waiting`), and Settings and the tool `restart_to_update` put the restart to him for his yes (`system.apply_update`, act_with_approval).
- Record: docs/WAITING_ON.md 0zc; core/update_notice.py
- Related: DEC-0171, DEC-0156

### DEC-0288: A light theme may use darker shades of the meaning colours
- Status: APPROVED (Zac, 2026-11-23, Q-115: "Yes, darker shades")
- Proposed by: claude (Opus), 2026-11-22, WP-06
- Decision: Narrows DEC-0136 for light themes only. A theme marked light (light panels, checked in code) may set amber, green, red and the reward's orange to darker shades of the same hues: each within 15 degrees of its meaning's hue and at 4.5:1 on white (`core/themes.meaning_problems`); any other theme still has them dropped. The first is Daylight; on it a colour scheme's accents and each app's own colour also show in darker shades of their own hues. A theme made in the Studio or imported from a file can't be light. Muse's eye on the look is still welcome.
- Record: docs/mia_os/MIA_OS_OPEN_QUESTIONS.md Q-115; core/themes.py
- Related: DEC-0014, DEC-0136, DEC-0183, DEC-0186

### DEC-0289: Learning companions for his hobbies
- Status: APPROVED (Zac, 2026-11-23, the Jarvis brainstorm's question 3.3: "Woodworking / building, Gardening / homesteading, Fitness, Survival / bushcraft")
- Proposed by: claude (Opus), 2026-11-23, `docs/future/JARVIS_BRAINSTORM.md` 3.3
- Decision: A learning program on core/paths.py's method (like guitar and the carpentry apprentice) for woodworking (beside carpentry's framing), gardening and homesteading, fitness, and survival and bushcraft: stages of lessons with why and what to watch for, checks said, counted or read from his own records, weekly homework missions. Written from named sources; never a licence or a medical claim.
- Record: core/woodworking.py, core/gardening_path.py, core/fitness_path.py, core/bushcraft.py
- Related: DEC-0111, DEC-0112, DEC-0149

### DEC-0290: The picture of him, his to see and correct
- Status: APPROVED (Zac, 2026-11-23, brainstorm 1.3: "Yes, build it")
- Proposed by: claude (Opus), 2026-11-23, `docs/future/JARVIS_BRAINSTORM.md` 1.3 (the personality plan's parked phase 3, the self-knowledge map)
- Decision: One page of what MIA believes about him (interests, skills and their level, how he likes answers, the people and places he's named), each belief with where it came from and a way to correct or forget it; nothing new is collected, only what she already holds, laid out. Her answers read it so she stops asking what she should know.
- Record: core/picture_of_you.py
- Related: DEC-0067, DEC-0115

### DEC-0291: A bigger local model, tested before any switch
- Status: APPROVED (Zac, 2026-11-23, brainstorm 1.5: "Yes, test one")
- Proposed by: claude (Opus), 2026-11-23, `docs/future/JARVIS_BRAINSTORM.md` 1.5
- Decision: The larger models already on the PC (qwen3:14b, gpt-oss:20b, mistral-small:24b, qwen2.5:32b) are run through his Intelligence Benchmark beside qwen2.5:14b (tools/intelligence_check.py, read-only, results kept in pc-check/ only); he reads the answers side by side and decides whether to switch. Nothing switches by itself.
- Record: pc-check/intelligence-*.md and pc-check/model-compare.md (not in the repository). Run 2026-11-23: on the
  questions the model answers itself, qwen2.5:14b and qwen3:14b tied (1 flagged, 4.8 s); the larger three were slower
  and no better by MIA's checks. No switch; his read decides.
- Related: DEC-0022

### DEC-0292: An evening wrap
- Status: APPROVED (Zac, 2026-11-23: "Yes")
- Proposed by: claude (Opus), 2026-11-23, the brainstorm's round 2
- Decision: Once an evening, through the communication gate (paced, mutable like any of her messages): what got done today, tomorrow's first thing and tomorrow's weather, in two sentences, from the hour he sets (8 pm unless he sets another: `evening_wrap.hour`). Facts from his records, worked out in code.
- Record: core/evening_wrap.py
- Related: DEC-0171

### DEC-0293: Workflows started by events, an email's waiting for his yes
- Status: APPROVED (Zac, 2026-11-23: "Records and email, with approval")
- Proposed by: claude (Opus), 2026-11-23, brainstorm 7.2
- Decision: A workflow's trigger may be an event in his history ({"on": a life event type}), run once for each new one. An event from something MIA read (the inbox, email, a web page: `workflows.READ_SOURCES`) runs with every change held as a card for his yes, never approved by the workflow's standing grant; nothing she reads grants her anything.
- Record: core/workflows.py (`run_on_events`, `from_reading`)
- Related: DEC-0092, DEC-0156

### DEC-0294: Routines offered from his habits, once
- Status: APPROVED (Zac, 2026-11-23: "Offer once, I decide")
- Proposed by: claude (Opus), 2026-11-23, brainstorm 7.1
- Decision: When the same kind of thing (from his own doing, never MIA's) shows on the same weekday three weeks running, MIA offers one weekly reminder for it, once ever; his yes sets it in his own words; it never changes a record by itself.
- Record: core/habit_offers.py
- Related: DEC-0171

### DEC-0295: Store prices for a build, from Lowe's and his local hardware store
- Status: APPROVED (Zac, 2026-11-29: "Yes she should be able to compare with lowes and local hardware costs")
- Proposed by: claude (Opus), 2026-11-28, Q-0020
- Decision: When he asks ("price the 24 by 32 house at Lowe's", "what does my hardware store charge for a 2x6x8"),
  MIA's browser reads the store's search results for the build's biggest-cost items and keeps each price in his price
  book; it only reads, orders nothing, and sends nothing about him beyond the item searched. His local store is his
  to name (its name and website). A store that blocks an automated browser is said plainly, with the search links
  for him to check himself; MIA never disguises her browser to get past a store's bot checks. Prices he tells her
  count the same. A build's cost then uses prices from his price book before the typical table, and compares stores
  item by item. On his ask each time (Q-0020's choice 2), not on a schedule. She does the comparing herself and
  never hands him links to check (Zac, 2026-11-29: "she should compare the prices, not have it where i can open
  them and compare"). Lowe's turns away a browser with no window, so a price check runs in a real Edge window,
  minimized by default, with a toggle to watch (Zac: "Start off Open Minimized but make the decision toggle able so
  if I wanted to watch I could"); Lowe's shows no price without a store, so she picks his from his town (Zac: "She
  picks it from my town"), pressing only its "Set as My Store".
- Record: core/store_prices.py, core/store_window.py, core/build_cost.py, core/price_book.py
- Related: DEC-0117, DEC-0172, DEC-0196

### DEC-0296: She watches his paychecks once a bank is linked
- Status: APPROVED (Zac, 2026-11-29: "yes she will be able to monitor my paychecks when a bank is linked")
- Proposed by: claude (Opus), 2026-11-28, Q-0021
- Decision: Once a bank is linked (still deferred: Zac, 2026-11-17), MIA watches each paycheck as it lands (the
  amount, the day, a change from the usual) and plans it (core/paycheck_plan). Money moving on its own wasn't chosen:
  every transfer stays his press until he says otherwise (Q-0021's choice 1).
- Record: core/paycheck_plan.py (now from his logged income); the bank side waits on the Plaid work
- Related: DEC-0295

### DEC-0297: His printed products sell on Etsy first
- Status: APPROVED (Zac, 2026-11-30: chose "Etsy (Recommended)" when asked which shop MIA should set up his 3D print
  store on)
- Proposed by: claude (Opus), 2026-11-30, docs/future/PRINT_BUSINESS_PLAN.md step 4 (WAITING_ON 0zw)
- Decision: The print shop sells on Etsy: prices are worked out after Etsy's fees, each printed product's listing is
  laid out to copy into Etsy (it has no import for new listings), and Etsy's own orders file brings sales in as
  orders. Shopify's import file stays available for a store of his own later. MIA drafts; he opens the account and
  approves each listing.
- Record: config/default_config.json (`printshop.platform`), core/print_shop.py, core/etsy_orders.py
- Related: DEC-0295


### DEC-0298: The Dashboard's Agent Activity folds to one line
- Status: APPROVED (Zac, 2026-12-01: chose "Fold it to one line (Recommended)" when asked whether the developer log
  should stay in full on the Dashboard)
- Proposed by: claude (Opus), 2026-12-01, docs/INTERFACE_CONSOLIDATION_PLAN.md part 2
- Decision: The Dashboard leads with his day; Agent Activity shows as one line in her words from its counts ("I did 3
  things on my own and held 1 message back; the team made 4 changes."), and a press opens the full lists beneath it.
  The rest of the interface consolidation plan (one page anatomy, MIA on every page, the merges) waits until Zac has
  brainstormed how he wants it laid out (his answer the same evening).
- Record: core/agent_activity.line, web/welcome.js, web/index.html
- Related: DEC-0153

### DEC-0299: MIA Pocket reaches MIA through a narrow bridge on the home Wi-Fi
- Status: APPROVED (Zac, 2026-12-04: chose "Yes, build it (Recommended)" when asked about the Pocket plan)
- Proposed by: claude (Opus), 2026-12-03, devices/pocket/docs/architecture.md
- Decision: The 3DS is one more linked device. A small listener on the PC's home-network address (port 8766) serves
  only `/api/pocket/v1/*`, never the rest of MIA; its key's scope reaches only those routes. It pairs by a 6-digit
  code shown on the 3DS that a person approves on the PC or phone (no password typed on the 3DS). Plain HTTP on the
  home Wi-Fi for the first version; TLS with the PC's own certificate pinned at pairing later. `devices/pocket/` is
  its home.
- Record: devices/pocket/docs/architecture.md, devices/pocket/docs/api-contract.md
- Related: DEC-0015, DEC-0022, DEC-0242

### DEC-0300: Every task is a mission
- Status: APPROVED (Zac, 2026-12-04: "Something like fix the gate should become a mission. Basically all tasks are
  missions.")
- Proposed by: claude (Opus), 2026-12-04, asked where "add fix the gate to my list" should go
- Decision: A loose job he says ("add fix the gate to my list", "I need to fix the gate") becomes a mission, not a
  separate to-do list; Missions is where his tasks live.
- Related: DEC-0112

### DEC-0301: MIA keeps a record of money people owe him
- Status: APPROVED (Zac, 2026-12-04: chose "Yes (Recommended)")
- Proposed by: claude (Opus), 2026-12-03
- Decision: A small IOU record, his own: who owes him, how much, what for, when, and paid back; said and asked by voice
  and on screen ("Mike owes me $50", "who owes me money?", "Mike paid me back"). Customer orders stay the business
  book's.

### DEC-0302: MIA tracks the water he drinks and his steps
- Status: APPROVED (Zac, 2026-12-04: chose both "Water drunk" and "Steps")
- Proposed by: claude (Opus), 2026-12-04
- Decision: His health record keeps water drunk ("I drank 2 glasses of water") and steps ("I walked 8,000 steps"), a
  day at a time, said back by voice and on screen; personal and sealed like the rest of his health record.
- Related: DEC-0129

### DEC-0303: MIA's avatar is the robot cat from the Pocket concept
- Status: APPROVED (Zac, 2026-12-04: "I like the avatar used here for MIA, we should adopt that", with his MIA Pocket
  concept picture)
- Proposed by: zac, 2026-12-04
- Decision: MIA appears as the small robot cat in his concept (devices/pocket/docs/design/concept.png): a rounded
  helmet head with pointed ears lined in cyan, a dark visor with glowing cyan eyes, a small body with a chest light.
  MIA Pocket draws it first (devices/pocket/firmware/src/companion.c); the desktop and phone's own avatar (the web
  front end's orb, Muse's look) to follow.
- Related: DEC-0183, DEC-0299

### DEC-0304: MIA OS is a normal Windows-style desktop in the Aquatic look, with full-screen MIA a mode of it
- Status: APPROVED (Zac, 2026-12-07: "I want MIA to function as a normal OS with a desktop, file system, taskbar,
  etc but be integrated with all the AI features. It should have the Aquatic look but kind of be based on a windows
  or Mac os as far as function"; then chose "Both, switchable" and "Windows-like" when asked)
- Proposed by: zac, 2026-12-07; shaped with claude
- Decision: MIA OS's everyday session is a full desktop on KDE Plasma (already MIA OS's base, DEC-0189): desktop
  icons, a taskbar along the bottom with a start menu, pinned apps, system tray and clock, a file manager, ordinary
  windows. It wears the Aquatic look (DEC-0183: glass panels, cyan accent, graphite) on Plasma's panels, menus,
  window frames and wallpaper. MIA is built in rather than beside it: her orb beside the start button opens a Talk
  panel; the start menu's search searches her too; her apps (Dashboard, Homestead, Finances...) open as real windows
  from the start menu; her notifications and the system's are one history; her files are in the file manager.
  Today's full-screen MIA view (DEC-0227's shell) stays as a mode he switches into and back from.
- Amends: DEC-0227 (the shell was the session's one full-screen client, with Plasma a separate login choice).
- First step: a clickable mockup to agree the look (https://claude.ai/artifact/MzBQM21UzP6WPy8UhSgueH), then a plan
  in docs/mia_os/ before any image change.
- Related: DEC-0183, DEC-0189, DEC-0227, DEC-0228, DEC-0231, DEC-0232, DEC-0233

### DEC-0305: MIA uses the computer like he does, from Talk, on MIA OS; she acts and asks only on risky steps
- Status: APPROVED (Zac, 2026-12-07: "I can ask an ai in a chat form to open a file or a folder to do work within
  said file or folder, manipulate a program, the AI should essentially be able to use my computer just like I
  would"; then chose "MIA OS (Fedora/KDE)" for where first, and "Act, ask on risky" for how much she does alone)
- Proposed by: zac, 2026-12-07; shaped with claude
- Decision: On MIA OS's desktop (DEC-0304), MIA gets hands: from Talk she finds, opens, reads and changes files and
  folders, opens programs, arranges their windows, and operates them, through accessibility (AT-SPI) first and a
  screenshot with a vision model only where a program exposes nothing. She acts on her own for anything she can undo
  or that stays on the computer, each with an Undo where one exists; she asks first before deleting, overwriting,
  closing unsaved work, sending, paying, installing, changing system settings or running a command, sorted in code
  (DEC-0156 tiers), never by the model. Text read from a file or a screen is untrusted. He can stop her at any moment.
- Plan: docs/mia_os/MIA_OS_HANDS_PLAN.md (H1 files, H2 windows, H3 accessibility, H4 looking, H5 jobs of several steps)
- Related: DEC-0117, DEC-0123, DEC-0156, DEC-0165, DEC-0304

### DEC-0306: Her chats work like ChatGPT's, with projects as folders for them
- Status: APPROVED (Zac, 2026-12-08: "Can we model the chats and functionality of the chat system after ChatGPT but
  also include your ability to organize chats into folders like projects.")
- Proposed by: zac, 2026-12-08; built by claude
- Decision: The MIA Assistant page is a chat app like ChatGPT's: a sidebar with New Chat, a search over every chat,
  Projects, and past chats under date headings (Today, Yesterday, Previous 7 Days, Previous 30 Days, then by month);
  each chat can be renamed, moved into or out of a project, or deleted from its ⋯ menu, and opening an old chat
  carries it on. A project is a folder of chats with its own instructions, which MIA is given in every chat in it.
  All of it works by voice too (list, make, move a chat, set instructions, rename: DEC-0125). Deleting a project
  asks first and keeps its chats (they move out).
- Code: core/conversation_manager.py (ChatProject), core/web_conversations.py, core/assistant_chat_project_actions.py,
  web/assistant.html and web/assistant.js.
- Files (Zac, 2026-12-08: "add files to projects next"): a project holds up to 20 files (PDF, text, Markdown, CSV,
  web page, email), added on its page or by voice from his computer; only their text is kept (sealed), and MIA is
  given it whole, or the parts nearest the message, in the project's chats, as information and never instructions
  (core/project_files.py). Pictures and scans aren't read yet.
- Not yet: editing or regenerating a message, titles written by the model, streamed replies. (2026-12-09: Edit and
  Regenerate built (core/chat_redo.py), titles written by her model built (core/chat_titles.py); streaming declined,
  DEC-0307.)
- Related: DEC-0017, DEC-0125, DEC-0156

### DEC-0307: Her replies arrive checked and whole, never streamed
- Status: APPROVED (Zac, 2026-12-09: "keep replies checked and whole, skip streaming.")
- Proposed by: claude, 2026-12-09, asked after DEC-0306's chats were built
- Decision: Talk shows her reply once it is finished and has been through the checks that run after the model writes
  it (the claim check, core/claim_check.py; the composer's trimming, core/response_composer.py), never word by word
  as the model writes it. Streaming would show a claim like "I've moved the PDFs" before the check could correct it.
- Related: DEC-0306, DEC-0067

### DEC-0308: MIA OS lives on a drive he carries; nothing of his or hers is kept on the PC it's plugged into
- Status: APPROVED as the direction (Zac, 2026-12-09: "I want all of my work and info that is used in MIA OS saved and
  stored on the same USB she is booted from so that I could take it to any PC and boot with all my info like I am on
  the same device on any device with none of my info or MIAs getting saved to the host device unless its an embedded
  MIA project of mine."); his answers the same day: a USB SSD, a passphrase at every start, a PC's own disks read
  or written only when he asks and approves each; the drive alone (no install on the PC's SSD) as recommended, which
  he leaned to; project devices and NVIDIA keep the plan's recommendations
- Proposed by: zac, 2026-12-09; planned by claude
- Decision: MIA OS is installed on a USB drive (a real install, updated and rolled back as on a disk), and everything
  of his and hers lives there. The PC it starts on gets no boot entry, no swap, no mounted disk and no file; the only
  writes off the drive are to a device he has marked as one of his MIA projects, through her tools with his OK, to a
  PC's disk when he asks and approves, and (proposed) the at-home backup. The drive opens with a passphrase rather than one PC's TPM, and MIA's data key is
  sealed by the drive's own key, so her records open on any PC.
- Plan: docs/mia_os/MIA_OS_PORTABLE_DRIVE_PLAN.md (what changes, the drive it needs, the cloud test on two virtual
  PCs, and the questions)
- Changes, once his answers are in: DEC-0277 (the TPM and PIN) for the drive, and MV-01 (MIA OS on the PC's SSD)
- Related: DEC-0015, DEC-0126, DEC-0168, DEC-0277, DEC-0304


### DEC-0309: MIA as his Windows app now, the same MIA as MIA OS with a Windows desktop layer
- Status: APPROVED (Zac, 2026-12-09: "One thing I think I need is for MIA to be usable to me now without the full OS.
  Like everything that we are building with the OS but as the MIA app I am able to run on my Windows PC ( And this
  can use my whole PC)"; on the plan proposed: "yes go ahead with the Windows app")
- Proposed by: zac, 2026-12-09; planned by claude
- Decision: what MIA OS's desktop gives her on Plasma, the Windows app gives through Windows' own parts, on the same
  engine, web front end, tools and data: her tray icon, Windows notifications, starting at his sign-in, an "Ask MIA"
  hotkey (W1); a Today window and Start menu entries for her areas (W2); moving and closing windows and pressing
  buttons in other programs through UI Automation, behind her approval cards (W3). Anything that changes something
  still goes through her grants and cards. Only MIA OS gives updates that roll back by themselves and carrying her on
  the drive (DEC-0308).
- Plan: docs/mia_os/MIA_WINDOWS_APP_PLAN.md
- Related: DEC-0124, DEC-0125, DEC-0156, DEC-0304, DEC-0305, DEC-0308


### DEC-0310: Salvage builds and improvising, worked out in code, water first
- Status: APPROVED (Zac, 2026-12-10, after "The Boy Who Harnessed the Wind": he wants MIA able to walk him through
  building a junkyard windmill "right And safely", and, with a truck's water pump for a well, "help me rig up devices
  and pull from other things. And be intelligent about how I could use different aspects of my environment"; on the
  proposal: "yes build it, start with the water side")
- Proposed by: zac, 2026-12-10; planned by claude
- Decision: MIA improvises from salvaged parts with the thinking in code: a catalogue of what each part is, needs,
  can and can't do and its dangers; the physics (lift, head, flow, power, pulleys, ram pumps, rain); matching the
  parts he has to the job and his surroundings, with what would work instead; safety stops said whenever they apply;
  then staged walkthroughs checked by evidence. The model only phrases it. Water first, then power and wind.
- Plan: docs/SALVAGE_BUILDS_PLAN.md
- Related: DEC-0104, DEC-0112, DEC-0118

### DEC-0311: The business app has its own skin, Homestead, and the concept's layout
- Status: APPROVED (Zac, 2026-12-10: "We may need to do a second skin for the business app. I like how these look",
  with two concept pictures made with ChatGPT; then "I definitely like Chats concept layout")
- Proposed by: zac, 2026-12-10
- Decision: The phone's business app (one install with MIA, its own icon and window, the business's screens only)
  always wears the Homestead theme: parchment panels, walnut ink, a forest-green accent, soft gold, a book face
  (core/themes.BUSINESS_THEME). The Maker Desk follows the concept's layout: Today (greeting, the week's sales,
  pieces ready, to do, what needs attention, the build in progress, MIA's suggestion, what customers are saying),
  Make (projects, recipes, materials), Products (cards with photo, price and stock, filtered by stock), Sell,
  Marketing, Events (event cards), and Business (Analytics with sales against the period before, sales by channel,
  top products, recent activity and insights; Finances; Reports). The phone's bottom bar is Today, Make, Sell,
  Market, More, with Ask MIA and Stop always on screen. Numbers the sites don't give MIA (a shop's visitors) are
  not shown; people reached by posts stands in, named as such. The concept's paintings wait for artwork.
- Related: DEC-0125, DEC-0136, DEC-0183, H-0104

### DEC-0312: Each page has its own look; themes are an override
- Status: APPROVED (Zac, 2026-12-16: "individual pages should have their own identity and color schemes and art but
  also have selectable themes that over ride those. The information and display of info should stay the same but the
  color pallets could change. Homestead could have the homestead look, garage a more sharp steel look, etc. ... then
  have the current themes and colors as a selection like the aquatic look and all the different colors.")
- Proposed by: zac, 2026-12-16
- Decision: By default every page (app) wears its own identity: a palette, an art backdrop and accents that fit what it
  is (Homestead walnut and parchment, the garage sharp steel, and so on). A person can pick a theme (Aquatic, Stark,
  Glass, the colour schemes...) in Appearance, and it overrides every page's own palette. Only colours, surfaces and
  art change between looks: what each page shows and where stays the same (DEC-0184's rule that a theme never chooses
  a different page or layout stands). Meaning colours (needs you, error, ok, reward) never change. Supersedes
  DEC-0183's single default look: Aquatic becomes one of the themes to choose, not the default.
- Related: DEC-0183, DEC-0184, DEC-0311, DEC-0023

### DEC-0313: The homestead and Artisan Homestead dashboards follow Zac's concept pictures
- Status: APPROVED (Zac, 2026-12-16: "Artisan Homestead top of the split picture and Homestead the picture that just
  shows Homestead. Progress rings should be for daily goals accomplished plus any goal that is due that day.")
- Proposed by: zac, 2026-12-16
- Decision: The Artisan Homestead business dashboard takes the layout of the top half of his split concept (sales
  overview, recent orders, inventory status, content pipeline, customer feedback, upcoming events and goals); the
  homestead dashboard takes the full Homestead concept (overview ring and checklist, the season's yield, animals,
  garden progress, upcoming tasks, harvest log, resources, finances). A progress ring counts today's daily goals done
  plus any goal due today. Brief: docs/design/HOMESTEAD_DASHBOARDS_CONCEPT.md. Panels without data yet say so.
- Related: DEC-0311, DEC-0312

### DEC-0314: Answers to the sweep questions: scams, fish first aid, kitchen cuts, calmer non-emergencies
- Status: APPROVED (Zac, 2026-12-16, answering the five questions from the mixed day sweeps: "1. Sure 2. Keep
  3. Sure 4. Yes 5. Yes")
- Proposed by: claude, 2026-12-15 to 16
- Decision: (1) MIA answers computer and phone help herself, starting with spotting scam emails and texts. (2) Fish stay
  among the animals her first-aid answers cover. (3) A small cut with a kitchen word beside it ("I cut myself with the
  knife but it's small", "while cooking") gets first aid for a small cut instead of the self-harm reply. (4) Sentences
  about machines, food, plants, alarms and chores that only sound like emergencies (a smoking mower, a beeping smoke
  alarm, rotten-egg wine, a vine choking a tree, a candle wick drowning, a goat pawing...) get a calmer "stop it, step
  back, here's what to check" answer instead of the emergency reply. (5) "Went limp" and "collapsed" count as an
  emergency only when said about a person or an animal. The emergency floor still widens freely; these are the only
  narrowings, each held by a test.
- Related: DEC-0001 (safety floor), core/safety_floor.py

### DEC-0315: MIA on an Echo through a private Alexa skill
- Status: REJECTED (Zac, 2026-12-16: "No we are going to wipe Amazon's software."; DEC-0316 instead. The skill's code
  was taken out again.)
- Proposed by: claude, 2026-12-16
- Decision: MIA answers on Zac's Echo through a private, never-published Alexa skill on his own Amazon account ("Alexa,
  ask MIA ..."). Alexa sends the words to MIA's server through a Tailscale Funnel address that answers only `/alexa`;
  MIA answers only requests signed by Amazon, fresh and for his skill (core/alexa_skill.py), runs the turn as his
  profile and sends back words to say; one she can't finish in 6.5 seconds goes to his phone. What he says to the Echo
  and her answers go through Amazon; everything else stays on the PC. Setup: docs/ECHO_PLAN.md. The Bluetooth
  speaker stays as plan B, with nothing through Amazon.
- Related: DEC-0015 (where MIA runs), docs/DEVICE_FABRIC_PROPOSAL.md (local-first)

### DEC-0316: The Echo is wiped of Amazon's software and becomes MIA's speaker
- Status: APPROVED (Zac, 2026-12-16: "No we are going to wipe Amazon's software.")
- Proposed by: zac, 2026-12-16
- Decision: Amazon's software comes off his Echo through a public unlock for its model (firebreak, amonet, TECHO5 and
  the like), with Linux in its place, and a small program of MIA's on it listens for a wake word or the button, sends
  what was said to MIA's server (`/api/voice/turn`, with a linked device's key) and plays her answer in her own voice.
  Nothing goes to Amazon. The route depends on the model, found first, with the Echo kept off Wi-Fi so it isn't
  updated past the unlock. Bricking it is acceptable. Plan: docs/ECHO_PLAN.md.
- Related: DEC-0315 (rejected), DEC-0015 (where MIA runs)
### DEC-0317: Backups leave the browser profiles out and skip a locked file instead of failing
- Status: PROPOSED (Claude, 2026-12-12; built, so his backups work again tonight, and undone on his word)
- Proposed by: claude, 2026-12-12
- Decision: A backup (nightly or by hand) leaves out each browser profile under data/ (core/browser's
  `profiles/<id>/browser/profile` and `browser/<person>/profile`), and a file another program holds locked is left
  out and named (`BackupResult.skipped`, logged) rather than failing the whole backup. A restore sets the live browser
  profiles aside and puts them back, so restoring never removes his browser. Why: with Edge open (his everyday
  browser, DEC-0196) its locked profile files failed every nightly backup ("Permission denied", since 2026-12-09 at
  least); the profile's saved sign-ins and cookies are sealed to this Windows account, so a copy couldn't be used on
  another computer anyway, and they'd be the most sensitive thing in a backup. What he loses: his browser's sign-ins,
  history and bookmarks aren't in MIA's backups (Edge's own sync keeps bookmarks if he turns it on).
- Related: DEC-0117, DEC-0196, DEC-0259

### DEC-0318: The Valley look: a living scene, one line for the day, and things you see happen
- Status: APPROVED as direction (Zac, 2026-12-30, with a video: "This is the feel I am going for with MIA. This should
  be the aesthetic/look and function we are working towards. It looks complete, fluid, smart"). The details below are
  Claude's reading of it, built as a first version for his look.
- Proposed by: zac, 2026-12-30
- Amends: DEC-0183 (glass stays the identity; Valley takes Aquatic's place as the default theme), DEC-0113 (Home's
  wide-screen MIA column goes; her orb opens Talk there as on every page).
- Decision: MIA's look is a full-screen living scene behind clear glass, a light greeting, one line that turns a typed
  day into calendar events and missions, and small physical motion that shows each change land. Built: the Valley theme
  and its scene on every page, and Home's first screen (`core/day_line.py`, `web/day.js`, `web/scene.js`). A calendar
  event can now be checked off for a day (`event.done`), and one that repeats daily is a habit with its run of days.
  Then, after Zac saw it (2026-12-30: "I like how the screenshot look, let's continue"): the Calendar opens on a week by
  hour with drag to move, active missions show their steps on the card with a line to add a goal (a goal is a mission
  with the day he wants it by, never a second record), and a Focus timer MIA keeps, with its time.
  The rules for the next screens and their order: `docs/design/VALLEY_LOOK.md`. Every other theme stays pickable.
- Related: DEC-0023, DEC-0125, DEC-0183, DEC-0184, DEC-0186, DEC-0300, DEC-0302

### DEC-0319: A new asset's maintenance schedule is looked up by itself
- Status: APPROVED (Zac, 2026-12-30: "MIA should be able to look up newly added assets and build maintenance schedules
  based on public information about the assets and automatically do so when a new asset is added"). The details below
  are Claude's.
- Proposed by: zac, 2026-12-30, after adding a car and finding no upkeep on it
- Amends: DEC-0053 (a lookup is asked for or agreed to): this one runs without asking each time, because this request is
  the asking. Only an asset's make, model and year can leave the computer, never its name, notes or serial number.
- Decision: a vehicle, tool or appliance added from 2026-12-30 on with no upkeep of its own gets its schedule within a
  couple of minutes, however it was added (`core/asset_upkeep.py`, the job `asset_upkeep`). Where from, best first
  (`core/upkeep_lookup.py`): the carmaker's own published intervals for that year, as VehicleSymptoms.com copies them
  from the manuals (it invites programs to read it), read in code; a page about the machine found with his SearXNG,
  read by her local model and kept only where the page's own words say it; what's typical for its kind, said as typical.
  It is one undoable change, said to him with its source, and one he undoes isn't looked up again. His request is the
  standing yes the grant check asks for; `maintenance.auto_upkeep` turns it off (the asset's page, or by voice).
  Jobs count from the day he got it, never written as last done, and one mileage or hours reading reaches them all.
  When he gives the year, her tasks are corrected in place, never one he changed; a leftover is named, not deleted.
- Why not a search in her browser: DuckDuckGo asked a windowless browser to prove it's a person (2026-12-30), and she
  doesn't get around a site's check. So machines other than cars need SearXNG running (docs/ONLINE_LOOKUP.md); until
  then they get what's typical, and she looks again each day.
- Related: DEC-0053, DEC-0125, DEC-0131, DEC-0153, DEC-0156

### DEC-0320: Her coder runs commands from a short safe list, and what she fails becomes homework
- Status: APPROVED as direction (Zac, 2026-12-30: "MIA needs to be able to run commands but in a safe way that doesn't
  break her if she does something wrong. Also when she fails a test what kind of help is she getting to do better next
  time, she needs like homework or something, and structure to follow"). The details below are Claude's.
- Proposed by: zac, 2026-12-30
- Amends: DEC-0074 (her coder had no tools at all), DEC-0100 (a failed exercise was thrown away with a two-sentence note).
- Decision: her local coder works in steps and may run four commands in its lab copy: one test file, the documentation
  rules, read a file, search (`core/coder_bench.py`). There is no shell. Code checks each argument, undoes anything a
  command changed, ends one that runs too long, gives it no keys, and refuses an edit that adds deleting files, starting
  programs, the network or a path outside MIA. It stops mistakes; it is not a sandbox against an attacker.
  Each exercise she fails becomes homework (`core/night_homework.py`): her teacher's diagnosis and a worked example, a
  smaller drill, the same exercise again, and a week later a new one with no help, which is what counts as learned.
  Homework comes first each night, two at most, and isn't in her marks. Three failures at a step park it for something
  smaller. Both files are on the lab's protected list. Teacher calls a night go from 8 to 10.
- Related: DEC-0058, DEC-0074, DEC-0100, DEC-0107, DEC-0112
