# Maker Business OS: Plan and Brainstorm

*Drafted by Claude, 2026-12-09, from Zac's ask: "build her out to be the smart assistant she is capable of being for
all aspects she can be involved in this business." A proposal: nothing here is decided until Zac approves it
(DEC log). No personal details: those stay in his private data (DEC-0002).*

His craft business makes many kinds of handmade goods (carving, woodwork, fantasy and festival goods, plant starts,
baked goods, jewelry) and sells them at markets, festivals and faires, and online. MIA already keeps the recipes,
materials, builds, products, ledger, orders, market days, compliance and, since today, where and when things sell
(core/sales_insights.py). This plan is the rest: learning from videos, content for his channels, one inventory across
every channel, events, and everywhere else she can help.

## What the platforms allow (checked 2026-12-09; check again before building each)

| Platform | What an app can do | What it can't |
|---|---|---|
| **Etsy** | Read orders, write listings (core/etsy_api.py already does both, with his own app key) | — |
| **Facebook Page** | Publish posts, photos, videos and Reels (`pages_manage_posts`; Reels about 30 a day) | Post as his personal profile |
| **Instagram professional account** | Publish photos, carousels and Reels (about 50 a day), read insights | Personal (non-professional) accounts |
| **TikTok** | Post through the Content Posting API | Public posts before TikTok audits the app (unaudited: private only) |
| **Facebook Marketplace** | Nothing: its listing APIs are partner-only | Read or change his listings |
| **Facebook events he's going to / interested in** | Nothing: the attending/interested edges were removed in 2018 | — |
| **Square (card reader at markets)** | Orders, payments and inventory APIs | — |

So: Etsy, his Facebook Page and his Instagram can be fully connected; TikTok after an audit (drafts until then);
Marketplace and personal events need another way in (below).

## 1. One inventory, every channel (the first build: it stops a 1-of-1 selling twice)

Each product already has its listings (core/product_manager.ProductListing). Add, per listing, its channel, its
remote id and whether the piece is one of a kind.

- **A sale anywhere** (a market sale, an Etsy order, a Square payment, "I sold the walnut wand on Marketplace")
  takes the stock down once, through the ledger as now.
- **Then every other listing follows** (`listing_sync`): Etsy's quantity updated, or the listing deactivated for a
  1-of-1; the Facebook/Instagram shop catalog marked sold out; a Marketplace listing, which no API reaches, becomes
  a "mark it sold on Marketplace" task at the top of his day (or, his choice, her browser does it with his yes on
  each, through `browser.commit`: Meta may flag automated use of a personal account, so the task is the default).
- **A hold**: "someone wants the raven staff, hold it till Saturday" reserves it everywhere without selling it.
- Each change is MIA's own, under a grant he gives once per channel (DEC-0156), and undoable.

## 2. The content studio: raw photos and video in, posts ready to approve

