"""
core.maker_desk
=================

The Maker Desk (docs/future/MAKER_BUSINESS_OS_PLAN.md section 7; Zac, 2026-12-09: "these different tools and processes
should have a sophisticated organization in the [his business] dashboard"): one maker business's whole
working screen, laid out after his approved concept pictures (2026-12-10) in seven tabs: Today, Make, Products, Sell,
Marketing, Events and Business (Analytics, Finances and Reports).

How: `desk(context, entity_id, days=30)` assembles every tab here in core (the page, web/maker.html, only draws it;
served as /api/maker/{entity_id}?days=). Every tab has the same base shape: three numbers, what needs attention, lists,
and things to ask MIA, plus its own cards: Today's greeting, Needs Your Attention, Your Workshop and MIA's Suggestion;
Make's build cards (`projects`) and sub-tabs (`sub`); the product cards and filters on Products; the event cards on
Events; and Business's analytics for the chosen range (each number against the period before it, only when that period
had something). The one Needs You list lives on Today; each other tab's attention is only its own. Each piece is read
through `_safe`, so a part of the business that isn't set up (no Etsy, no festival finder yet) leaves its rows out
instead of breaking the page. Nothing here changes anything: every button on the page is an action (core/actions.py),
a question to MIA, or an upload to the content library.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta
from typing import Callable, Optional

from core.logger import get_logger

log = get_logger(__name__)

TABS = (("today", "Today"), ("make", "Make"), ("products", "Products"), ("sell", "Sell"),
        ("marketing", "Marketing"), ("events", "Events"), ("business", "Business"))
SOON_DAYS = 30  # how far ahead Today and Events look
MONTHS = ("", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
SAYING_DAYS, SAYING_ROWS = 14, 6  # Today's "What My Customers Are Saying": the last two weeks, six at most
POST_ROWS = 10  # the posts listed on Marketing
LOW_STOCK = 2  # a product with 1 to this many pieces left is low on stock
RANGES = (7, 30, 90, 365)  # the Analytics range picker's choices, in days
DEFAULT_DAYS = 30
WEEKLY_OVER = 90  # a range longer than this is charted by week, not by day
ACTIVITY_ROWS, INSIGHTS, TOP_PRODUCTS = 8, 3, 5
CHANNEL_NAMES = {"Etsy": "Etsy", "markets": "Markets & Square", "custom orders": "Custom Orders",
                 "direct sales": "Direct"}  # core/channel_profit's channels, as the page names them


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


def _change(now: float, before: float) -> Optional[dict]:
    """Pure logic. How `now` compares with `before` as {text ("↑ 12%"), dir (up, down or flat)}; None when there was
    nothing before to compare with (no percent is ever made up from zero)."""
    if not before or before <= 0:
        return None
    pct = round(100 * (now - before) / before)
    if pct > 0:
        return {"text": f"↑ {pct}%", "dir": "up"}
    if pct < 0:
        return {"text": f"↓ {abs(pct)}%", "dir": "down"}
    return {"text": "same", "dir": "flat"}


def _num(n, t: str, tone: str = "", change: Optional[dict] = None) -> dict:
    """One of a tab's three numbers, with how it compares with the period before when that's known."""
    out = {"n": str(n), "t": t, "tone": tone}
    if change:
        out["change"] = change
    return out


def _row(title: str, sub: str = "", right: str = "", tone: str = "", link: str = "", lines: Optional[list] = None,
         note: bool = False) -> dict:
    """One row of a list: `lines` are more lines under its sub (a post's sites, a site's numbers); a `note` is a
    sentence of help or summary, drawn as plain text rather than a row's bold title."""
    return {"title": title, "sub": sub, "right": right, "tone": tone, "link": link, "lines": list(lines or []),
            "note": note}


def _tab(tab_id: str, numbers: list, attention: list, lists: list, ask: list, **extra) -> dict:
    """A tab in the shape every tab has (its own cards in `extra`)."""
    title = dict(TABS)[tab_id]
    return {"id": tab_id, "title": title, "numbers": numbers[:3], "attention": attention, "lists": lists,
            "ask": ask, **extra}


def _list(title: str, rows: list, empty: str, link: str = "") -> dict:
    """A titled list, with what it says when it's empty."""
    return {"title": title, "rows": rows, "empty": empty, "link": link}


def _sub(sub_id: str, title: str, lists: list) -> dict:
    """One of a tab's sub-tabs (Make's Projects, Business's Finances): its own lists."""
    return {"id": sub_id, "title": title, "lists": lists}


def _day(iso: str) -> Optional[date]:
    """A YYYY-MM-DD day, or None."""
    try:
        return date.fromisoformat(str(iso)[:10])
    except ValueError:
        return None


