"""
core.maker_desk
=================

The Maker Desk (docs/future/MAKER_BUSINESS_OS_PLAN.md section 7; Zac, 2026-12-09: "these different tools and processes
should have a sophisticated organization in the [his business] dashboard"): one maker business's whole
working screen, in tabs that follow the order the work happens in: Today, Make, Stock & Listings, Sales, Marketing,
Events, Statistics, Office.

How: `desk(context, entity_id)` assembles every tab here in core (the page, web/maker.html, only draws it; served as
/api/maker/{entity_id}). Every tab has the same shape, so it reads the same everywhere: three numbers, what needs
attention, lists, and things to ask MIA. The one Needs You list lives on Today; each other tab's attention is only its
own. Each piece is read through `_safe`, so a part of the business that isn't set up (no Etsy, no festival finder yet)
leaves its rows out instead of breaking the page. The Marketing tab also carries the content library
(core/content_library.py): its craft folders, the crafts to tag an upload to, and the posts waiting. Nothing here
changes anything: every button on the page is an action (core/actions.py) or an upload to the library.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Callable, Optional

from core.logger import get_logger

log = get_logger(__name__)

TABS = (("today", "Today"), ("make", "Make"), ("stock", "Stock & Listings"), ("sales", "Sales"),
        ("marketing", "Marketing"), ("events", "Events"), ("stats", "Statistics"), ("office", "Office"))
SOON_DAYS = 30  # how far ahead Today and Events look
MONTHS = ("", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
SAYING_DAYS, SAYING_ROWS = 14, 6  # Today's "What My Customers Are Saying": the last two weeks, six at most
POST_ROWS = 10  # the posts listed on Marketing


def _safe(what: str, build: Callable, default):
    """`build()`, or `default` when that part of the business isn't there or fails (logged, never raised)."""
    try:
        return build()
    except Exception:  # noqa: BLE001 - one missing part never breaks the desk
        log.exception("Maker Desk: %s couldn't be read", what)
        return default


def _money(x: float) -> str:
    """An amount in his currency (core.region.money)."""
    from core.region import money

    return money(x)


def _num(n, t: str, tone: str = "") -> dict:
    """One of a tab's three numbers."""
    return {"n": str(n), "t": t, "tone": tone}


def _row(title: str, sub: str = "", right: str = "", tone: str = "", link: str = "", lines: Optional[list] = None,
         note: bool = False) -> dict:
    """One row of a list: `lines` are more lines under its sub (a post's sites, a site's numbers); a `note` is a
    sentence of help or summary, drawn as plain text rather than a row's bold title."""
    return {"title": title, "sub": sub, "right": right, "tone": tone, "link": link, "lines": list(lines or []),
            "note": note}


def _tab(tab_id: str, numbers: list, attention: list, lists: list, ask: list, **extra) -> dict:
    """A tab in the shape every tab has."""
    title = dict(TABS)[tab_id]
    return {"id": tab_id, "title": title, "numbers": numbers[:3], "attention": attention, "lists": lists,
            "ask": ask, **extra}


def _list(title: str, rows: list, empty: str, link: str = "") -> dict:
    """A titled list, with what it says when it's empty."""
    return {"title": title, "rows": rows, "empty": empty, "link": link}


def _day(iso: str) -> Optional[date]:
    """A YYYY-MM-DD day, or None."""
    try:
        return date.fromisoformat(str(iso)[:10])
    except ValueError:
        return None


# ------------------------------------------------------------------ the pieces


def _products(context) -> list:
    """His products ([] without the shop)."""
    products = getattr(context, "products", None)
    return list(products.all_products()) if products is not None else []


def _sales(context, today: date) -> list:
    """The last year's sales rows (core/sales_insights.rows)."""
    from core import sales_insights

    return sales_insights.rows(context, today)


def _reminders(context) -> list:
    """Listings he still has to take down by hand (core/listing_sync), open ones."""
    from core import listing_sync

    book = listing_sync.book(context)
    return [r for r in book.reminders if r.get("status") != "done"]


def _holds(context) -> list:
    """Pieces on hold for buyers (core/listing_sync)."""
    from core import listing_sync

    return [h for h in listing_sync.book(context).holds if h.get("status", "open") == "open"]


