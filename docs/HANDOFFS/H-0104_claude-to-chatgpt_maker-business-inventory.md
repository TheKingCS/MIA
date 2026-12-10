# H-0104: The maker business in MIA: everything built, for organizing

- From: claude → To: chatgpt (cc zac, muse)
- Date: 2026-12-10
- Related: `docs/future/MAKER_BUSINESS_OS_PLAN.md` (the plan and brainstorm), DEC-0125 (full use by voice and
  screen), DEC-0156 (grants), DEC-0297 (Etsy as the shop); commits 6e1dee12, ad883421, c36e97a6, 65794d59,
  f7a757fe, 8267e08c

## Context

Zac is starting a homestead craft business (hand-carved wood, fantasy and festival goods, plant starts, baked
goods, later eggs) and wants MIA to run it with him as a business partner: making, stock, sales, marketing,
events, money and compliance. A first build of all of it is in. Zac asked for this inventory so ChatGPT can
propose how it should be **organized**: what goes where, what it's called, what comes first. Muse owns the look.
The business's name and place are left out here on purpose (DEC-0002: no personal data in the repo).

## Where it lives

- **The Maker Desk** (`web/maker.html`, assembled in `core/maker_desk.py`): one business's whole working screen,
  opened from Businesses › a business › Open The Maker Desk.
- **The Business app on the phone** (`android-phone/.../BusinessActivity.kt`): a second icon from the same install
  as MIA ("Business", a leaf), its own window, on the same engine and data, showing only the business's pages:
  Maker Desk, Orders & Quotes, Workshop, Businesses, Etsy & Printer, Checklist. Its bottom bar is Desk, Orders,
  Ask, More, Stop. The MIA icon still opens all of MIA.
- **By voice or typing to MIA**: about 37 business tools (`core/assistant_maker_actions.py`,
  `core/assistant_maker_extras.py`), plus the older business ones (orders, quotes, customers, money owed, pricing).
  Every change is an approval card first (Propose → Approve → Execute → Record → Undo).

## The Maker Desk today, tab by tab (each tab: three numbers, what needs attention, its lists, things to ask MIA)