def _nice_day(d: Optional[date]) -> str:
    """Pure logic. A day as the cards say it ("Sat, Dec 13"); "" for none."""
    return f"{WEEKDAYS[d.weekday()]}, {MONTHS[d.month]} {d.day}" if d else ""


def _ago(when: Optional[date], today: date) -> str:
    """Pure logic. How long ago a day was ("today", "yesterday", "3 days ago", "Nov 9")."""
    if when is None:
        return ""
    days = (today - when).days
    if days <= 0:
        return "today"
    if days == 1:
        return "yesterday"
    return f"{days} days ago" if days < 14 else f"{MONTHS[when.month]} {when.day}"


def _sentence(text: str) -> str:
    """Pure logic. Text with its first letter capital ("custom orders bring..." starts a card as "Custom orders...")."""
    text = str(text or "").strip()
    return text[:1].upper() + text[1:]


def _count(x: float) -> str:
    """Pure logic. A whole count with thousands marked ("1,240")."""
    return f"{int(round(x)):,}"


# ------------------------------------------------------------------ the pieces


def _products(context) -> list:
    """His products ([] without the shop)."""
    products = getattr(context, "products", None)
    return list(products.all_products()) if products is not None else []


def _sales(context, today: date, days: int = 365) -> list:
    """The sales rows of the last `days` (core/sales_insights.rows)."""
    from core import sales_insights

    return sales_insights.rows(context, today, days)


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


def _covers(context) -> dict:
    """Each product's cover photo address from the content library (core/content_library.folders): {product_id: url}."""
    from core import content_library

    return {f["product_id"]: f["cover"] for f in content_library.folders(context) if f.get("cover")}


def _open_jobs(context) -> list:
    """Builds under way (not Complete or Cancelled), the most recently touched first."""
    jobs = getattr(context, "jobs", None)
    if jobs is None:
        return []
    found = [j for j in jobs.all_jobs() if j.status not in ("Complete", "Cancelled")]
    return sorted(found, key=lambda j: str(j.updated_at or j.created_at or ""), reverse=True)


def _project(context, job, covers: dict) -> dict:
    """One build as a card: {id, name, status, recipe (its name, "" when the build is named the same), steps [{index, text, done}], done, total, progress (percent, None
    without a recipe's steps), next (the first step not done), cover (its product's photo, "" none)}."""
    recipes = getattr(context, "craft_recipes", None)
    recipe = recipes.get_recipe(job.recipe_id) if recipes is not None and job.recipe_id else None
    steps = recipe.step_list if recipe is not None else []
    done = set(job.steps_done or [])
    ticked = sum(1 for i in range(len(steps)) if i in done)
    return {"id": job.job_id, "name": job.name, "status": job.status,
            "recipe": recipe.name if recipe and recipe.name.lower() != job.name.lower() else "",
            "steps": [{"index": i, "text": s, "done": i in done} for i, s in enumerate(steps)],
            "done": ticked, "total": len(steps),
            "progress": round(100 * ticked / len(steps)) if steps else None,
            "next": next((s for i, s in enumerate(steps) if i not in done), ""),
            "cover": covers.get(recipe.product_id, "") if recipe is not None and recipe.product_id else ""}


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


def _stock_state(stock: float) -> str:
    """Pure logic. "out" with none left, "low" with 1 to LOW_STOCK, else "in"."""
    if stock <= 0:
        return "out"
    return "low" if stock <= LOW_STOCK else "in"


# ------------------------------------------------------------------ the tabs


def _needs(context, today: date) -> list:
    """The one Needs You list: listings to take down, posts to approve, packages to post, deadlines, events coming,
    comments waiting; each links to the tab it's done on."""
    needs = []
    for r in _safe("listing reminders", lambda: _reminders(context), []):
        needs.append(_row(r.get("message") or "Take a sold listing down", r.get("platform", ""), "Listings",
                          "bad", "#sell"))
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
            needs.append(_row(o.title, f"due {s['due']}" if s["due"] else "", "Business",
                              "bad" if s["where"] == "overdue" else "soon", "#business"))
    for f in _safe("festivals", lambda: _festivals(context, today), []):
        deadline = _day(f.deadline)
        if f.status == "interested" and deadline and 0 <= (deadline - today).days <= 14:
            needs.append(_row(f"Apply to {f.name}", f"applications close {f.deadline}", "Events", "soon", "#events"))
    for e in _safe("engagement", lambda: _engagement(context), [])[:5]:
        needs.append(_row(str(e.get("title") or "A customer is waiting on an answer"), str(e.get("where") or ""),
                          "Marketing", "soon", "#marketing"))
    ahead, _past = _safe("markets", lambda: _markets(context, today), ([], []))
    for m in ahead:
        if _day(m.date) and (_day(m.date) - today).days <= 7:
            needs.append(_row(f"{m.place or 'Market'} on {m.date}", "get the booth ready", "Events", "", "#events"))
    return needs


