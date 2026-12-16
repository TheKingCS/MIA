"""
core.homestead_boards
=======================

The Homestead and Artisan Homestead dashboards (DEC-0313, Zac 2026-12-16, from his two concept pictures; brief:
docs/design/HOMESTEAD_DASHBOARDS_CONCEPT.md). What it does: assembles each dashboard's panels in core, from the stores
that already hold the facts, for the pages (web/homestead-board.html, web/maker-board.html) to draw; nothing here
changes anything.

- `today_ring(context, today)`: the progress ring both dashboards lead with. Zac: "Progress rings should be for daily
  goals accomplished plus any goal that is due that day": today's daily missions (recurring routines' occurrences for
  today, core/recurring_mission_manager.py) and every task due today (core/task_manager.py), each done or not. It only
  reads: an occurrence the daily check hasn't made yet isn't counted.
- `homestead_board(context, today)`: managing the homestead (the full first picture): the ring and its checklist,
  this year's yield (core/harvest_log.year and the flock's eggs), the animals (core/web_flock.flock_page), the
  harvest log's latest entries, what's coming up this week (core/today.week_days), resources (inventory items whose
  category is feed, hay, wood, seed, water or fuel), this month's money (core/finance_summary.py) and the projects
  under way (core/web_projects.projects_page).
- `maker_board(context, today)`: the maker business (the top of the split picture), titled with its name from Money:
  the ring, sales this month against last with weekly bars (core/sales_insights.rows), recent orders (core/business_book.py), the shop's
  stock (core/product_manager.py), the content pipeline (core/publish_queue.py), what customers have said
  (core/engagement.py through core/maker_desk._saying) and upcoming market days and festivals.

How: every panel is read through `_safe`, so a store this MIA doesn't have leaves that panel empty (`rows` []) with its
`empty` sentence instead of breaking the page. Money is said through core.region.money().
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
from typing import Callable, Optional

from core.logger import get_logger

log = get_logger(__name__)

RESOURCE_WORDS = ("feed", "hay", "straw", "wood", "firewood", "seed", "water", "fuel", "bedding", "fertilizer")
ROWS = 6  # rows a panel shows
WEEKS = 8  # weekly sales bars
LOW_STOCK = 2  # a product with 1 to this many left is low


def _safe(what: str, build: Callable, default):
    """Pure-ish. `build()`, or `default` (logged) when it fails, so one panel never breaks the dashboard."""
    try:
        return build()
    except Exception:  # noqa: BLE001 - a broken store leaves its panel empty
        log.exception("Homestead boards: %s failed", what)
        return default


def _money(context, amount: float) -> str:
    """The amount as money in the person's currency (core.region.money)."""
    from core.region import money

    return money(amount)


def _day(text: str) -> Optional[date]:
    """Pure logic. A YYYY-MM-DD (or longer ISO) date, else None."""
    try:
        return date.fromisoformat(str(text or "")[:10])
    except ValueError:
        return None


def _panel(panel_id: str, title: str, rows: list, empty: str, **extra) -> dict:
    """Pure logic. One panel: {id, title, rows, empty (said when there are no rows)} and anything of its own."""
    return {"id": panel_id, "title": title, "rows": rows, "empty": empty, **extra}


def _row(title: str, sub: str = "", right: str = "", tone: str = "", pct: Optional[int] = None) -> dict:
    """Pure logic. A row: title, a line under it, a value on the right, a tone (ok, soon, bad, or ""), and a fill
    percent for a bar (None for none)."""
    return {"title": title, "sub": sub, "right": right, "tone": tone, "pct": pct}


# ------------------------------------------------------------------ the ring