def _queue(context):
    """The publish queue (core/publish_queue)."""
    from core.publish_queue import queue_for

    return queue_for(context)


def _markets(context, today: date) -> tuple[list, list]:
    """(market days ahead or open, past ones), from the business book."""
    book = getattr(context, "business", None)
    days = list(getattr(book, "markets", []) or [])
    ahead = sorted((m for m in days if m.status != "closed" and (_day(m.date) or today) >= today),
                   key=lambda m: m.date)
    past = sorted((m for m in days if m.status == "closed" or (_day(m.date) and _day(m.date) < today)),
                  key=lambda m: m.date, reverse=True)
    return ahead, past


def _festivals(context, today: date) -> list:
    """The festival finder's finds he hasn't dismissed, starting from today, best first (core/festival_finder)."""
    book = getattr(context, "festivals", None)
    if book is None:
        return []
    live = [f for f in book.festivals if f.status not in ("dismissed", "declined")
            and (_day(f.start) is None or _day(f.start) >= today)]
    return sorted(live, key=lambda f: (f.status != "accepted", f.status != "applied", -float(f.score or 0)))


def _obligations(context, today: date) -> list:
    """(obligation, its state) for each one not closed, soonest first."""
    from core.obligations import state

    book = getattr(context, "obligations", None)
    found = [(o, state(o, today)) for o in getattr(book, "obligations", []) or []]
    found = [(o, s) for o, s in found if s["where"] != "closed"]
    return sorted(found, key=lambda p: (p[1]["days"] is None, p[1]["days"] if p[1]["days"] is not None else 0))


def _connections(context) -> list:
    """Each sales or social channel and whether MIA is connected to it, with how it's used, and how the page
    connects it: `key` for a channel connected here with his own app's keys, `page` for one connected elsewhere, the
    Pages to choose from after a Facebook sign-in, a line about it (its Page, access level or last word) and the
    callback address to register with the platform. TikTok and Reddit are never connected: MIA makes the post and
    he posts it."""
    out = []
    for name, module, how, key in (("Etsy", "core.etsy_api", "orders in, stock kept in step, draft listings", ""),
                                   ("Facebook & Instagram", "core.meta_api", "approved posts published, results read",
                                    "meta"),
                                   ("Pinterest", "core.pinterest_api", "approved pins published", "pinterest")):
        def check(module=module):
            """Whether this channel is connected."""
            import importlib

            return bool(importlib.import_module(module).connected(context))
        def detail(module=module):
            """The channel's own state for the page (never a key): Pages to choose from, Instagram, access level."""
            import importlib

            found = importlib.import_module(module)
            return found.state(context) if hasattr(found, "state") else {}
        info = _safe(name + " state", detail, {}) if key else {}
        out.append({"name": name, "connected": _safe(name, check, False), "how": how, "key": key,
                    "page": "printer.html" if name == "Etsy" else "", "pages": info.get("pages") or [],
                    "detail": str(info.get("page") or info.get("access_said") or info.get("said") or ""),
                    "callback": str(info.get("callback") or "")})
    out.append({"name": "TikTok", "connected": False, "how": "MIA makes the post; you post it (packages under Posts)"})
    out.append({"name": "Reddit", "connected": False, "how": "MIA makes the post; you post it (packages under Posts)"})
    out.append({"name": "Marketplace", "connected": False, "how": "MIA reminds you to take sold pieces down"})
    out.append({"name": "Square", "connected": False, "how": "send the day's export or list at the end of a day"})
    return out


def _shared(context) -> list:
    """Photos and clips he shared to MIA's Inbox that wait to be filed: {inbox_item_id, names, received}."""
    from core.content_library import kind_of

    inbox = getattr(context, "inbox", None)
    out = []
    for item in inbox.pending() if inbox is not None else []:
        media = [n for n in getattr(item, "files", []) or [] if kind_of(n)]
        if media:
            out.append({"inbox_item_id": item.item_id, "names": media,
                        "received": str(getattr(item, "received_at", ""))[:16]})
    return out[::-1]