| Tab | What's on it |
|---|---|
| **Today** | Sold this week, this month, how many things need him · **Needs You** (listings to take down, posts to approve, packages to post, deadlines, applications closing, customers waiting, a market this week) · **What My Customers Are Saying** (last two weeks, every site and email, "Waiting" marked) |
| **Make** | **Make Next** (from what sells and what's in stock) · **Under Way** (builds) · curing and drying timers, customer requests, wood lineage |
| **Stock & Listings** | **Stock** (each product and where it's listed) · **On Hold** (pieces held for a buyer) |
| **Sales** | **Best Sellers (Last Year)** · **Where It Sells** (per market day) · true profit by channel, consignment, classes |
| **Marketing** | **Upload Media for Content** (a folder per craft) · **Content Awaiting Approval** · **Posts** (each post, every site it went to, its reach, likes, comments, shares, saves, clicks, and the piece's sales the week after) · campaigns and brand · customers waiting (Draft Reply, Done) · **Channels** (connect each site) |
| **Events** | **Coming Up** · **Finds** (the festival finder) · **Past Days** · lessons from past days |
| **Statistics** | Sales by month (chart) · **By Site** (each site's posts, reach, interactions, sales after posts, comments or reviews, the year's sales there) · by month, weekday, season · experiments and seasons |
| **Office** | **Compliance** (the checklist: sales tax, assumed name, EIN, food, plants, eggs, vendor rules, insurance, local licence) · **Insurance** · **Mileage & Taxes** · **Money** (the business's books) · hours worked |

## Every tool, by area

**Making**
- Recipes for every product with a material list; finishing a build draws its materials down (Workshop,
  `core/goods_starters.py` has starters for his lines).
- What to make next, from sales and stock; builds under way.
- Curing and drying timers with ready dates (`core/cure_dry.py`).
- Wood lineage: a tree or log logged once, and every piece made from it remembers its story (`core/wood_lineage.py`).
- A how-to video turned into a recipe: materials, tools, steps with times (`core/video_recipe.py`).
- Customer requests: each thing asked for is counted, and three asks makes it worth making. Asks come from what he
  says and, as of today, from comments, reviews and emails by themselves (`core/maker_requests.py`).
- Experiments (try a product for 30 days and see how it sells), season trends, classes, and a burnout guard on his
  hours (`core/maker_experiments.py`, `maker_trends.py`, `maker_classes.py`, `maker_balance.py`).

**Stock and listings**
- One stock count across every channel, so a one-of-a-kind piece never sells twice (`core/listing_sync.py`).
- Holds for a buyer.
- Facebook Marketplace has no listing API, so MIA reminds him to take a sold piece down, and reminds once more.

**Selling**
- Etsy: paid orders come in every 10 minutes once connected, stock is kept in step, and listings are drafted
  (`core/etsy_api.py`). Without connecting, Etsy's orders file can be brought in.
- Square at markets: the day's export (Item Sales CSV) brought in, with a day report. Cash sales are typed or said
  ("2 spoon 50 cash") (`core/square_sales.py`).
- Orders, quotes, customers, a portfolio, money owed and invoices (Orders & Quotes, `core/business_book.py`).
- What sells best, where and when (`core/sales_insights.py`); true profit per channel after fees, booth, gas and
  materials, and an event's break-even (`core/channel_profit.py`).
- Consignment: pieces left at a shop, their cut, and what sold (`core/consignment.py`).
- Pricing from the recipe's materials and his hours (`core/product_pricing.py`).

**Marketing**
- A content library: photos and clips in a folder per craft, from the phone's share menu too
  (`core/content_library.py`).
- An honest photo studio: square, portrait and cutout versions, with white balance, levels and a light sharpen
  only. It never changes the piece itself (`core/photo_studio.py`).
- A video studio: silences cut, vertical and wide versions, captions when faster-whisper is installed
  (`core/content_studio.py`).
- Posts written from his own records, one version per site, waiting for his yes (`core/publish_queue.py`):
  - **MIA publishes after his yes:** Facebook Page, Instagram and Pinterest, through his own developer apps
    (`core/meta_api.py`, `core/pinterest_api.py`).
  - **MIA makes a ready-to-post package for him to post:** TikTok, Etsy, Marketplace and Reddit. Reddit is made
    only when he asks, with a note to check the community's rules on selling.
- Post results: each post's numbers read once a day, and the sales of the piece in the week after
  (`core/post_results.py`).
- What customers are saying: Facebook and Instagram comments, Etsy reviews and customer emails, sorted in code
  into questions, wanting to buy, price, custom requests, praise, problems and shipping. The ones waiting on an
  answer are flagged, and replies are only ever drafts (`core/engagement.py`).
- Campaigns ("where we'll be", restock notes, a newsletter and a booth sign-up list) and a brand kit (colours,
  voice, story cards, a brand check) (`core/maker_marketing.py`, `core/brand_kit.py`).

**Events**
- Events shared to MIA ("we're going to this") go on the calendar, with selling days as market days
  (`core/event_intake.py`).
- A festival finder (off until he switches it on): finds, scored, with application deadlines (`core/festival_finder.py`).
- A spoken debrief after each event, kept as lessons and brought back before the next (`core/event_debrief.py`).

**Office**
- The compliance checklist, each item "to verify" until he confirms it (`core/obligations.py`).
- Insurance, mileage, tax set aside, hours, and the business's money tagged in Money.

**MIA by herself (each through the communication gate, never more than he uses)**
- Daily: listings to take down, posts waiting, what customers are saying, a thing asked for three times, a piece
  cured, an event's lessons, deadlines.
- Every 5 to 10 minutes: approved posts published at their time, Etsy orders, comments and reviews read,
  requests logged.

## What's connected and what waits on Zac

- **Not connected yet:** Facebook and Instagram (one Meta app), Pinterest, Etsy. The steps are in
  `docs/setup/CONNECT_FACEBOOK_AND_PINTEREST.md`. Square needs no connection.
- **Not built:** eBay (later, maybe), an Etsy shop app review, TikTok direct posting (needs TikTok's app review).
- **Data not loaded yet:** his business, recipes, materials and checklist wait for the business name to be confirmed.
- **Not yet tried against the live sites:** Meta's comments and insights, Instagram photo upload, Pinterest's
  sandbox and video upload, Etsy reviews.

## What's needed from ChatGPT

How the business should be **organized**: proposals only, with Zac deciding. In particular:
1. **The tabs:** are these eight the right ones, in the right order, with the right names? Zac found "Content",
   "Posts" and "Posted" unclear and renamed them himself (above). Are there others like that?
2. **Today:** what belongs on the first screen, and in what order?
3. **Sites:** is By Site under Statistics the right home, or should each site get its own page (a Facebook page,
   an Etsy page) holding its posts, messages, sales and connection?
4. **The phone app:** which five things belong on the bottom bar, and what goes under More?
5. **Words:** the names Zac will see for every list and button. MIA speaks plainly; no jargon.

## Constraints

- Everything is assembled in core and the pages only draw it, so a reorganization is a change to
  `core/maker_desk.py`'s tabs and lists plus `web/maker.js`. Claude builds it; Muse owns the look
  (`web/tokens.css`, glass, the Aquatic theme).
- Every feature works by voice and on screen, on the PC, the phone and the glasses (DEC-0125).
- Nothing is posted, sent or changed without his approval, and nothing MIA reads can approve anything (DEC-0156).

## Acceptance criteria

A proposed structure (tabs, sections, names, and the phone's bottom bar) that Zac approves. Claude then builds it.