def _greeting(now: datetime) -> dict:
    """Pure logic. Today's greeting: {hello ("Good morning!"), date ("Thursday, Dec 10, 2026"), line}."""
    hello = "Good morning!" if now.hour < 12 else "Good afternoon!" if now.hour < 17 else "Good evening!"
    return {"hello": hello, "date": f"{now.strftime('%A')}, {MONTHS[now.month]} {now.day}, {now.year}",
            "line": "Here's what's happening in your shop."}


def _suggestion(context, today: date, sales: list, products: list) -> dict:
    """MIA's Suggestion: the first idea the sales name (core/sales_insights.ideas), else a plain line from what's
    really there (a product running low, a market day close, no products yet), with the question the Ask MIA button
    puts to her: {text, ask}."""
    from core import sales_insights

    found = sales_insights.ideas(sales, today) if sales else []
    if found:
        return {"text": _sentence(found[0]), "ask": "Ideas to sell more"}
    low = sorted((p for p in products if _stock_state(float(p.quantity_in_stock or 0)) == "low"),
                 key=lambda p: p.quantity_in_stock)
    if low:
        p = low[0]
        return {"text": f"{p.name} is down to {float(p.quantity_in_stock):g}. A small batch now keeps it on the shelf.",
                "ask": "What should I make next?"}
    ahead, _past = _safe("markets", lambda: _markets(context, today), ([], []))
    close = [m for m in ahead if _day(m.date) and (_day(m.date) - today).days <= 14]
    if close:
        m = close[0]
        return {"text": f"{m.place or 'Your market day'} is {_nice_day(_day(m.date))}. Now is a good time to check "
                        "what you're bringing.", "ask": "Get me ready for the market"}
    if not products:
        return {"text": "Add your first product in the Workshop and I'll keep its stock, sales and posts together.",
                "ask": "How do I add a product?"}
    return {"text": "Tell me the day's sales when you're done and I'll keep the numbers and spot what sells.",
            "ask": "How did this week go?"}


def _today(context, today: date, now: datetime) -> dict:
    """Today: the greeting, three numbers (this week's sales against the week before, pieces ready, what needs him),
    Needs Your Attention (`needs`, the whole list; the page shows the first few), Your Workshop (the build touched
    last, `workshop`), MIA's Suggestion, and What My Customers Are Saying (`_saying`)."""
    needs = _needs(context, today)
    sales = _safe("sales", lambda: _sales(context, today), [])
    week = sum(s["amount"] for s in sales if (today - s["date"]).days < 7)
    before = sum(s["amount"] for s in sales if 7 <= (today - s["date"]).days < 14)
    products = _safe("products", lambda: _products(context), [])
    ready = sum(max(0.0, float(p.quantity_in_stock or 0)) for p in products)
    jobs = _safe("jobs", lambda: _open_jobs(context), [])
    covers = _safe("covers", lambda: _covers(context), {}) if jobs else {}
    workshop = _project(context, jobs[0], covers) if jobs else None
    return _tab("today", [_num(_money(week), "This Week", "ok", _change(week, before)),
                          _num(f"{ready:g}", "Items Ready"),
                          _num(len(needs), "To Do", "bad" if needs else "ok")],
                [], [_list("What My Customers Are Saying", _safe("customers saying", lambda: _saying(context, today), []),
                           "Nothing from customers in the last two weeks. Comments, reviews and emails show here once "
                           "Facebook, Instagram, Etsy or your email are connected.")],
                ["What should I make next?", "How did this week go?", "Anything I need to do today?",
                 "What are customers saying?"],
                greeting=_greeting(now), needs=needs, needs_empty="Nothing needs you right now.",
                workshop=workshop,
                workshop_empty="Nothing on the bench. Start a build from a recipe in the Workshop, or ask "
                               "“what should I make next?”",
                suggestion=_safe("suggestion", lambda: _suggestion(context, today, sales, products),
                                 {"text": "", "ask": "How did this week go?"}))