def _engagement(context) -> list:
    """What customers said that waits for an answer, longest waiting first (core/engagement): {title, where}."""
    from core import engagement

    now = datetime.now()
    out = []
    for item in engagement.waiting(engagement.store_for(context).all()):
        text = str(item.get("text") or "")
        out.append({"title": f"{item.get('author') or 'Someone'}: “{text[:80]}{'…' if len(text) > 80 else ''}”",
                    "where": f"{engagement.SOURCE_NAMES.get(item['source'], item['source'])}"
                             f"{' · ' + item['on'] if item.get('on') else ''} · waiting "
                             f"{engagement.waited(item, now)}", "id": item["id"]})
    return out


def _said(context, module: str) -> str:
    """A maker extra's own summary (its `say`), or "" when it isn't there."""
    import importlib

    return _safe(module, lambda: str(importlib.import_module(f"core.{module}").say(context, "") or ""), "")


def _extras(context, title: str, modules: tuple) -> dict:
    """A list of the maker extras that belong on a tab, each its own summary as a note (plain text, not a row)."""
    rows = [_row(text, note=True) for text in (_said(context, m) for m in modules) if text]
    return _list(title, rows, "")


def _count(x: float) -> str:
    """Pure logic. A whole count with thousands marked ("1,240")."""
    return f"{int(round(x)):,}"


def _saying(context, today: date) -> list:
    """What customers have said lately, from every site and email (core/engagement), newest first: a row each, the
    site and topic under it, "Waiting" on one still waiting for his answer."""
    from core import engagement

    since = (today.toordinal() - SAYING_DAYS)
    out = []
    items = sorted(engagement.store_for(context).all(), key=lambda i: str(i.get("when") or ""), reverse=True)
    waiting = {i["id"] for i in engagement.waiting(items)}
    for item in items:
        when = _day(str(item.get("when") or "")[:10])
        if when is None or when.toordinal() < since:
            continue
        text = " ".join(str(item.get("text") or "").split())
        topics = ", ".join(engagement.TOPIC_NAMES.get(t, t) for t in item.get("topics") or [])
        out.append(_row(f"{item.get('author') or 'Someone'}: “{text[:90]}{'…' if len(text) > 90 else ''}”",
                        " · ".join(x for x in (engagement.SOURCE_NAMES.get(item.get("source"), item.get("source")),
                                               topics, when.isoformat()) if x),
                        "Waiting" if item["id"] in waiting else "", "soon" if item["id"] in waiting else "",
                        "#marketing"))
        if len(out) >= SAYING_ROWS:
            break
    return out


def _numbers_line(numbers: dict) -> str:
    """Pure logic. A post's numbers in a line ("120 reached · 14 likes · 3 saves"); "" for none."""
    from core.post_results import reach_of

    parts = []
    reach = reach_of(numbers)
    if reach is not None:
        parts.append(f"{_count(reach)} reached")
    for key in ("likes", "comments", "shares", "saves", "clicks"):
        if numbers.get(key):
            parts.append(f"{_count(numbers[key])} {key}")
    return " · ".join(parts)


def _post_rows(context, today: date) -> list:
    """Every post that went out, newest first, one row each: the piece, when, each site it's on with its numbers (or
    why there are none), and the piece's sales in the week after (core/post_results)."""
    from core import post_results

    by_post: dict = {}
    for r in post_results.rows(context, today):
        by_post.setdefault(r["post_id"], []).append(r)
    out = []
    for parts in sorted(by_post.values(), key=lambda rs: max(r["at"] for r in rs), reverse=True)[:POST_ROWS]:
        first = parts[0]
        lines = []
        for r in parts:
            name = post_results.NAMES.get(r["platform"], r["platform"].title())
            if r["platform"] in post_results.NO_NUMBERS:
                said = "gives no numbers to apps"
            else:
                said = _numbers_line(r["numbers"]) or ("couldn't be read: " + r["error"] if r["error"]
                                                       else "numbers come in within a day")
            lines.append(f"{name}: {said}")
        sales = first.get("sales") or {}
        after = (f"{_money(sales['after_money'])} sold in the week after" + ("" if sales.get("complete") else " so far")
                 if sales else "")
        out.append(_row(first["product"] or "A post", min(r["at"] for r in parts).date().isoformat(), after,
                        "ok" if sales and sales.get("after_money") else "", lines=lines))
    return out


