# Homestead dashboards: Zac's two concepts (2026-12-16)

What it is: the brief for two dashboards Zac picked from concept images he made, one for running the homestead and
one for the Artisan Homestead business. What it does: says what each concept shows, which engine data already
backs each panel, what's missing, and what is still his call. How: written from his two images. The images aren't in
the repo, because they show his town; he has them. Built 2026-12-16; see Built below.

## What Zac said

> "I have these 2 concept images I like the top part of one for Artisan Homestead and the second image for
> managing the homestead"

The second image is two dashboards stacked: Artisan Homestead on top, Homestead below. The first image is one large
Homestead dashboard. My reading: **the business uses the top half of the second image**, and **the homestead uses
the first image** (the full one), with the bottom half of the second as a lighter take on it. Zac confirms which
homestead layout he means before anything is built (open question 1).

## The look they share

- Dark carved walnut panels with a thin lighter-wood edge, on a warm sunset photo of a small farm (house,
  greenhouse, windmill, garden rows, hens).
- Cream text; headings in a script face ("Homestead Dashboard", "Create · Grow · Share"); sentence-case body.
- Green for progress and "healthy", soft gold for highlights, warm orange for "needs a look", red only for money
  going out.
- Vines and leaves round the corners; a parchment card for the season's totals and short sayings ("A simpler
  life... A fuller life").

This is a darker, richer sibling of the existing **Homestead** theme in `core/themes.py` (parchment and walnut,
light). It fits as a new theme, a dark walnut one, made from the existing tokens: tiers in `web/tokens.css`, no
hard-coded colours, meaning colours unchanged (`docs/design/EXPERIENCES_AND_THEMES.md`). The farm photo would be a
generic one in `web/img/`, never his own place (`docs/design/IMAGE_REQUESTS.md`). Muse owns the look (DEC-0023);
this brief is for whoever builds it.

## Homestead (managing the homestead)

| Panel | Shows | Backed by today |
| --- | --- | --- |
| Header | Weather, date and time, place | The device's weather and region (already on Home) |
| Overview | An overall progress ring and a checklist (garden planted, animals healthy, eggs collected...) | Partly: today's routines and the care checks; the ring has no defined sum yet (question 2) |
| This season's yield | Eggs, produce, meat, honey against a goal | Harvest and egg logs exist; season goals don't |
| Animal management | Each kind, how many, health, what they gave | Animal records and care checks; "what they gave" from the logs |
| Garden progress | A ring, season yield against last year, by vegetables, herbs, berries, fruit | Harvest log; the categories need a mapping |
| Upcoming tasks | Collect eggs, water garden, prune trees, build the coop run... | Calendar, routines and projects |
| Harvest log | Date, item, amount | Harvest log |
| Resources | Feed, hay, wood, water, seeds as fill bars | Inventory has counts; "full" needs a capacity per item |
| Finances | Income, expenses, net this month, a trend line | Budget (money through `core.region.money()`) |
| Projects & goals (second image) | Finish the greenhouse frame, build the root cellar... | Projects and builds |

## Artisan Homestead (the business, top of the second image)

| Panel | Shows | Backed by today |
| --- | --- | --- |
| Sales overview | This month against last, weekly bars | The maker sales log (master's business tools) |
| Recent orders | Order, item, date, price, status (processing, shipped, delivered) | Orders, if the business tools keep status; check with that session |
| Inventory status | Plant starts, cutting boards, planters, baked goods as fill bars | Maker inventory |
| Content pipeline | Posts scheduled, draft or planned, with dates | The content studio's drafts |
| Customer feedback | Average stars, count, one recent quote | Customer messages; reviews may be new |
| Upcoming events & goals | Plant sale, a festival, a quarter's sales goal | Market days and events; the goal is new |
| Sidebar | Orders and feedback counts as badges | The counts the Maker Desk already shows |

The business tools are being built in Zac's Artisan Homestead session, so that session should own this screen's data.

## Built (2026-12-16, DEC-0313)

Zac's answers: the business uses the top of the split picture, the homestead the full first picture, and "Progress
rings should be for daily goals accomplished plus any goal that is due that day". The look follows DEC-0312: each
page's own (the Homestead theme, walnut and parchment, on both), with any theme he picks over it.

- `core/homestead_boards.py` assembles both: `today_ring` (today's daily missions and every task due today, done or
  not), `homestead_board` (the ring and its checklist, the year's yield with the flock's eggs, animals, upcoming
  tasks, the harvest log, resources from the inventory, this month's money, projects) and `maker_board` (the ring,
  sales this month against last with eight weekly bars, recent orders, stock, the content pipeline, customer
  feedback, market days and festivals), titled with the business's name from Money.
- Served as GET /api/boards/homestead and /api/boards/maker; drawn by `web/boards.js` on
  `web/homestead-board.html` (the Homestead subdashboard's own page now, with its apps as tiles below) and
  `web/maker-board.html` (first in Businesses, "Business Dashboard").
- Left for later: season goals for the yield (no store for them yet), capacities for resources (shown as counts),
  star ratings for feedback (no reviews store), the farm photo and script headings (Muse's, with a generic image),
  and the weather in the header.

## The questions, as first asked

1. For the homestead: the full first image, or the bottom half of the second?
2. What should the overall progress ring add up: today's routines done, the season's goals, or both?
3. Should the dark walnut look be a new theme you choose in Appearance, or the default look for these two screens
   only? (Today the default theme is Aquatic glass, DEC-0183, and changing it is a decision.)
