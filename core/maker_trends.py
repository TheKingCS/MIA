"""
core.maker_trends
===================

The trend radar (docs/future/MAKER_BUSINESS_OS_PLAN.md section 6, "Product development"): the seasons that sell his
kinds of goods, with the lead time to make stock for each, and World Intelligence watches it can propose for rising
interest.

**The seasonal calendar** (`SEASONS`): general retail knowledge, said as general, never as his numbers: Halloween
sells wands and fantasy goods, the winter holidays gift sets, ornaments and baked goods, Mother's and Father's Day
gifts, spring planting the plant starts (his own last frost date decides; the date here is a typical mid-April), the
wedding and graduation season favors, Thanksgiving baked goods, Small Business Saturday everything. Each has a date
(fixed, or worked out: the nth weekday of a month, Easter by the Gregorian computus) and a lead time in days: when to
start making for it.

**His goods** are matched to a season by its keywords against his recipes' names and categories and his products'
names (core/craft_recipes.py, core/product_manager.py), so "what should I make for the season?" names his own things.
When he has a year of sales, core/sales_insights.py's best month for each good is said beside it (his record, not
general knowledge).

**Watches**: `watch_ideas` builds watch words from a season and his own goods' names ("halloween wand"); nothing is
watched until he picks one: `propose_watch(context, words)` proposes World Intelligence's own `world_watch.add`
(core/world_intel_actions.py) as a card for his yes, with only the words he chose.

**How.** Read only. `upcoming(today)` (pure), `for_his_goods(context, today)`, `say(context, words)`, and
`offer(context, now)`: once when a season's making time starts and he has goods for it (topic `maker_trend_season`).
"""

from __future__ import annotations

import calendar
from datetime import date, datetime, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

HORIZON_DAYS = 120
SOON_DAYS = 21  # a season whose making time starts within this is "now"

# (name, when, lead days, keywords for his goods). `when`: (month, day) fixed; ("nth", month, weekday, n) the nth
# weekday (0 Monday; n -1 the last); ("easter",); ("after", season name, days) days after another season.
SEASONS = (
    ("Valentine's Day", (2, 14), 30, ("jewelry", "necklace", "earring", "heart", "baked", "cookie", "candle", "gift")),
    ("Easter", ("easter",), 30, ("baked", "bread", "cookie", "basket", "egg", "plant")),
    ("Spring planting", (4, 15), 45, ("plant", "start", "seedling", "herb", "tomato", "pepper", "planter")),
    ("Mother's Day", ("nth", 5, 6, 2), 30, ("jewelry", "plant", "planter", "spoon", "board", "candle", "gift")),
    ("Wedding and graduation season", (6, 1), 45, ("favor", "engrav", "sign", "board", "gift", "jewelry")),
    ("Father's Day", ("nth", 6, 6, 3), 30, ("knife", "carv", "board", "bowl", "wood", "walking stick", "staff")),
    ("Halloween", (10, 31), 60, ("wand", "staff", "fantasy", "dragon", "skull", "witch", "potion", "carv")),
    ("Thanksgiving", ("nth", 11, 3, 4), 21, ("baked", "bread", "pie", "cookie", "board", "bowl")),
    ("Small Business Saturday", ("after", "Thanksgiving", 2), 30, ("",)),
    ("The winter holidays", (12, 25), 75, ("ornament", "gift", "spoon", "board", "baked", "cookie", "jewelry",
                                           "wand", "candle", "bowl")),
)


def easter(year: int) -> date:
    """Pure logic. Easter Sunday (the Gregorian computus)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    month = (h + m - 7 * n + 114) // 31
    return date(year, month, (h + m - 7 * n + 114) % 31 + 1)


def nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    """Pure logic. The nth weekday (0 Monday) of a month; n -1 is the last."""
    days = [d for d in calendar.Calendar().itermonthdates(year, month) if d.month == month and d.weekday() == weekday]
    return days[n - 1] if n > 0 else days[n]


def season_date(when: tuple, year: int) -> date:
    """Pure logic. A season's date in a year."""
    if when[0] == "easter":
        return easter(year)
    if when[0] == "nth":
        return nth_weekday(year, when[1], when[2], when[3])
    if when[0] == "after":
        base = next(s for s in SEASONS if s[0] == when[1])
        return season_date(base[1], year) + timedelta(days=when[2])
    return date(year, when[0], when[1])


def upcoming(today: date, horizon: int = HORIZON_DAYS) -> list:
    """Pure logic. The seasons ahead within `horizon` days: {name, date, start_making, lead, keywords}, soonest making
    time first."""
    out = []
    for name, when, lead, keywords in SEASONS:
        for year in (today.year, today.year + 1):
            on = season_date(when, year)
            if on >= today:
                break
        if (on - today).days <= horizon:
            out.append({"name": name, "date": on, "start_making": on - timedelta(days=lead), "lead": lead,
                        "keywords": keywords})
    return sorted(out, key=lambda s: (s["start_making"], s["date"]))