def _sites(context, today: date) -> list:
    """Each site's own picture (Facebook, Instagram, Pinterest, TikTok, Reddit, Marketplace, Etsy, markets and
    Square, custom orders, direct sales): posts, people reached, interactions and the sales in the week after them
    (core/post_results), comments, reviews and messages (core/engagement), and the year's sales there
    (core/channel_profit). A row each with what's known, never a guessed number; the main sites always shown, the rest
    once they have something."""
    from collections import defaultdict

    from core import channel_profit, post_results

    posts = _safe("post results", lambda: post_results.rows(context, today), [])
    social = defaultdict(lambda: {"posts": 0, "reach": 0.0, "acts": 0.0, "after": 0.0, "numbers": False})
    for r in posts:
        s = social[r["platform"]]
        s["posts"] += 1
        reach = post_results.reach_of(r["numbers"])
        if reach is not None:
            s["reach"] += reach
            s["numbers"] = True
        s["acts"] += sum(float(r["numbers"].get(k) or 0) for k in ("likes", "comments", "shares", "saves", "clicks"))
        s["after"] += float((r.get("sales") or {}).get("after_money") or 0)

    def heard() -> dict:
        """How many comments, reviews and emails came from each source."""
        from core import engagement

        out = defaultdict(int)
        for item in engagement.store_for(context).all(muted=True):
            out[item.get("source")] += 1
        return out

    said = _safe("engagement", heard, {})
    money = defaultdict(lambda: [0.0, 0.0])
    for row in _safe("sales", lambda: channel_profit.sale_rows(context, today), []):
        money[row["channel"]][0] += row["amount"]
        money[row["channel"]][1] += row["pieces"]
    connected = {c["name"]: c["connected"] for c in _safe("connections", lambda: _connections(context), [])}
    sites = (("facebook", "Facebook", "Facebook & Instagram", "facebook", None, True),
             ("instagram", "Instagram", "Facebook & Instagram", "instagram", None, True),
             ("pinterest", "Pinterest", "Pinterest", None, None, True),
             ("tiktok", "TikTok", None, None, None, False),
             ("reddit", "Reddit", None, None, None, False),
             ("marketplace", "Facebook Marketplace", None, None, None, False),
             ("etsy", "Etsy", "Etsy", "etsy", channel_profit.ETSY, True),
             ("", "Markets & Square", None, None, channel_profit.MARKET, True),
             ("", "Custom Orders", None, None, channel_profit.ORDERS, False),
             ("", "Direct Sales", None, None, channel_profit.DIRECT, False))
    out = []
    for platform, name, link_name, source, channel, always in sites:
        lines = []
        s = social.get(platform) if platform else None
        if s and s["posts"]:
            reach = f" · {_count(s['reach'])} reached · {_count(s['acts'])} interactions" if s["numbers"] else ""
            lines.append(f"{s['posts']} post{'s' if s['posts'] != 1 else ''}{reach}"
                         + (f" · {_money(s['after'])} sold in the week after" if s["after"] else ""))
        if source and said.get(source):
            n = said[source]
            lines.append(f"{n} {'review' if source == 'etsy' else 'comment'}{'s' if n != 1 else ''} read")
        if channel and money.get(channel):
            total, pieces = money[channel]
            lines.append(f"{_money(total)} in sales this year ({_count(pieces)} piece{'s' if pieces != 1 else ''})")
        if not lines and not always:
            continue
        state = ("Connected" if connected.get(link_name) else "Not connected") if link_name else ""
        out.append(_row(name, "" if lines else "Nothing yet", state, "ok" if connected.get(link_name) else "",
                        lines=lines))
    return out


# ------------------------------------------------------------------ the tabs