def _make(context, today: date) -> dict:
    """Make: Projects (each build under way as a card with its recipe's steps ticked, progress and what's next, then
    what to make next), Recipes (his recipe cards), Materials (materials at their reorder level and products running
    low), and below them what's curing or drying, requests and wood notes."""
    from core import make_next

    ranked = _safe("make next", lambda: make_next.ranked(context, today), [])
    jobs = _safe("jobs", lambda: _open_jobs(context), [])
    covers = _safe("covers", lambda: _covers(context), {}) if jobs else {}
    projects = [_project(context, j, covers) for j in jobs]
    book = getattr(context, "craft_recipes", None)
    recipes = _safe("recipes", book.all_recipes, []) if book is not None else []
    materials = getattr(context, "materials", None)
    restock = _safe("materials", materials.materials_needing_restock, []) if materials is not None else []
    low = [r for r in ranked if r.get("low")]
    return _tab("make", [_num(len(projects), "Builds Under Way"),
                         _num(len(low) + len(restock), "Running Low", "bad" if low or restock else ""),
                         _num(len(recipes), "Recipes")],
                [_row(f"{r['name']} is running low", f"{r['stock']:g} left") for r in low[:3]],
                [_extras(context, "Curing, Drying, Requests And Wood", ("cure_dry", "maker_requests", "wood_lineage"))],
                ["What should I make next?", "What do I need to make a walnut wand?", "Here's a video, how do I make this?"],
                projects=projects,
                projects_empty="No builds under way. Start one from a recipe in the Workshop.",
                sub=[_sub("projects", "Projects", [
                         _list("Make Next", [_row(r["name"], f"{r['sold']:g} sold, {r['stock']:g} in stock",
                                                  f"{_money(r['per_hour'])}/hr" if r.get("per_hour") else "")
                                             for r in ranked[:8]],
                               "Once things sell, what to make next shows here.")]),
                     _sub("recipes", "Recipes", [
                         _list("Your Recipes",
                               [_row(r.name, " · ".join(x for x in (r.category, f"{len(r.step_list)} steps"
                                                                    if r.step_list else "",
                                                                    f"about {r.est_hours:g} h" if r.est_hours else "")
                                                        if x), _money(r.price) if r.price else "")
                                for r in sorted(recipes, key=lambda r: r.name.lower())],
                               "No recipes yet. Write your first one in the Workshop.", "workshop.html")]),
                     _sub("materials", "Materials", [
                         _list("Running Low", [_row(m.name, f"{m.quantity_on_hand:g} {m.unit} left".replace("  ", " "),
                                                    f"reorder at {m.reorder_threshold:g}", "bad")
                                               for m in restock],
                               "No material is at its reorder level.", "workshop.html"),
                         _list("Products To Make More Of", [_row(r["name"], f"{r['stock']:g} left", tone="soon")
                                                            for r in low],
                               "Nothing is selling faster than you have it.")])])


def _products_tab(context, today: date) -> dict:
    """Products: a card per product (its cover photo, price, stock and where it's listed), the filters All, In Stock,
    Low Stock and Out Of Stock with their counts, and the pieces on hold."""
    products = _safe("products", lambda: _products(context), [])
    covers = _safe("covers", lambda: _covers(context), {}) if products else {}
    holds = _safe("holds", lambda: _holds(context), [])
    names = {p.product_id: p.name for p in products}
    cards = []
    for p in sorted(products, key=lambda p: p.name.lower()):
        stock = max(0.0, float(p.quantity_in_stock or 0))
        state = _stock_state(stock)
        where = sorted({listing.platform for listing in p.listings if getattr(listing, "status", "") != "removed"})
        cards.append({"id": p.product_id, "name": p.name, "price": _money(p.base_price) if p.base_price else "",
                      "stock": stock, "state": state,
                      "stock_label": {"out": "Out of stock", "low": f"Low: {stock:g} left"}.get(state, f"{stock:g} in stock"),
                      "where": ", ".join(where) or "Not listed", "cover": covers.get(p.product_id, "")})
    count = lambda s: sum(1 for c in cards if c["state"] == s)  # noqa: E731
    low_or_out = count("low") + count("out")
    return _tab("products", [_num(f"{sum(c['stock'] for c in cards):g}", "Pieces In Stock"),
                             _num(len(cards), "Products"),
                             _num(low_or_out, "Low Or Out", "bad" if low_or_out else "ok")],
                [],
                [_list("On Hold", [_row(names.get(h.get("product_id"), "A piece"),
                                        f"for {h.get('buyer') or 'a buyer'} until {h.get('until', '')}")
                                   for h in holds], "Nothing on hold.")],
                ["Hold the walnut wand for Pat till Friday", "What's running low?", "What should I make next?"],
                products=cards, products_empty="No products yet. Add them in the Workshop.",
                filters=[{"id": "all", "title": "All", "count": len(cards)},
                         {"id": "in", "title": "In Stock", "count": count("in")},
                         {"id": "low", "title": "Low Stock", "count": count("low")},
                         {"id": "out", "title": "Out Of Stock", "count": count("out")}])


