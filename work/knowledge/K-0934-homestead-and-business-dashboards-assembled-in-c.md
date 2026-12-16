---
id: K-0934
kind: lesson
title: Homestead and business dashboards: assembled in core, a page per board
status: confirmed
by: claude
created: 2026-12-16T11:49:31+00:00
concerns: core/homestead_boards.py, web/boards.js, web/shell.js, core/web_areas.py
from: commit:0961837e, dec:DEC-0313
---
DEC-0313: core/homestead_boards.py builds both dashboards from existing stores (harvest_log.year, web_flock.flock_page, today.week_days, the inventory, finance_summary, web_projects, sales_insights.rows, business_book orders, products, publish_queue, maker_desk._saying, _markets and _festivals), each panel through _safe with an empty sentence. today_ring only reads: daily missions whose occurrence_key is today plus tasks due today; it never makes occurrences (household_routines.screen does). The business board is titled from Money, never with the owner's business name in code. web/boards.js draws either page by data-board. The Homestead area got page=homestead-board.html, so its hub's apps are shown as tiles under the board. web/shell.js areaHere had to prefer the most specific area (a subdashboard's own page, then a subdashboard listing the page) or the business board wore Finances' look instead of Businesses'.