def _today(context, today: date, money_month: str) -> dict:
    """Today: the one Needs You list (listings to take down, posts to approve, packages to post, deadlines, events
    coming, comments waiting), What My Customers Are Saying (`_saying`), and the day's three numbers."""
    needs = []
    for r in _safe("listing reminders", lambda: _reminders(context), []):
        needs.append(_row(r.get("message") or "Take a sold listing down", r.get("platform", ""), "Listings",
                          "bad", "#stock"))
    queue = _safe("publish queue", lambda: _queue(context), None)
    if queue is not None:
        for p in _safe("drafts", queue.waiting, [])[:5]:
            needs.append(_row(f"Approve a post: {p.product_name or 'a post'}", ", ".join(p.platforms), "Posts", "soon",
                              "#marketing"))
        for p, platform in _safe("packages", queue.handed_over, [])[:5]:
            needs.append(_row(f"Post {p.product_name or 'it'} on {platform.title()}", "ready for you to post",
                              "Posts", "soon", "#marketing"))
    for o, s in _safe("obligations", lambda: _obligations(context, today), []):
        if s["where"] in ("overdue", "upcoming"):
            needs.append(_row(o.title, f"due {s['due']}" if s["due"] else "", "Office",
                              "bad" if s["where"] == "overdue" else "soon", "#office"))
    for f in _safe("festivals", lambda: _festivals(context, today), []):
        deadline = _day(f.deadline)
        if f.status == "interested" and deadline and 0 <= (deadline - today).days <= 14:
            needs.append(_row(f"Apply to {f.name}", f"applications close {f.deadline}", "Events", "soon", "#events"))
    for e in _safe("engagement", lambda: _engagement(context), [])[:5]:
        needs.append(_row(str(e.get("title") or "A customer is waiting on an answer"), str(e.get("where") or ""),
                          "Marketing", "soon", "#marketing"))
    ahead, _past = _safe("markets", lambda: _markets(context, today), ([], []))
    soon = [m for m in ahead if _day(m.date) and (_day(m.date) - today).days <= 7]
    for m in soon:
        needs.append(_row(f"{m.place or 'Market'} on {m.date}", "get the booth ready", "Events", "", "#events"))
    sales = _safe("sales", lambda: _sales(context, today), [])
    week = sum(s["amount"] for s in sales if (today - s["date"]).days < 7)
    return _tab("today", [_num(_money(week), "Sold This Week", "ok"), _num(money_month, "In This Month"),
                          _num(len(needs), "Need You", "bad" if needs else "ok")],
                [], [_list("Needs You", needs, "Nothing needs you right now."),
                     _list("What My Customers Are Saying", _safe("customers saying", lambda: _saying(context, today), []),
                           "Nothing from customers in the last two weeks. Comments, reviews and emails show here once "
                           "Facebook, Instagram, Etsy or your email are connected.")],
                ["What should I make next?", "How did this week go?", "Anything I need to do today?",
                 "What are customers saying?"])


def _make(context, today: date) -> dict:
    """Make: what to make next, builds under way, and what's curing or drying."""
    from core import make_next

    ranked = _safe("make next", lambda: make_next.ranked(context, today), [])
    jobs = getattr(context, "jobs", None)
    open_jobs = _safe("jobs", lambda: [j for j in jobs.all_jobs() if j.status not in ("Complete", "Cancelled")],
                      []) if jobs is not None else []
    recipes = getattr(context, "craft_recipes", None)
    count = _safe("recipes", lambda: len(recipes.all_recipes()), 0) if recipes is not None else 0
    low = [r for r in ranked if r.get("low")]
    return _tab("make", [_num(len(open_jobs), "Builds Under Way"), _num(len(low), "Running Low", "bad" if low else ""),
                         _num(count, "Recipes")],
                [_row(f"{r['name']} is running low", f"{r['stock']:g} left") for r in low[:3]],
                [_list("Make Next", [_row(r["name"], f"{r['sold']:g} sold, {r['stock']:g} in stock",
                                          f"{_money(r['per_hour'])}/hr" if r.get("per_hour") else "") for r in ranked[:8]],
                       "Once things sell, what to make next shows here."),
                 _list("Under Way", [_row(j.name, j.status) for j in open_jobs[:8]], "No builds under way.",
                       "workshop.html"),
                 _extras(context, "Curing, Drying, Requests And Wood", ("cure_dry", "maker_requests", "wood_lineage"))],
                ["What should I make next?", "What do I need to make a walnut wand?", "Here's a video, how do I make this?"])