def _sell(context, today: date, dash: Optional[dict], money_month: str) -> dict:
    """Sell: listings to take down or update, orders and quotes for this business, the Square end-of-day hint, Where
    It Sells, Best Sellers, and the profit, consignment and classes notes."""
    from core import sales_insights

    sales = _safe("sales", lambda: _sales(context, today), [])
    items = sales_insights.by_item(sales) if sales else []
    places = sales_insights.by_place(sales) if sales else []
    month = [s for s in sales if s["date"].year == today.year and s["date"].month == today.month]
    reminders = _safe("listing reminders", lambda: _reminders(context), [])
    products = _safe("products", lambda: _products(context), [])
    listed = sum(1 for p in products for listing in p.listings if getattr(listing, "status", "") != "removed")
    orders = [o for o in (dash or {}).get("orders", []) if o.get("status") not in ("Delivered", "Cancelled")]
    quotes = [q for q in (dash or {}).get("quotes", []) if q.get("status") in ("Draft", "Sent")]
    return _tab("sell", [_num(money_month, "In This Month", "ok"),
                         _num(f"{sum(s['pieces'] for s in month):g}", "Pieces Sold This Month"),
                         _num(listed, "Listings")],
                [_row(r.get("message") or "Take a sold listing down", r.get("platform", ""), tone="bad")
                 for r in reminders],
                [_list("Orders & Quotes",
                       [_row(o["title"], " · ".join(x for x in (o.get("customer"), f"due {o['due']}" if o.get("due")
                                                                else "") if x),
                             o["status"], "bad" if o.get("overdue") else "") for o in orders[:6]]
                       + [_row(q["title"], f"quote · {q.get('customer') or 'no customer yet'}", q["status"], "soon")
                          for q in quotes[:4]],
                       "No open orders or quotes.", "business.html"),
                 _list("End Of A Market Day", [_row("Send the day's Square export, or just say what sold: “End of day: "
                                                    "2 spoons 50 cash, walnut wand 40”.", note=True)], ""),
                 _list("Where It Sells", [_row(_sentence(p["place"]), f"{p['days']} day(s)", f"{_money(p['per_day'])}/day")
                                          for p in places[:8]], "No places yet."),
                 _list("Best Sellers (Last Year)", [_row(i["item"], f"best at {i['best_place']}, in "
                                                    f"{MONTHS[i['best_month']]}", _money(i["money"])) for i in items[:8]],
                       "No sales yet. They come in from Etsy, Square or what you tell me."),
                 _extras(context, "Profit, Shops And Classes", ("channel_profit", "consignment", "maker_classes"))],
                ["End of day: 2 spoons 50 cash, walnut wand 40", "What listings need updating?", "Sync my Etsy",
                 "What sells best where?"])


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


def _lessons(context, place: str) -> list:
    """What he kept from his last days at this place (core/event_debrief.lessons_for), [] for none."""
    from core import event_debrief

    return list(event_debrief.lessons_for(context, place))[:4] if place else []


def _events(context, today: date) -> dict:
    """Events: a card per event coming (market days ahead, festivals applied to or accepted): when, where, its state,
    what he's bringing (the market day's own record) and his lessons from that place last time, never a made-up
    checklist; then the festival finds and the past days."""
    ahead, past = _safe("markets", lambda: _markets(context, today), ([], []))
    fests = _safe("festivals", lambda: _festivals(context, today), [])
    applied = [f for f in fests if f.status in ("applied", "accepted")]
    finds = [f for f in fests if f.status in ("new", "interested")]
    deadlines = [f for f in fests if f.status == "interested" and _day(f.deadline)
                 and 0 <= (_day(f.deadline) - today).days <= SOON_DAYS]
    recipes = getattr(context, "craft_recipes", None)

    def bringing(m) -> list:
        """What the market day's record says he's taking ("6 × Walnut wand")."""
        out = []
        for recipe_id, n in (m.brought or {}).items():
            r = recipes.get_recipe(recipe_id) if recipes is not None else None
            out.append(f"{float(n):g} × {r.name if r else 'something'}")
        return out

    cards = [{"name": m.place or "Market day", "when": _nice_day(_day(m.date)) or m.date, "date": m.date,
              "where": "", "status": "Open" if m.status == "open" else m.status.title(), "kind": "Market day",
              "bringing": _safe("brought", lambda m=m: bringing(m), []),
              "lessons": _safe("lessons", lambda m=m: _lessons(context, m.place), [])} for m in ahead]
    cards += [{"name": f.name, "when": " to ".join(x for x in (_nice_day(_day(f.start)), _nice_day(_day(f.end))
                                                               if f.end and f.end != f.start else "") if x)
               or "date not listed", "date": f.start,
               "where": ", ".join(x for x in (f.venue, f.town, f.state) if x), "status": f.status.title(),
               "kind": f.kind or "Festival", "bringing": [], "link": f.link or f.apply_link or "",
               "lessons": _safe("lessons", lambda f=f: _lessons(context, f.name), [])} for f in applied]
    cards.sort(key=lambda c: c["date"] or "9999")
    return _tab("events", [_num(len(ahead), "Market Days Ahead"), _num(len(applied), "Applied Or Accepted"),
                           _num(len(deadlines), "Deadlines Soon", "soon" if deadlines else "")],
                [_row(f"Apply to {f.name}", f"closes {f.deadline}", tone="soon") for f in deadlines],
                [_list("Finds", [_row(f.name, f"{f.start or 'date not listed'} · {f.town or ''} {f.state or ''}"
                                      f"{' · ' + format(f.distance, '.0f') + ' mi' if f.distance is not None else ''}",
                                      f.source_name) for f in finds[:10]],
                       "No finds yet. Turn on the festival finder: \"turn on the festival finder\"."),
                 _list("Past Days", [_row(m.place or "Market", m.date, m.status) for m in past[:6]], "No days yet."),
                 _extras(context, "Lessons From Past Days", ("event_debrief",))],
                ["Find festivals near me", "Any vendor deadlines coming up?", "We're selling at this one"],
                events=cards,
                events_empty="Nothing on the calendar. Share an event page and say “we're going”, or press New Event.",
                new_event="We're going to ")