def today_ring(context, today: Optional[date] = None) -> dict:
    """Today's ring (DEC-0313): {done, total, pct, items: [{title, done, kind: "daily" | "due"}]}: each daily mission
    for today and each task due today. Nothing due today is an empty ring (total 0, pct 0)."""
    today = today or date.today()
    items: list[dict] = []

    def daily():
        """Today's occurrences of daily routines (read only)."""
        missions = getattr(context, "missions", None)
        for m in (missions.all_missions() if missions is not None else []):
            if m.recurring_kind == "daily" and m.occurrence_key == today.isoformat() and m.status != "abandoned":
                items.append({"title": m.title, "done": m.status == "completed", "kind": "daily"})

    def due():
        """Tasks due today, done or not."""
        tasks = getattr(context, "tasks", None)
        for t in (tasks.all_tasks() if tasks is not None else []):
            if _day(t.due_date) == today:
                items.append({"title": t.title, "done": bool(t.done), "kind": "due"})

    _safe("daily goals", daily, None)
    _safe("tasks due", due, None)
    items.sort(key=lambda i: i["done"])  # what's left first
    done = sum(1 for i in items if i["done"])
    return {"done": done, "total": len(items), "pct": round(100 * done / len(items)) if items else 0,
            "items": items}


# ------------------------------------------------------------------ the homestead


def _yield(context, today: date) -> dict:
    """This year's yield: the harvest log's crops (heaviest first) and the flock's eggs this year."""
    from core.harvest_log import year

    rows = [_row(r["crop"], f"{r['times']} picking{'s' if r['times'] != 1 else ''}",
                 f"{r['amount']:g} {r['unit']}".strip()) for r in _safe("harvests", lambda: year(context, today), [])]
    book = getattr(context, "flock", None)
    eggs = _safe("eggs", lambda: sum(e.count for e in book.entries if e.kind == "eggs"
                                     and str(e.date).startswith(str(today.year))) if book is not None else 0, 0)
    if eggs:
        rows.insert(0, _row("Eggs", "from the flock", f"{eggs:g}"))
    return _panel("yield", f"{today.year} Yield", rows[:ROWS], "Nothing harvested or collected this year yet.")


def _animals(context, today: date) -> dict:
    """Each flock: its hens, eggs today and this week, the lay rate, and anything unusual."""
    from core.web_flock import flock_page

    page = _safe("flock", lambda: flock_page(context, today), {"available": False})
    rows = []
    for f in page.get("flocks", []) if page.get("available") else []:
        fig = f.get("figures", {})
        rate = fig.get("lay_rate_text", "")
        sub = " · ".join(x for x in (f"{fig.get('week', 0):g} eggs this week", f"laying {rate}" if rate else "") if x)
        rows.append(_row(f"{f.get('name', 'Flock')} ({f.get('hens', 0)} hens)", f.get("unusual") or sub,
                         f"{fig.get('today', 0):g} today", "soon" if f.get("unusual") else "ok"))
    return _panel("animals", "Animals", rows[:ROWS], "No animals kept in MIA yet.")


def _harvest_log(context) -> dict:
    """The latest harvests from the grow lab, newest first."""
    lab = getattr(context, "grow_lab", None)
    found = []
    for b in (lab.batches if lab is not None else []):
        for h in b.harvests or []:
            found.append((str(h.get("date", "")), b.crop, f"{float(h.get('amount') or 0):g} {h.get('unit', '')}".strip()))
    found.sort(reverse=True)
    return _panel("harvests", "Harvest Log", [_row(crop.capitalize(), when, amount) for when, crop, amount in found[:ROWS]],
                  "No harvests logged yet. Say \"I picked 3 pounds of tomatoes\".")


def _upcoming(context, today: date) -> dict:
    """What's coming up in the next seven days (core/today.week_days), each with its day."""
    from core.today import week_days

    rows = []
    for day in _safe("week", lambda: week_days(context, today), []):
        when = _day(day["date"])
        label = "Today" if when == today else (when.strftime("%a %b %d").replace(" 0", " ") if when else day["date"])
        for item in day["items"]:
            rows.append(_row(item["title"], item.get("detail", ""), label,
                             "bad" if item.get("when") == "overdue" else "soon" if when == today else ""))
    return _panel("upcoming", "Upcoming Tasks", rows[:ROWS], "Nothing due this week.")


def _resources(context) -> dict:
    """Inventory items that are homestead supplies (feed, hay, wood, seed, water, fuel...), fewest first."""
    inventory = getattr(context, "inventory", None)
    items = [i for i in (inventory.all_items() if inventory is not None else [])
             if any(w in f"{i.category} {i.name}".lower() for w in RESOURCE_WORDS)]
    items.sort(key=lambda i: i.quantity)
    rows = [_row(i.name, i.location, f"{i.quantity:g}", "soon" if i.quantity <= 1 else "") for i in items[:ROWS]]
    return _panel("resources", "Resources", rows, "No feed, hay, wood or seed in your inventory yet.")