def his_goods(context) -> list:
    """His goods' names with the words to match on: [(name, words lower)], recipes and products, each name once."""
    out, seen = [], set()
    recipes = getattr(context, "craft_recipes", None)
    for r in recipes.all_recipes() if recipes is not None else []:
        if r.name.lower() not in seen:
            seen.add(r.name.lower())
            out.append((r.name, f"{r.name} {r.category}".lower()))
    products = getattr(context, "products", None)
    for p in products.all_products() if products is not None else []:
        if p.name.lower() not in seen:
            seen.add(p.name.lower())
            out.append((p.name, p.name.lower()))
    return out


def matching(goods: list, keywords: tuple) -> list:
    """Pure logic. The goods whose words hold one of the keywords ("" matches everything)."""
    return [name for name, words in goods if any(k in words for k in keywords)]


def for_his_goods(context, today: Optional[date] = None) -> list:
    """The seasons ahead with his goods for each: {name, date, start_making, goods}; a season with none of his goods
    is left out."""
    today = today or date.today()
    goods = his_goods(context)
    out = []
    for s in upcoming(today):
        found = matching(goods, s["keywords"])
        if found:
            out.append({**s, "goods": found})
    return out


def watch_ideas(season: dict) -> list:
    """Pure logic. Watch words from a season and his goods' own names ("halloween wand"), at most 3."""
    word = season["name"].lower().replace("the ", "").split(" and ")[0]
    return [f"{word} {g.lower()}" for g in season.get("goods", [])[:3]]


def propose_watch(context, words: str, name: str = "") -> str:
    """A World Intelligence watch for his chosen words, proposed as a card for his yes (world_watch.add); what it
    would do, or why it can't."""
    from core.actions import ActionError

    actions = getattr(context, "actions", None)
    words = " ".join(str(words or "").split())
    if actions is None:
        return "That isn't available on this MIA."
    if not words:
        return "What words should the watch look for?"
    try:
        card = actions.propose(context, "world_watch.add", {"words": words, "name": name or f"Trend: {words}"},
                               proposed_by="mia")
    except ActionError as problem:
        return str(problem)
    return f"{card.summary}. It's waiting for your yes."


def _best_months(context, today: date) -> dict:
    """His goods' best months from a year of his own sales (core/sales_insights.by_item), name → month; {} when too
    few."""
    try:
        from core.sales_insights import MIN_SALES, by_item, rows

        sales = rows(context, today)
        return {r["item"]: r["best_month"] for r in by_item(sales)} if len(sales) >= MIN_SALES else {}
    except Exception:  # noqa: BLE001
        return {}


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """"What should I make for the season?": the seasons ahead, when to start making and which of his goods fit
    (general retail seasons, said as general), with his own best months when he has a year of sales."""
    today = today or date.today()
    seasons = for_his_goods(context, today)
    if not seasons:
        ahead = upcoming(today)[:3]
        return ("Coming up, in general: " + "; ".join(f"{s['name']} {s['date'].strftime('%b %d')}" for s in ahead)
                + ". None of your recipes or products match those seasons yet.")
    best = _best_months(context, today)
    parts = []
    for s in seasons[:4]:
        start = "now" if s["start_making"] <= today else f"by {s['start_making'].strftime('%b %d')}"
        line = f"{s['name']} ({s['date'].strftime('%b %d')}): start making {start}: " + ", ".join(s["goods"][:4])
        own = [f"{g} sells best in {calendar.month_name[best[g]]}" for g in s["goods"][:4] if g in best]
        parts.append(line + (f" ({'; '.join(own)} in your sales)" if own else ""))
    ideas = watch_ideas(seasons[0])
    tail = (f" Generally these seasons sell such goods; your own sales are the proof. Want a watch for rising interest,"
            f" like \"{ideas[0]}\"?") if ideas else ""
    return ". ".join(parts) + "." + tail


def offer(context, now: datetime) -> list:
    """The daily check: a season whose making time starts within SOON_DAYS and that fits his goods, once a season a
    year."""
    from core.communication_gate import AMBIENT, Candidate

    out = []
    try:
        today = now.date()
        for s in for_his_goods(context, today):
            if s["start_making"] <= today + timedelta(days=SOON_DAYS) and s["date"] > today:
                out.append(Candidate(
                    topic="maker_trend_season", title=f"{s['name']} is coming",
                    message=f"{s['name']} is {s['date'].strftime('%b %d')}; making for it generally starts about "
                            f"{s['lead']} days ahead. Yours that fit: {', '.join(s['goods'][:4])}.",
                    urgency=AMBIENT, fingerprint=f"season-{s['name']}-{s['date'].year}"))
                break
    except Exception:  # noqa: BLE001 - a record that can't be read never breaks the check
        log.exception("Trends: couldn't be read")
    return out