# ------------------------------------------------------------------ Business: analytics


def _period(rows: list, today: date, days: int) -> tuple[list, list]:
    """Pure logic. (rows in the last `days` up to today, rows in the `days` before that), by each row's `date`."""
    now = [r for r in rows if 0 <= (today - r["date"]).days < days]
    before = [r for r in rows if days <= (today - r["date"]).days < 2 * days]
    return now, before


def _series(rows: list, today: date, days: int) -> dict:
    """Pure logic. The Sales Overview chart: this period's and the previous one's money a point each (a day, or a week
    for a range over WEEKLY_OVER days), oldest first, with each point's label from this period."""
    step = 7 if days > WEEKLY_OVER else 1
    points = -(-days // step)
    now, before = [0.0] * points, [0.0] * points
    for r in rows:
        back = (today - r["date"]).days
        if 0 <= back < days:
            now[points - 1 - back // step] += r["amount"]
        elif days <= back < 2 * days:
            i = points - 1 - (back - days) // step
            if 0 <= i < points:
                before[i] += r["amount"]
    labels = []
    for i in range(points):
        d = today - timedelta(days=(points - 1 - i) * step)
        labels.append(f"{MONTHS[d.month]} {d.day}")
    return {"labels": labels, "now": [round(x, 2) for x in now], "before": [round(x, 2) for x in before],
            "by": "week" if step == 7 else "day", "top": round(max(now + before + [0.0]), 2),
            "top_text": _money(max(now + before + [0.0]))}


def _net(context, rows: list) -> Optional[float]:
    """Pure assembly. What was kept from these sale rows (core/channel_profit): the money less fees, materials and the
    booth and gas of the market days among them; None when any sale's materials cost isn't known (never guessed)."""
    from core import channel_profit

    if any(r["materials"] is None for r in rows):
        return None
    r, _typical = channel_profit.rates(context)
    t = channel_profit.tally(rows, r)
    booth = gas = 0.0
    for market_id, place, year in {(s["market_id"], s["place"], s["date"].year) for s in rows
                                   if s["channel"] == channel_profit.MARKET}:
        c = channel_profit.event_costs(context, market_id, place, year)
        booth += c["booth"]
        gas += c["gas"] or 0
    return channel_profit.profit_of(t, booth, gas)


def _reach(context, today: date, days: int) -> tuple[Optional[float], Optional[float]]:
    """(people reached by his posts in the period, in the period before), from the posts' own numbers
    (core/post_results); None for a period with no post that has a reach."""
    from core import post_results

    now = before = None
    for r in post_results.rows(context, today):
        reach = post_results.reach_of(r["numbers"])
        if reach is None:
            continue
        back = (today - r["at"].date()).days
        if 0 <= back < days:
            now = (now or 0.0) + reach
        elif days <= back < 2 * days:
            before = (before or 0.0) + reach
    return now, before


def _activity(context, today: date, sales: list) -> list:
    """Recent Activity: sales, new orders, customer comments and posts that went out, newest first, ACTIVITY_ROWS at
    most: {kind, title, sub, right, when}."""
    from core import engagement, post_results

    found = []  # (sort key, row)
    for s in sales:
        found.append((s["date"].isoformat(), {"kind": "sale", "title": f"Sale: {s['item']}", "sub": _sentence(s["place"]),
                                              "right": _money(s["amount"]), "when": _ago(s["date"], today)}))
    book = getattr(context, "business", None)
    for o in getattr(book, "orders", []) or []:
        when = _day(o.created_at or "")
        if when and (today - when).days <= SOON_DAYS:
            found.append((str(o.created_at), {"kind": "order", "title": f"New order: {o.title}", "sub": o.status,
                                              "right": _money(o.price) if o.price else "",
                                              "when": _ago(when, today)}))
    for item in _safe("engagement", lambda: engagement.store_for(context).all(), [])[:ACTIVITY_ROWS]:
        when = _day(str(item.get("when") or ""))
        text = " ".join(str(item.get("text") or "").split())
        found.append((str(item.get("when") or ""), {
            "kind": "comment", "title": f"{item.get('author') or 'Someone'}: “{text[:60]}{'…' if len(text) > 60 else ''}”",
            "sub": engagement.SOURCE_NAMES.get(item.get("source"), item.get("source") or ""), "right": "",
            "when": _ago(when, today)}))
    for o in _safe("posts out", lambda: post_results.went_out(context), []):
        found.append((o.at.isoformat(), {"kind": "post", "title": f"Posted: {o.product_name or 'a post'}",
                                         "sub": post_results.NAMES.get(o.platform, o.platform.title()), "right": "",
                                         "when": _ago(o.at.date(), today)}))
    found.sort(key=lambda p: p[0], reverse=True)
    return [row for _key, row in found[:ACTIVITY_ROWS]]


def _insights(sales_now: list, sales_before: list, today: date, kpis: dict) -> list:
    """Insights & Recommendations: an observation from the period's real numbers (sales up or down against the period
    before), then the sales ideas (core/sales_insights.ideas); INSIGHTS at most, each {title, text}."""
    from core import sales_insights

    out = []
    change = _change(kpis["money"], kpis["money_before"])
    if change and change["dir"] != "flat":
        word = "up" if change["dir"] == "up" else "down"
        out.append({"title": f"Your sales are {word} {change['text'][2:]}",
                    "text": f"{_money(kpis['money'])} in these {kpis['days']} days against "
                            f"{_money(kpis['money_before'])} in the {kpis['days']} before."})
    for idea in sales_insights.ideas(sales_now + sales_before, today):
        head, _colon, rest = idea.partition(": ")
        rest = rest.strip()
        out.append({"title": _sentence(head) if rest else "An idea", "text": _sentence(rest or idea)})
        if len(out) >= INSIGHTS:
            break
    return out[:INSIGHTS]


def _analytics(context, today: date, days: int) -> dict:
    """Business Analytics for the last `days` (one of RANGES): four numbers against the period before (Total Sales,
    Orders, Net Profit, People Reached), the Sales Overview series, Sales by Channel (each channel's money and share,
    adding up to Total Sales), Top Products, Recent Activity and Insights. Every number comes from his records; a
    percent only when the period before had something; no visitors count, which MIA can't see."""
    from core import channel_profit, sales_insights

    sales = _safe("sales", lambda: _sales(context, today, 2 * days), [])
    now, before = _period(sales, today, days)
    channel_rows = _safe("channel sales", lambda: channel_profit.sale_rows(context, today, 2 * days), [])
    ch_now, ch_before = _period(channel_rows, today, days)
    money, money_before = sum(s["amount"] for s in now), sum(s["amount"] for s in before)
    net, net_before = _safe("net", lambda: _net(context, ch_now), None), _safe("net", lambda: _net(context, ch_before), None)
    reach, reach_before = _safe("reach", lambda: _reach(context, today, days), (None, None))
    unknown = sum(1 for r in ch_now if r["materials"] is None)
    kpis = [
        {"id": "sales", "label": "Total Sales", "value": _money(money), "change": _change(money, money_before)},
        {"id": "orders", "label": "Orders", "value": _count(len(now)), "change": _change(len(now), len(before)),
         "note": "sales recorded"},
        {"id": "profit", "label": "Net Profit", "value": _money(net) if net is not None else "—",
         "change": _change(net, net_before) if net is not None and net_before is not None else None,
         "note": "after fees, materials, booth and gas" if net is not None
         else f"costs not known for {unknown} sale{'s' if unknown != 1 else ''}"},
        {"id": "reach", "label": "People Reached", "value": _count(reach) if reach is not None else "—",
         "change": _change(reach, reach_before) if reach is not None and reach_before is not None else None,
         "note": "by your posts" if reach is not None else "no post numbers yet"}]
    by = defaultdict(float)
    for r in ch_now:
        by[r["channel"]] += r["amount"]
    total = sum(by.values())
    channels = [{"name": CHANNEL_NAMES.get(c, c), "value": round(v, 2), "money": _money(v),
                 "share": round(100 * v / total, 1) if total else 0.0}
                for c, v in sorted(by.items(), key=lambda kv: -kv[1])]
    items_before = {i["item"]: i for i in sales_insights.by_item(before)} if before else {}
    top = [{"item": i["item"], "pieces": f"{i['pieces']:g} sold", "money": _money(i["money"]),
            "change": _change(i["money"], items_before.get(i["item"], {}).get("money", 0.0))}
           for i in (sales_insights.by_item(now) if now else [])[:TOP_PRODUCTS]]
    return {"days": days, "ranges": [{"days": d, "title": f"{d} Days" if d != 365 else "12 Months"}
                                     for d in RANGES],
            "kpis": kpis, "overview": _series(sales, today, days),
            "channels": channels, "total": _money(total), "total_value": round(total, 2),
            "top": top, "activity": _safe("activity", lambda: _activity(context, today, now), []),
            "insights": _safe("insights", lambda: _insights(now, before, today, {"money": money,
                                                                                  "money_before": money_before,
                                                                                  "days": days}), [])}


def _business(context, today: date, dash: Optional[dict], days: int) -> dict:
    """Business: Analytics (`analytics`), Finances (money, mileage and taxes, insurance, the compliance checklist,
    his hours) and Reports (by site, month, weekday and season, with the month chart, experiments and seasons)."""
    from core import sales_insights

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

    sales = _safe("sales", lambda: _sales(context, today), [])
    times = sales_insights.by_time(sales) if sales else {"months": {}, "weekdays": {}, "seasons": {}}
    total = sum(s["amount"] for s in sales)
    best_month = max(times["months"], key=times["months"].get) if times["months"] else 0
    best_day = max(times["weekdays"], key=times["weekdays"].get) if times["weekdays"] else None
    overdue = [o for o, s in obligations if s["where"] == "overdue"]
    return _tab("business", [_num(dash["month"]["net"] if dash else "—", "Net This Month"),
                             _num(dash["year"]["net"] if dash else "—", "Net This Year"),
                             _num(len(overdue), "Overdue", "bad" if overdue else "ok")],
                [_row(o.title, "overdue", tone="bad") for o in overdue],
                [],
                ["How much should I set aside for taxes?", "How many business miles this year?",
                 "What licences do I need?", "When does it sell best?", "Ideas to sell more"],
                analytics=_analytics(context, today, days),
                sub=[_sub("analytics", "Analytics", []),
                     _sub("finances", "Finances", [
                         _list("Money", [_row(s["category"], "", s["amount"]) for s in (dash or {}).get("spending", [])],
                               "Tag income and expenses to the business in Money.", "money.html"),
                         _list("Mileage & Taxes", [_row(_safe("miles", miles, "Mileage isn't set up.")),
                                                   _row(_safe("tax", tax, "Tax set-aside isn't set up."))], ""),
                         _list("Insurance", _safe("insurance", policies, []),
                               "No policies yet. A maker at events usually needs general liability.", "insurance.html"),
                         _list("Compliance Checklist",
                               [_row(o.title, o.authority, s["due"] or s["where"],
                                     "bad" if s["where"] == "overdue" else "") for o, s in obligations[:10]],
                               "No licences or filings tracked. Ask: \"what licences do I need?\"", "obligations.html"),
                         _extras(context, "Your Hours", ("maker_balance",))]),
                     _sub("reports", "Reports", [
                         _list("The Last 12 Months", [_row(_money(total), "in sales", note=False),
                                                      _row(MONTHS[best_month] if best_month else "—", "best month"),
                                                      _row(WEEKDAYS[best_day] if best_day is not None else "—",
                                                           "best weekday")], ""),
                         _list("By Site", _safe("sites", lambda: _sites(context, today), []), "Nothing yet."),
                         _list("By Month", [_row(MONTHS[m], "", _money(v)) for m, v in sorted(times["months"].items())],
                               "No sales yet."),
                         _list("By Weekday", [_row(WEEKDAYS[d], "", _money(v))
                                              for d, v in sorted(times["weekdays"].items())], "No sales yet."),
                         _list("By Season", [_row(k.title(), "", _money(v)) for k, v in times["seasons"].items()],
                               "No sales yet."),
                         _extras(context, "Experiments And Seasons", ("maker_experiments", "maker_trends"))])],
                chart={"months": [{"label": MONTHS[m], "value": round(times["months"].get(m, 0.0), 2)}
                                  for m in range(1, 13)]})


def desk(context, entity_id: str = "", today: Optional[date] = None, days: int = DEFAULT_DAYS,
         now: Optional[datetime] = None) -> dict:
    """The Maker Desk: {id, name, type, choose, days, tabs: [each tab's {id, title, numbers, attention, lists, ask}
    with its own cards]}. `entity_id` is his business in Money (its name and money); without one, his only business is
    used, and with several `choose` lists them ({id, name}) for the page to ask; with none the desk still shows the
    shop. `days` is the Analytics range (one of RANGES; anything else is DEFAULT_DAYS)."""
    now = now or datetime.now()
    today = today or now.date()
    days = days if days in RANGES else DEFAULT_DAYS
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
            "choose": choose, "days": days,
            "generated": datetime.now().isoformat(timespec="seconds"),
            "tabs": [_today(context, today, now), _make(context, today), _products_tab(context, today),
                     _sell(context, today, dash, money_month), _marketing(context, today), _events(context, today),
                     _business(context, today, dash, days)]}