def _finances(context, today: date) -> dict:
    """This month's income, expenses and net (core/finance_summary.py)."""
    from core.finance_summary import build_finance_summary

    summary = _safe("money", lambda: build_finance_summary(context, today), {"available": False})
    if not summary.get("available"):
        return _panel("finances", "Finances", [], "No budget kept in MIA yet.")
    month = summary["month"]
    rows = [_row("Income", month["label"], _money(context, month["income"]), "ok"),
            _row("Expenses", month["label"], _money(context, month["expenses"]), "bad" if month["expenses"] else ""),
            _row("Net", month["label"], _money(context, month["net"]), "ok" if month["net"] >= 0 else "bad")]
    return _panel("finances", "Finances", rows, "")


def _projects(context) -> dict:
    """Projects under way, each with how far along it is."""
    from core.web_projects import projects_page

    page = _safe("projects", lambda: projects_page(context), {"available": False})
    cards = [c for c in page.get("projects", []) if c.get("status") != "Complete"]
    rows = [_row(c["name"], c.get("status", ""), f"{c['tasks_done']}/{c['tasks_total']}" if c.get("tasks_total") else "",
                 "", c.get("percent") if isinstance(c.get("percent"), int) else
                 (round(100 * c["tasks_done"] / c["tasks_total"]) if c.get("tasks_total") else None))
            for c in cards[:ROWS]]
    return _panel("projects", "Projects & Goals", rows, "No projects under way.")


def homestead_board(context, today: Optional[date] = None) -> dict:
    """The Homestead dashboard: {title, date, ring, panels: [yield, animals, upcoming, harvests, resources, finances,
    projects]}, each panel {id, title, rows, empty}."""
    today = today or date.today()
    return {"title": "Homestead", "date": today.isoformat(), "date_text": today.strftime("%A, %B %d").replace(" 0", " "),
            "ring": today_ring(context, today),
            "panels": [_yield(context, today), _animals(context, today), _upcoming(context, today),
                       _harvest_log(context), _resources(context), _finances(context, today), _projects(context)]}


# ------------------------------------------------------------------ the business


def _sales(context, today: date) -> dict:
    """Sales this month against last month, and the last WEEKS weeks as bars (oldest first)."""
    from core.sales_insights import rows

    sales = _safe("sales", lambda: rows(context, today, 7 * WEEKS + 62), [])
    start = today.replace(day=1)
    last_start = (start - timedelta(days=1)).replace(day=1)
    this_month = sum(s["amount"] for s in sales if s["date"] >= start)
    last_month = sum(s["amount"] for s in sales if last_start <= s["date"] < start)
    weeks: dict[int, float] = defaultdict(float)
    for s in sales:
        back = (today - s["date"]).days // 7
        if 0 <= back < WEEKS:
            weeks[back] += s["amount"]
    top = max(weeks.values(), default=0) or 1
    bars = [{"label": "This week" if back == 0 else (today - timedelta(days=7 * back)).strftime("%b %d").replace(" 0", " "),
             "amount": round(weeks[back], 2), "pct": round(100 * weeks[back] / top)} for back in range(WEEKS - 1, -1, -1)]
    change = round(100 * (this_month - last_month) / last_month) if last_month else None
    rows_ = [_row("This month", today.strftime("%B"), _money(context, this_month), "ok" if this_month else ""),
             _row("Last month", last_start.strftime("%B"), _money(context, last_month))]
    return _panel("sales", "Sales Overview", rows_, "", bars=bars, change=change)


def _orders(context) -> dict:
    """The newest orders not cancelled: title, when, price, status."""
    book = getattr(context, "business", None)
    orders = [o for o in (getattr(book, "orders", []) or []) if o.status != "Cancelled"]
    orders.sort(key=lambda o: str(o.created_at or ""), reverse=True)
    tone = {"Open": "soon", "Building": "soon", "Ready": "ok", "Delivered": "ok"}
    rows = [_row(o.title, (_day(o.created_at).strftime("%b %d").replace(" 0", " ") if _day(o.created_at) else "")
                 + (f" · due {o.due_date}" if o.due_date and o.status not in ("Delivered",) else ""),
                 f"{_money(context, o.price)} · {o.status}" if o.price else o.status, tone.get(o.status, ""))
            for o in orders[:ROWS]]
    return _panel("orders", "Recent Orders", rows, "No orders yet.")