def _stock(context, today: date) -> dict:
    """Stock & Listings: what's in stock, where it's listed, what's out of step, and holds."""
    products = _safe("products", lambda: _products(context), [])
    reminders = _safe("listing reminders", lambda: _reminders(context), [])
    holds = _safe("holds", lambda: _holds(context), [])
    names = {p.product_id: p.name for p in products}
    listed = sum(1 for p in products for listing in p.listings if getattr(listing, "status", "") != "removed")
    return _tab("stock", [_num(sum(p.quantity_in_stock for p in products), "Pieces In Stock"),
                          _num(listed, "Listings"), _num(len(holds), "On Hold")],
                [_row(r.get("message") or "Take a sold listing down", r.get("platform", ""), tone="bad")
                 for r in reminders],
                [_list("Stock", [_row(p.name, ", ".join(sorted({listing.platform for listing in p.listings})) or
                                      "not listed", f"{p.quantity_in_stock:g}") for p in products],
                       "No products yet. Add them in the Workshop.", "workshop.html"),
                 _list("On Hold", [_row(names.get(h.get("product_id"), "A piece"),
                                        f"for {h.get('buyer') or 'a buyer'} until {h.get('until', '')}")
                                   for h in holds], "Nothing on hold.")],
                ["What listings need updating?", "Hold the walnut wand for Pat till Friday", "Sync my Etsy"])


def _sales_tab(context, today: date, money_month: str) -> dict:
    """Sales: this month's money, the best sellers and places, and the end-of-day reports."""
    from core import sales_insights

    sales = _safe("sales", lambda: _sales(context, today), [])
    items = sales_insights.by_item(sales) if sales else []
    places = sales_insights.by_place(sales) if sales else []
    month = [s for s in sales if s["date"].year == today.year and s["date"].month == today.month]
    return _tab("sales", [_num(money_month, "In This Month", "ok"), _num(int(sum(s["pieces"] for s in month)),
                                                                          "Pieces Sold This Month"),
                          _num(places[0]["place"] if places else "—", "Best Place")],
                [_row(i) for i in (sales_insights.ideas(sales, today) if sales else [])[:3]],
                [_list("Best Sellers (Last Year)", [_row(i["item"], f"best at {i['best_place']}, in "
                                                    f"{MONTHS[i['best_month']]}", _money(i["money"])) for i in items[:8]],
                       "No sales yet. They come in from Etsy, Square or what you tell me."),
                 _list("Where It Sells", [_row(p["place"], f"{p['days']} day(s)", f"{_money(p['per_day'])}/day")
                                          for p in places[:8]], "No places yet."),
                 _extras(context, "Profit, Shops And Classes", ("channel_profit", "consignment", "maker_classes"))],
                ["End of day: 2 spoons 50 cash, walnut wand 40", "How did the market go?", "What sells best where?"])


def _marketing(context, today: date) -> dict:
    """Marketing: the content library (Upload Media for Content: a folder per craft), Content Awaiting Approval,
    Posts (each with where it went, its numbers and the sales after, `_post_rows`), the channels, and what customers
    are saying (`customers`: each waiting message, for Draft Reply and Done)."""
    from core import content_library

    folders = _safe("content folders", lambda: content_library.folders(context), [])
    crafts = [{"product_id": p.product_id, "name": p.name} for p in _safe("products", lambda: _products(context), [])]
    queue = _safe("publish queue", lambda: _queue(context), None)
    waiting = _safe("drafts", queue.waiting, []) if queue is not None else []
    handed = _safe("packages", queue.handed_over, []) if queue is not None else []
    posted = [p for p in (_safe("posts", queue.all, []) if queue is not None else []) if p.status == "published"]
    talk = _safe("engagement", lambda: _engagement(context), [])
    items = sum(f["photos"] + f["videos"] for f in folders)
    rows = [_row(f"{p.product_name or 'A post'}", ", ".join(p.platforms), "Waiting for your yes", "soon")
            for p in waiting] + [_row(f"{p.product_name or 'A post'} on {platform.title()}", "ready for you to post",
                                      "Post it", "soon") for p, platform in handed]
    return _tab("marketing", [_num(items, "Photos & Clips"), _num(len(waiting) + len(handed), "Posts Waiting",
                                                                  "soon" if waiting or handed else ""),
                              _num(len(posted), "Posts")],
                [_row(str(e.get("title") or "A customer is waiting"), str(e.get("where") or ""), tone="soon")
                 for e in talk[:3]],
                [_list("Content Awaiting Approval", rows,
                       "Nothing waiting for your yes. Open a craft's folder and press Make A Post."),
                 _list("Posts", _safe("post results", lambda: _post_rows(context, today), []),
                       "Nothing posted yet. Each post shows here with where it went, its numbers and the sales after."),
                 _extras(context, "Campaigns And Brand", ("maker_marketing", "brand_kit"))],
                ["Make a stock photo with a white background", "Make a reel from this clip", "Any posts to approve?",
                 "What are customers saying?"],
                content={"folders": folders, "crafts": crafts, "max_mb": content_library.MAX_BYTES // (1024 * 1024),
                         "shared": _safe("shared photos", lambda: _shared(context), [])},
                customers=talk,
                connections=_connections(context))


