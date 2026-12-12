---
id: K-0542
kind: implementation
title: The maker business OS: one inventory, a content studio, events and the Maker Desk
status: confirmed
by: claude
created: 2026-12-10T05:17:51+00:00
concerns: core/listing_sync.py, core/publish_queue.py, core/maker_desk.py, core/sales_insights.py
from: file:docs/future/MAKER_BUSINESS_OS_PLAN.md, file:core/maker_desk.py
---
Zac's homestead craft business, run with MIA (plan: docs/future/MAKER_BUSINESS_OS_PLAN.md, built 2026-12-09).
What: one stock count across every channel, so a 1-of-1 never sells twice (core/listing_sync.py; Marketplace has no
listing API, so MIA reminds him to take a listing down, then reminds him once more); Square's end-of-day export brought in
as sales with a day report (core/square_sales.py); an honest photo studio (crop, light, background only, never changing
the piece) and a video studio (core/photo_studio.py, core/content_studio.py); an approval queue that publishes to his
Facebook Page, Instagram and Pinterest only after his yes, and builds ready-to-post packages for TikTok, Etsy and
Marketplace (core/publish_queue.py, core/meta_api.py, core/pinterest_api.py); post results and customer engagement
(core/post_results.py, core/engagement.py; replies are drafts only); a video into a recipe (core/video_recipe.py);
events shared to her and a festival finder that is off until he switches it on (core/event_intake.py,
core/festival_finder.py); what sells where and when (core/sales_insights.py); and the section 6 ideas (cure and dry
timers, requests, profit by channel, debriefs, wood lineage, brand kit, experiments, trends, classes, consignment,
the burnout guard). The Maker Desk (core/maker_desk.py, web/maker.html) assembles every tab in core; the page only draws.
Why that way: posting needs his own developer apps (docs/setup/CONNECT_FACEBOOK_AND_PINTEREST.md) so nothing passes
through anyone else's server, and every outward post is approved by him, never the model.
Unchecked against the live APIs: Meta comments, insights and Instagram photo upload, Pinterest's Trial sandbox and
video upload, Etsy reviews. Facebook event pages show a sign-in wall, so a shared Facebook event keeps only his words.