def _stock(context) -> dict:
    """Each product's stock, fewest first; low (1 to LOW_STOCK) and out (0) flagged."""
    products = getattr(context, "products", None)
    found = sorted(products.all_products() if products is not None else [], key=lambda p: p.quantity_in_stock)
    top = max((p.quantity_in_stock for p in found), default=0) or 1
    rows = [_row(p.name, "Out of stock" if p.quantity_in_stock <= 0 else "Low" if p.quantity_in_stock <= LOW_STOCK else "",
                 f"{p.quantity_in_stock:g} left", "bad" if p.quantity_in_stock <= 0 else
                 "soon" if p.quantity_in_stock <= LOW_STOCK else "ok", round(100 * max(0, p.quantity_in_stock) / top))
            for p in found[:ROWS]]
    return _panel("stock", "Inventory Status", rows, "No products in the shop yet.")


def _content(context) -> dict:
    """The content pipeline: posts not yet published, soonest first, with their status."""
    from core.publish_queue import queue_for

    posts = _safe("posts", lambda: [p for p in queue_for(context).all() if p.status not in ("published", "skipped")],
                  [])
    posts.sort(key=lambda p: (p.suggested_time or "9999", p.created))
    rows = [_row(p.product_name or "A post", p.suggested_time[:16].replace("T", " ") if p.suggested_time else "No time set",
                 p.status.capitalize(), "ok" if p.status in ("approved", "scheduled") else "soon") for p in posts[:ROWS]]
    return _panel("content", "Content Pipeline", rows, "No posts waiting. Share a photo and MIA drafts one.")


def _feedback(context, today: date) -> dict:
    """What customers have said in the last two weeks (core/maker_desk._saying), with how many wait for an answer."""
    from core.maker_desk import _saying

    said = _safe("feedback", lambda: _saying(context, today), [])
    rows = [_row(r["title"], r.get("sub", ""), r.get("right", ""), r.get("tone", "")) for r in said]
    return _panel("feedback", "Customer Feedback", rows[:ROWS], "Nothing from customers in the last two weeks.",
                  waiting=sum(1 for r in said if r.get("right") == "Waiting"))


def _events(context, today: date) -> dict:
    """Market days ahead and festivals found (accepted and applied first), soonest first."""
    from core.maker_desk import _festivals, _markets

    ahead, _past = _safe("markets", lambda: _markets(context, today), ([], []))
    rows = [(m.date, _row(m.place or "Market day", "Market day", m.date, "ok")) for m in ahead]
    for f in _safe("festivals", lambda: _festivals(context, today), []):
        where = ", ".join(x for x in (f.town, f.state) if x)
        rows.append((f.start or "9999", _row(f.name, " · ".join(x for x in (f.status.capitalize(), where) if x),
                                            f.start, "ok" if f.status == "accepted" else "")))
    rows.sort(key=lambda r: r[0])
    return _panel("events", "Upcoming Events", [r for _d, r in rows[:ROWS]], "No market days or festivals ahead.")


def _business_name(context) -> str:
    """The maker business's name from Money (his only business, else the first), "Your Business" without one."""
    budget = getattr(context, "budget", None)
    found = list(budget.all_business_entities()) if budget is not None else []
    return found[0].name if found else "Your Business"


def maker_board(context, today: Optional[date] = None) -> dict:
    """The maker business's dashboard (Zac's Artisan Homestead): {title (the business's name), date, ring, panels:
    [sales, orders, stock, content, feedback, events]}."""
    today = today or date.today()
    return {"title": _safe("business name", lambda: _business_name(context), "Your Business"),
            "date": today.isoformat(),
            "date_text": today.strftime("%A, %B %d").replace(" 0", " "), "ring": today_ring(context, today),
            "panels": [_sales(context, today), _orders(context), _stock(context), _content(context),
                       _feedback(context, today), _events(context, today)]}