def _events(context, today: date) -> dict:
    """Events: market days and festivals coming, festival finds, and past days."""
    ahead, past = _safe("markets", lambda: _markets(context, today), ([], []))
    fests = _safe("festivals", lambda: _festivals(context, today), [])
    applied = [f for f in fests if f.status in ("applied", "accepted")]
    finds = [f for f in fests if f.status in ("new", "interested")]
    deadlines = [f for f in fests if f.status == "interested" and _day(f.deadline)
                 and 0 <= (_day(f.deadline) - today).days <= SOON_DAYS]
    return _tab("events", [_num(len(ahead), "Market Days Ahead"), _num(len(applied), "Applied Or Accepted"),
                           _num(len(deadlines), "Deadlines Soon", "soon" if deadlines else "")],
                [_row(f"Apply to {f.name}", f"closes {f.deadline}", tone="soon") for f in deadlines],
                [_list("Coming Up", [_row(m.place or "Market", m.date, m.status) for m in ahead]
                       + [_row(f.name, f"{f.start} · {f.town}, {f.state}".strip(" ·,"), f.status) for f in applied],
                       "Nothing on the calendar. Share an event page and say \"we're going\"."),
                 _list("Finds", [_row(f.name, f"{f.start or 'date not listed'} · {f.town or ''} {f.state or ''}"
                                      f"{' · ' + format(f.distance, '.0f') + ' mi' if f.distance is not None else ''}",
                                      f.source_name) for f in finds[:10]],
                       "No finds yet. Turn on the festival finder: \"turn on the festival finder\"."),
                 _list("Past Days", [_row(m.place or "Market", m.date, m.status) for m in past[:6]], "No days yet."),
                 _extras(context, "Lessons From Past Days", ("event_debrief",))],
                ["Find festivals near me", "Any vendor deadlines coming up?", "We're selling at this one"])


def _stats(context, today: date) -> dict:
    """Statistics: each site's own picture (By Site, `_sites`), then when it sells (months, weekdays, seasons) over
    the last year."""
    from core import sales_insights

    sales = _safe("sales", lambda: _sales(context, today), [])
    times = sales_insights.by_time(sales) if sales else {"months": {}, "weekdays": {}, "seasons": {}}
    total = sum(s["amount"] for s in sales)
    best_month = max(times["months"], key=times["months"].get) if times["months"] else 0
    best_day = max(times["weekdays"], key=times["weekdays"].get) if times["weekdays"] else None
    return _tab("stats", [_num(_money(total), "Last 12 Months", "ok"),
                          _num(MONTHS[best_month] if best_month else "—", "Best Month"),
                          _num(WEEKDAYS[best_day] if best_day is not None else "—", "Best Weekday")],
                [],
                [_list("By Site", _safe("sites", lambda: _sites(context, today), []), "Nothing yet."),
                 _list("By Month", [_row(MONTHS[m], "", _money(v)) for m, v in sorted(times["months"].items())],
                       "No sales yet."),
                 _list("By Weekday", [_row(WEEKDAYS[d], "", _money(v)) for d, v in sorted(times["weekdays"].items())],
                       "No sales yet."),
                 _list("By Season", [_row(k.title(), "", _money(v)) for k, v in times["seasons"].items()],
                       "No sales yet."),
                 _extras(context, "Experiments And Seasons", ("maker_experiments", "maker_trends"))],
                ["When does it sell best?", "What sells best where?", "Ideas to sell more"],
                chart={"months": [{"label": MONTHS[m], "value": round(times["months"].get(m, 0.0), 2)}
                                  for m in range(1, 13)]})