He sends raw photos and clips (phone share sheet, the PC, the glasses). On this PC, nothing uploaded to edit:
- **Video** (ffmpeg, already installed; faster-whisper, already in MIA's voice stack): cut the dead time, crop to 9:16
  for Reels and TikTok and keep a wide cut, captions from the speech, his logo, a cover frame, a length per platform.
- **Photos**: straighten, crop per platform, light and colour, a consistent look, his logo small.
- **The words**: from his records only (the recipe's wood, size, hours, the story card), with tags per platform:
  core/post_queue.py's rule that nothing is claimed that his records don't say.
- **The approval queue**: each post shows each platform's version, the time it would go out (his audience's best,
  once insights come in) and Approve / Change / Skip. Approved posts upload by themselves at their time; nothing
  posts without his yes (act_with_approval), and the post's link is kept with the product.
- **Back from the platforms**: likes, comments, saves and clicks per post beside the sales that followed, so
  sales_insights can say which posts sell.

## 3. Learn from a video: what it takes to make what's in it

He shares a video (a link from Facebook or YouTube, or a file). MIA:
1. Gets the video: a file he saved or screen-recorded always works; a public link is fetched only if he turns that
   on (downloading can be against a site's terms; his call).
2. Reads it on this PC: the speech as text (whisper), frames at scene changes looked at by the local vision model
   (core/sight.py's Qwen2.5-VL), any on-screen text read (core/ocr.py).
3. Drafts a **recipe** (core/craft_recipes.py): materials with amounts where shown or said, tools, steps with the
   video's time for each, about how long, and what's unclear, all marked "from the video, check it" (the epistemic
   contract, DEC-0173).
4. Checks it against what he has: the materials short (the shopping list), the tools he lacks, the skills it needs
   and the learning-path stage that teaches them.
5. On his yes: the recipe, a project plan (core/project_plans.py) and its missions.

## 4. Events and festivals

No API reads his Facebook RSVPs, so:
- **Share an event to MIA** (the phone's share sheet → her inbox): she reads the public event page (her browser),
  and makes the calendar event, a market day plan, the vendor checklist (the `event_vendor` obligation), mileage, a
  packing list, and the build missions to have stock ready (core/make_next + sales_insights' "what sells there").
- **Festival finder** (World Intelligence, core/world_intel.py): craft fairs, renaissance faires and holiday markets
  within his driving range, with their vendor application deadlines, said early enough to apply.
- **After the event**: what sold, the day's money per hour of booth time, whether to go back.

## 5. Brainstorm: everywhere else she can help

**Making**
- A carving and green-woodworking learning path (core/paths.py), its checks counted from his finished builds.
- Hands-free steps on the glasses while his hands are busy; "next step", "how deep", timers for glue and finish.
- Drying tracker: green wood, staves and bow blanks cut on a date, checked by weight until dry.
- Batch planner: the next market's date, what sells there, his free hours (core/week_fit.py) → this week's builds.
- Scrap and free-material finder: fallen trees and tree-service wood posts near him (World Intelligence).

**Selling**
- Booth helper: voice sales at the booth ("sold a wand, forty, cash"), Square's sales arriving by themselves, the day's
  tally live.
- Story cards and certificates for one-of-a-kind pieces: the wood, where it grew, the day it was made, a serial
  number and his maker's mark; a 3D-printed or burned QR to its page.
- Messages: "is this still available?" answered as a draft from live inventory, for his Send.
- Custom orders and commissions: quotes from recipes (core/business_book.py), deposits, progress photos to the buyer.
- Consignment: which shop holds which pieces, what sold, what they owe at month end.
- Bundles and seasonal gift sets suggested from what sells together.
- Prices: his costs and hours (core/product_pricing.py) beside what similar pieces sell for.

**Running it**
- Money: sales tax collected per event, tax set aside (core/tax_setaside.py), the business's own books, mileage.
- Compliance per channel and event (core/obligations.py): licences, permits, insurance certificates on hand.
- The weekly business review: what sold where, which posts worked, hours against earnings, one idea, next week's plan.
- Brand kit: logo, colours, fonts, tag and label templates, so every post and label matches.

## 6. More ideas (Zac, 2026-12-09: "keep up the brainstorm"; all to be built)

**Making**
- Wood lineage: a tree or log logged when cut; every piece made from it remembers it ("one walnut, twelve pieces"),
  for its story card and a post.
- Cure and dry timers: oil and wax finishes cure before sale; staves and bow blanks dry for months. Each piece is
  "ready on" a date (like a recipe's shelf days, the other way round).
- Sharpening and tool upkeep from carving hours; a quality check per product before it goes into stock.
- Customer requests log: "someone asked for a dragon staff" is demand; three asks make it worth making.

**Product development**
- Trend radar: rising searches on Pinterest and Etsy for his kinds of goods, and the seasons that sell them
  (Halloween for wands, the holidays for gift sets, Mother's Day, weddings).
- Small-batch experiments: make five of something new, track the sell-through, MIA gives the verdict.
- His own lore for the fantasy line (woods' meanings, totem animals), kept consistent, written from his notes,
  used only with his approval.

**Selling**
- "Where we'll be this month", drafted for every channel from accepted events.
- Restock notes to regulars ("the dragon wand is back").
- A QR sign-up at the booth for an email and text list, low-key; newsletter drafts for his Send.
- Classes: teaching carving as paid workshops, scheduled and tracked.
- Custom work: wedding favors, engraving, corporate gifts, rental welcome baskets; consignment in local shops.
- Booth memory: a photo of each booth layout beside that day's sales.
- At the booth, low-key: nothing visible; the day's sales come in at the end of the day (Square's export, or a
  typed or said list for cash), with the day's report.

**Money**
- True profit by channel after Etsy's fees, card fees, booth fees and gas; break-even for an event before applying.
- Material cost alerts and buying in bulk when it pays.
- Programs worth tracking: state arts council craft programs (in Kentucky, the Arts Council's Kentucky Crafted, to
  check), and grants for small makers.

**Reputation**
- A Google Business Profile so locals find him; reviews from it and Etsy in one place.
- A brand check on every post (logo, colours, voice).

**Him**
- A two-minute voice debrief after every event, kept as lessons she uses next time.
- A burnout guard: his hours against what he wants, so it stays a joy.

**Channels added**: Pinterest (his own app; Pins private to him on Trial access until Pinterest grants Standard
access after a demo video), and post results across every channel (reach, saves, clicks beside the sales that
followed).

**Customer engagement** (Zac, 2026-12-09: "monitoring comments and the businesses email for customer engagement and
be able to give me updates about what customers are saying and where"; `core/engagement.py`): comments on his Facebook
Page and Instagram posts (including posts he made outside MIA), his Etsy reviews and customers' emails to the business
mailbox, each kept once with where it was said and what it's on. Sorted in code (a question, wanting to buy, price or
availability, a custom request, praise, a complaint, shipping); a question, a buyer or a complaint "needs a reply" and
shows how long it's waited. Asked "what are customers saying?" she answers by where and by topic, quoting them as
theirs; a daily digest, and a timely note for a complaint or a buyer waiting a few hours. Replies are drafts only: an
email draft he sends, or words he pastes under the comment himself. Custom requests feed the customer-requests log.
Not read, and said so: Messenger and Instagram messages (they'd need messaging permissions), Etsy messages (no API),
Pinterest comments (no API).

**The content library** (Zac, 2026-12-09: "a button in marketing for add photo/video and be able to tag those uploads
to a specific craft... all the crafts able to be opened like a folder with the content inside";
`core/content_library.py`): Marketing's Add Photo/Video uploads his photos and clips (or what he shared to the Inbox)
tagged to a craft (one of his products); Content shows a folder per craft, and a folder holds its raw photos and
clips, the stock photos and posting cuts the studio made from each (Edit For Selling), and the posts made from them
(pick some, Make A Post). Retagging, notes and removing (hidden, so it can come back) are actions.

## 7. The Maker Desk: everything on screen, not only in chat (DEC-0125: full use both ways)

Every tool above has a screen control as well as a voice tool. They're organised in one place: each business's
dashboard (Finances › Businesses › the business) opens its **Maker Desk** (`web/maker.html`, assembled in
`core/maker_desk.py`, served as `/api/maker/<business>`).

**How it's organised** (Zac, 2026-12-09: "the most logical usable sense"; insurance, mileage, social media and
marketing, statistics included):
- **Tabs follow the work, in the order it flows**: make it → stock and list it → sell it → market it → go to events;
  then the numbers about all of it, then the back office. Today sits first, over all of them.
- **One "Needs you" list, on Today only**: every item waiting on him, from every tab, sorted by when it matters,
  each with its one button. Nothing waiting hides in a tab; a tab shows its own items' count on its name.
- **Every tab is the same shape**: three numbers at the top, then what needs attention there, then its lists, then
  "Ask MIA" with that tab's usual questions. Once learned, every tab reads the same way.
- **One home for each thing**: a record lives in one tab and is linked from the others, never shown twice.
- **The phone**: five tabs on a bottom bar (Today, Make, Sell, Market, More), the other four under More.

| Tab | Top numbers | What's in it |
|---|---|---|
| **Today** | Sold today · this week · this month | **Needs you** (posts to approve, Marketplace listings to remove, orders due, deadlines, low stock, renewals); the next event's countdown and packing list; this week's make plan; one idea from his sales |
| **Make** | Builds in progress · ready to sell · materials short | What to make next (for the next event); builds in progress; curing and drying, "ready on"; recipes; video recipes to check; customer requests; materials and the shopping list; wood lineage; tool upkeep; his learning path |
| **Stock & listings** | Pieces on hand · stock value · listings out of step | Every product's stock and where it's listed (Etsy, Facebook, Instagram, Pinterest, Marketplace, the booth); sync status; holds; Marketplace removals and their second reminders; 1-of-1s |
| **Sales** | Sales this month · average sale · repeat buyers | The end-of-day import (Square or a typed list) and each day's report; every sale; orders and quotes; customers and regulars; consignment shops; classes and their sign-ups |
| **Marketing** | Photos & clips · posts waiting · posted | **Content**: Add Photo/Video, a folder per craft; **customers**: who's waiting on an answer, with Draft Reply and Done; **social media**: the photo studio's inbox, drafts to approve per platform, scheduled, published, each post's results; **channels**: Facebook, Instagram, Pinterest, TikTok (drafts), Etsy, connected or not and their access level; **campaigns**: "where we'll be", restock notes, the newsletter and the booth list; **brand**: logo, colours, voice, story cards and certificates, lore; reviews and the Google Business Profile |
| **Events** | Next event · applications open · deadlines in 30 days | The festival finder's finds, scored and filtered (kind, distance, month); the pipeline: interested → applied → accepted → done; each event's plan, booth fee, packing list, booth layout photos, and its debrief and results |
| **Statistics** | Profit this year · best seller · best place | What sells, where and when, with ideas; profit by product, by channel and by event (after fees, booth fees and gas); hours against earnings; post results against the sales that followed; trends; experiments and their verdicts; goals |
| **Office** | Tax set aside · miles this year · next renewal | **Money**: the business's books, profit and loss, tax set aside, sales tax per event; **mileage**: trips to events, markets and supply runs (from the calendar's events and what he says), the year's miles and their deduction at the IRS rate he sets; **insurance**: his business policies (product and vendor liability, his gear), the certificate ready for event applications, renewals; **compliance**: licences, registrations and permits; **documents**: receipts and certificates |

A tab whose part isn't set up says what it needs (a connection, a package) and offers the one step to start it,
never an empty screen.

## Build order (Zac, 2026-12-09: "Lets build all of this out")

Building now, in parallel: one inventory across channels with Marketplace reminders and a second reminder; the
Square end-of-day import and day report; the honest photo studio; the video studio, approval queue and Facebook and
Instagram publishing (TikTok and Marketplace as ready-to-post packages for him); video to recipe; events shared to
her ("we're going"); the festival finder; Pinterest. Then post results, the Maker Desk, and section 6's ideas in
this order: cure and dry timers, customer requests, true profit by channel and event break-even, "where we'll be",
the booth sign-up list and newsletter, debriefs, wood lineage, story cards, experiments, trend radar, classes,
consignment, Google Business Profile, brand check, lore, burnout guard. Added on the way: customer engagement
monitoring and the content library's craft folders.

Sources: Meta's [Marketplace Partnerships](https://developers.facebook.com/docs/marketplace/partnerships/),
[Instagram Content Publishing](https://developers.facebook.com/docs/instagram-platform/content-publishing/),
[Facebook Reels Publishing API](https://developers.facebook.com/docs/video-api/guides/reels-publishing),
[2018 API platform changes](https://developers.facebook.com/blog/post/2018/04/04/facebook-api-platform-product-changes/);
TikTok's [Direct Post reference](https://developers.tiktok.com/doc/content-posting-api-reference-direct-post) and
[Content Sharing Guidelines](https://developers.tiktok.com/doc/content-sharing-guidelines).
