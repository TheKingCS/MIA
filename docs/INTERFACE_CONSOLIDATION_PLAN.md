# One intelligence, not a collection of apps: the interface consolidation plan

*Claude, 2026-12-01, from Zac's ask the same evening: "interface consolidation and the overall layout of the screens
and making it all flow together better and look more like a supremely intelligent AI OS and less like a collection
of features and apps." Muse owns the look (DEC-0017, DEC-0183): this plan is the structure and flow, and every
visual change keeps to `web/tokens.css`.*

**Status (Zac's answers, 2026-12-01):** Agent Activity folded to one line (DEC-0298, built). Part 1 "not yet" and
the merges "we will have to come back to this when I can really brainstorm how I want this to be laid out": this
document is input to his brainstorm, not a plan to build (WAITING_ON 0zzA). Nothing in parts 1, 3 and 4 moves until
he says how he wants it.

## 1. What the screens are today (looked at on the live harness's sample data, 2026-12-01)

The structure Zac chose is built: the eight destinations of DEC-0153 in the sidebar, each area's dashboard, the
Nexus for Living Worlds only. What still reads as "a collection of apps":

- **120 pages, 103 entries.** Missions alone lists 12 (The Dungeon, Skills, Character, Reward Shop, Party,
  Achievements, My Homestead, The Chronicle, My Why, My Directions...); Personal Tools 12; Recreation and AI Tools 11.
  The sidebar goes three levels deep, and "Kitchen" appears twice (the subdashboard, then the app inside it).
- **The same job in several places.** Orders and quotes three ways (business, businesses, biz); journal, kept,
  operating, check-in, why and directions; inbox, communications and notifications; memories, vault, places and the
  world map; lab, sensors and power. `docs/ORGANIZATION_REVIEW.md` listed most of these on 2026-11-10.
- **MIA is a corner orb.** Her Talk panel lives on the Dashboard only; on every other page she's a floating orb,
  and the page's "Say" line is a fixed example phrase. What she noticed ("MIA Noticed", core/findings) shows on the
  Dashboard alone. Her own pages are spread over five areas (About, Answers, You, Observations, Connections,
  Communications, Inbox, Changes, Diagnostics).
- **Pages don't know each other.** 60 of 106 page scripts link to no other page: Chickens logs eggs and feed with no
  way to the money they made; Money links nowhere. The connections exist in the engine (core/links.py,
  core/also_touches.py, core/project_ripple) but not on the screens.
- **Every page is hand-built.** 107 repeat the frame's markup by hand, 102 carry the same large blueprint banner,
  and there is no shared "what needs you" or "MIA's read" component: each page invents its own cards.
- **Developer noise where he lives.** The Dashboard's Agent Activity lists night-school loop ids ("T-0064
  answers.benchmark: 31 is above its floor of 0"). A stray "null" printed on the Dashboard and Missions (fixed with
  this plan).

## 2. The principle

Every screen is MIA showing him a part of his life, never an app waiting to be used. Concretely, every page answers
in the same order: **what MIA sees here** (her read, what needs him, what she noticed, with where it came from),
**the work** (the page's own controls), **what it connects to** (the other parts of his life it touches). She is
present and addressable on every page, already knowing which page it is.

## 3. The plan, in four parts

### Part 1: one page anatomy and MIA on every page (no structure changes; ready to build)

1. **A shared page template** in `web/shell.js`: a compact title bar (the big blueprint banner kept for the eight
   destinations and their dashboards only), then `MIAShell.read(area)`, then the page's body, then
   `MIAShell.related(page)`. Pages move onto it one at a time; nothing about their data changes.
2. **MIA's read strip** (`/api/read?page=`): built in core, never the page: what needs him in this area (the hub
   cards' own counts, `core/web_areas`), what she noticed here (`core/findings`, filtered to the area), and one
   suggested next step, each with its source chip. Empty is said plainly ("Nothing needs you here").
3. **Talk on every page, aware of it.** The right-hand rail the Dashboard has, docked and collapsible on the PC,
   the bottom sheet on the phone; its suggestions are this page's (from the answers she can give in code for that
   area, never a fixed phrase), and a question asked from a page carries the page as context.
4. **One box for asking and going.** Search (Ctrl K) and Talk become one bar: typing a place goes there, typing a
   question asks her (DEC-0229's typed results already exist; this joins them in one field).
5. **"Connected" at the foot of each page**, from `core/links.py` and `core/also_touches.py`: Chickens shows what
   the eggs brought in (Money), the feed's cost, the coop's upkeep; Money shows which parts of the homestead earn and
   cost. A fact on one page is a link to the page that owns it.

### Part 2: the Dashboard as her briefing (small; one decision)

Lead with her voice: one composed paragraph of his day (the "Catch me up" text already built), then what needs him,
what she noticed, a homestead pulse (eggs this week, the garden's next job, power and water), a money pulse, then the
week. **Agent Activity folds to one line** ("I did 3 things overnight") opening the full log in AI Tools: Zac asked
for it on the Dashboard (DEC-0153 answers), so it stays there, smaller.

### Part 3: consolidation (each merge waits on Zac)

Fewer, deeper places. Each merged page keeps the old ones as its views (tabs), the old addresses redirect, and no
store, tool or action kind changes (as DEC-0153 promised).

| Merge | Into | Why |
|---|---|---|
| business, businesses, biz | **Businesses**: one card per business, each its own page with orders and quotes | orders and quotes reachable three ways |
| journal, kept, operating, check-in, my why, my directions | **Journal**: today's entry, check-ins, what he keeps, his why and directions as views | one place he writes and reflects |
| inbox, communications, notifications | **Messages**: everything to and from him and MIA, one history (DEC-0232) | three inboxes |
| memories, vault, places, world map | **Places and Memories** | where he's been, in one |
| lab, sensors, power | **Smart Devices** becomes one page with those views | the subdashboard already is the place |
| dungeon, skills, character, reward shop, party, achievements, chronicle | **Character** (skills, achievements, gear, the shop, the party) and **The Chronicle**; Missions keeps Missions, Projects and Upkeep | twelve entries to five |
| about, answers, you, observations, connections, changes, diagnostics | **MIA**: one page that is her (what she is, knows, noticed, changed and how she's running) | her pages are spread over five areas |
| apps | retired as a directory; the one box finds any app | a third full directory beside the sidebar and hubs |

That takes the sidebar from about 103 entries to about 50, nothing removed.

### Part 4: the look of one intelligence (Muse's, proposed to her)

Calm, fewer boxes: one surface per page section instead of a box per number; the orb's state echoed in the read strip
(thinking, noticing, done); motion only when something changes; her words in her voice at the top of each page. Muse's
call, kept to `web/tokens.css` and the glass tiers.

## 4. Order of work

Part 1 first (it changes no structure and needs no decision): the template and the read strip on the eight
destinations and their dashboards, then Talk on every page, then Connected, page by page with a screenshot check of
each (`tools/page_check.py` and the live harness's sample data). Then Part 2 and Part 3 as Zac decides them.

## 5. Questions for Zac

1. Part 1: build it now?
2. Part 3: which merges?
3. The Dashboard: fold Agent Activity to one line?