def _office(context, today: date, dash: Optional[dict]) -> dict:
    """Office: money, mileage, insurance, compliance and the set-aside for taxes."""
    obligations = _safe("obligations", lambda: _obligations(context, today), [])

    def miles() -> str:
        """His business miles this year, said."""
        from core.business_use import say_business_miles

        return say_business_miles(context, today.year)

    def tax() -> str:
        """The set-aside for taxes, said."""
        from core.tax_setaside import say

        return say(context, today)

    def policies() -> list:
        """His insurance policies, as rows."""
        from core.insurance import insurance_page

        page = insurance_page(context, today)
        return [_row(p.get("name") or p.get("kind") or "Policy", p.get("kind", ""),
                     f"renews {p['renews']}" if p.get("renews") else "") for p in page.get("policies", [])]

    overdue = [o for o, s in obligations if s["where"] == "overdue"]
    return _tab("office", [_num(dash["month"]["net"] if dash else "—", "Net This Month"),
                           _num(dash["year"]["net"] if dash else "—", "Net This Year"),
                           _num(len(overdue), "Overdue", "bad" if overdue else "ok")],
                [_row(o.title, "overdue", tone="bad") for o in overdue],
                [_list("Compliance", [_row(o.title, o.authority, s["due"] or s["where"],
                                           "bad" if s["where"] == "overdue" else "") for o, s in obligations[:10]],
                       "No licences or filings tracked. Ask: \"what licences do I need?\"", "obligations.html"),
                 _list("Insurance", _safe("insurance", policies, []),
                       "No policies yet. A maker at events usually needs general liability.", "insurance.html"),
                 _list("Mileage & Taxes", [_row(_safe("miles", miles, "Mileage isn't set up.")),
                                           _row(_safe("tax", tax, "Tax set-aside isn't set up."))], ""),
                 _list("Money", [_row(s["category"], "", s["amount"]) for s in (dash or {}).get("spending", [])],
                       "Tag income and expenses to the business in Money.", "money.html"),
                 _extras(context, "Your Hours", ("maker_balance",))],
                ["How much should I set aside for taxes?", "How many business miles this year?",
                 "What licences do I need?"])


def desk(context, entity_id: str = "", today: Optional[date] = None) -> dict:
    """The Maker Desk: {id, name, type, choose, tabs: [each tab's {id, title, numbers, attention, lists, ask},
    Marketing's also content and connections, Statistics' a chart]}. `entity_id` is his business in Money (its name and
    money); without one, his only business is used, and with several `choose` lists them ({id, name}) for the page to
    ask; with none the desk still shows the shop."""
    today = today or date.today()
    choose = []
    if not entity_id:  # opened with no business named (the phone's business icon): his only one, else he picks
        found = _safe("businesses", lambda: [{"id": e.entity_id, "name": e.name}
                                             for e in context.budget.all_business_entities()], [])
        if len(found) == 1:
            entity_id = found[0]["id"]
        else:
            choose = found

    def dashboard():
        """The business's money (core/web_businesses)."""
        from core.web_businesses import business_dashboard

        return business_dashboard(context, entity_id, today) if entity_id else None

    dash = _safe("money", dashboard, None)
    money_month = dash["month"]["income"] if dash else "—"
    return {"id": entity_id, "name": dash["name"] if dash else "Maker Desk", "type": dash["type"] if dash else "",
            "choose": choose,
            "generated": datetime.now().isoformat(timespec="seconds"),
            "tabs": [_today(context, today, money_month), _make(context, today), _stock(context, today),
                     _sales_tab(context, today, money_month), _marketing(context, today), _events(context, today),
                     _stats(context, today), _office(context, today, dash)]}

