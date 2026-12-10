"""
core.sales_insights
=====================

What sells, where and when, and what to do about it (Zac, 2026-12-09: "MIA should get deep into this and be able to
track everything and tell me things like whats selling best, where its selling best, when it selling best, prompt
ideas for capitalizing on that data"). core/money_periods.best_sellers already says what sells best by count; this
adds the place and the time, and ideas worked out from them in code, never by the model.

**A sale** (`rows`): each of the workshop ledger's revenue entries in the window, with
- **what** it was: the product it's tied to (core/product_manager.py), else the recipe of the build it came from
  (core/job_manager.py → core/craft_recipes.py), else its description;
- **where**: the market day it's tagged with (core/goods.market_tag: a farmers market, a festival, a craft fair or a
  ren faire are all market days, by their place), an Etsy order (core/etsy_orders.py's note), a custom order
  (core/business_actions.py's `order:` note), else "direct" (sold in person, said, or online elsewhere);
- **when**: its date (the day it happened, never when it was entered).

**The pictures**: `by_item` (money and pieces, each one's best place and best month), `by_place` (money, pieces and
selling days, so a place is judged by what a day there brings), `by_time` (month, weekday and season).

**Ideas** (`ideas`), each only when the records hold enough to say it (`MIN_SALES` sales; a place needs two selling
days to be compared), and each saying the numbers it came from:
- the place that brings the most a day, against the next one;
- a good that has only ever sold at one place, while he sells at others: try it there;
- a good's best month coming up within `AHEAD_DAYS`: make stock now;
- most of the money on one weekday: plan making around it;
- the good that brings the most money when another sells more pieces: the money one is worth the time.

`say(context, words, today)` answers "what sells best where?", "when do my things sell?", "give me ideas to sell
more"; `line(context, today)` is one idea for the business morning on Mondays. Read only; nothing is guessed.
"""

from __future__ import annotations

import calendar
from collections import defaultdict
from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

WINDOW_DAYS = 365  # the last year of sales
MIN_SALES = 5  # sales before any pattern is said
AHEAD_DAYS = 60  # a good's best month this close is worth making stock for
WEEKDAY_SHARE = 0.6  # one weekday with this share of the money is a pattern
ONE_PLACE_PIECES = 3  # a good sold this many times at one place and nowhere else
SEASONS = {12: "winter", 1: "winter", 2: "winter", 3: "spring", 4: "spring", 5: "spring", 6: "summer", 7: "summer",
           8: "summer", 9: "fall", 10: "fall", 11: "fall"}
DIRECT = "direct sales"
ETSY = "Etsy"
ORDERS = "custom orders"


def _money(x: float) -> str:
    """An amount in the person's currency (core.region.money)."""
    from core.region import money

    return money(x)


def _day(text: str) -> Optional[date]:
    """Pure logic. The date at the start of a YYYY-MM-DD stamp, or None."""
    try:
        return date.fromisoformat(str(text or "")[:10])
    except ValueError:
        return None


def place_of(notes: str, markets: dict) -> str:
    """Pure logic. Where a sale happened, from its ledger note: a market day's place (`markets`: market_id → place),
    Etsy, a custom order, else direct sales."""
    notes = str(notes or "")
    if notes.startswith("market:"):
        return markets.get(notes[len("market:"):], "") or "a market day"
    if notes.lower().startswith("etsy order"):
        return ETSY
    if notes.startswith("order:"):
        return ORDERS
    return DIRECT


def rows(context, today: Optional[date] = None, days: int = WINDOW_DAYS) -> list[dict]:
    """The ledger's sales in the last `days`: {date (a date), item, place, amount, pieces}; pieces is the count sold,
    else one a sale. Empty when the ledger isn't on this MIA."""
    today = today or date.today()
    ledger = getattr(context, "ledger", None)
    if ledger is None:
        return []
    since = today - timedelta(days=days)
    products = getattr(context, "products", None)
    jobs = getattr(context, "jobs", None)
    recipes = getattr(context, "craft_recipes", None)
    business = getattr(context, "business", None)
    markets = {m.market_id: m.place for m in getattr(business, "markets", []) or []}

    def item(entry) -> str:
        """What the sale was: its product, else its build's recipe, else its description."""
        if entry.product_id and products is not None:
            p = products.get_product(entry.product_id)
            if p is not None:
                return p.name
        if entry.job_id and jobs is not None and recipes is not None:
            job = jobs.get_job(entry.job_id)
            recipe = recipes.get_recipe(job.recipe_id) if job is not None and job.recipe_id else None
            if recipe is not None:
                return recipe.name
        text = str(entry.description or "").strip()
        return text[len("Sold "):] if text.startswith("Sold ") else (text or "something unnamed")

    out = []
    for entry in ledger.all_revenue():
        when = _day(entry.date)
        if when is None or not since <= when <= today or (entry.amount or 0) <= 0:
            continue
        out.append({"date": when, "item": item(entry), "place": place_of(entry.notes, markets),
                    "amount": float(entry.amount or 0), "pieces": float(entry.quantity_sold or 0) or 1.0})
    return out


def by_item(sales: list[dict]) -> list[dict]:
    """Pure logic. Each good: {item, money, pieces, best_place, best_month (1-12)}, the most money first."""
    money, pieces = defaultdict(float), defaultdict(float)
    at, month = defaultdict(lambda: defaultdict(float)), defaultdict(lambda: defaultdict(float))
    for s in sales:
        money[s["item"]] += s["amount"]
        pieces[s["item"]] += s["pieces"]
        at[s["item"]][s["place"]] += s["pieces"]
        month[s["item"]][s["date"].month] += s["pieces"]
    out = [{"item": i, "money": round(money[i], 2), "pieces": pieces[i],
            "best_place": max(at[i], key=at[i].get), "best_month": max(month[i], key=month[i].get),
            "places": dict(at[i]), "months": dict(month[i])} for i in money]
    return sorted(out, key=lambda r: (-r["money"], -r["pieces"], r["item"]))


def by_place(sales: list[dict]) -> list[dict]:
    """Pure logic. Each place: {place, money, pieces, days (distinct selling days), per_day}, the most money a day
    first."""
    money, pieces, days = defaultdict(float), defaultdict(float), defaultdict(set)
    for s in sales:
        money[s["place"]] += s["amount"]
        pieces[s["place"]] += s["pieces"]
        days[s["place"]].add(s["date"])
    out = [{"place": p, "money": round(money[p], 2), "pieces": pieces[p], "days": len(days[p]),
            "per_day": round(money[p] / len(days[p]), 2)} for p in money]
    return sorted(out, key=lambda r: (-r["per_day"], -r["money"], r["place"]))


def by_time(sales: list[dict]) -> dict:
    """Pure logic. Money by month (1-12), weekday (0 Monday) and season, each a dict."""
    months, weekdays, seasons = defaultdict(float), defaultdict(float), defaultdict(float)
    for s in sales:
        months[s["date"].month] += s["amount"]
        weekdays[s["date"].weekday()] += s["amount"]
        seasons[SEASONS[s["date"].month]] += s["amount"]
    return {"months": dict(months), "weekdays": dict(weekdays), "seasons": dict(seasons)}


def ideas(sales: list[dict], today: date) -> list[str]:
    """Pure logic. Ideas to sell more, each from the numbers it names; none before `MIN_SALES` sales."""
    if len(sales) < MIN_SALES:
        return []
    out: list[str] = []
    places = [p for p in by_place(sales) if p["days"] >= 2]
    if len(places) >= 2 and places[0]["per_day"] > places[1]["per_day"]:
        a, b = places[0], places[1]
        out.append(f"{a['place']} brings in {_money(a['per_day'])} a selling day against {b['place']}'s "
                   f"{_money(b['per_day'])}: give it your best stock and don't miss its dates.")
    items = by_item(sales)
    all_places = {s["place"] for s in sales}
    for r in items:
        if len(r["places"]) == 1 and r["pieces"] >= ONE_PLACE_PIECES and len(all_places) >= 2:
            other = sorted(all_places - {r["best_place"]})[0]
            out.append(f"{r['item']} has only sold at {r['best_place']} ({r['pieces']:g} so far): try some at "
                       f"{other}.")
            break
    soon = {(today + timedelta(days=d)).month for d in range(0, AHEAD_DAYS + 1, 15)}
    for r in items:
        best, total = r["best_month"], r["pieces"]
        if best in soon and r["months"][best] >= 3 and r["months"][best] >= 0.4 * total:
            out.append(f"{r['item']} sells most in {calendar.month_name[best]} ({r['months'][best]:g} of "
                       f"{total:g}): make stock now so you have it then.")
            break
    weekdays = by_time(sales)["weekdays"]
    money = sum(weekdays.values())
    top = max(weekdays, key=weekdays.get)
    if money and weekdays[top] >= WEEKDAY_SHARE * money and len(weekdays) > 1:
        out.append(f"{round(100 * weekdays[top] / money)}% of your money comes on {calendar.day_name[top]}s: keep "
                   f"the days before them for finishing and packing.")
    if len(items) >= 2:
        most_pieces = max(items, key=lambda r: r["pieces"])
        if most_pieces["item"] != items[0]["item"]:
            out.append(f"{items[0]['item']} brings the most money ({_money(items[0]['money'])}) though "
                       f"{most_pieces['item']} sells more pieces ({most_pieces['pieces']:g}): your hours are worth "
                       "most on the first.")
    return out


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """What sells best, where and when over the last year, and the ideas from it; or what she needs to say it."""
    today = today or date.today()
    if getattr(context, "ledger", None) is None:
        return "The workshop ledger isn't on this MIA."
    sales = rows(context, today)
    if not sales:
        return ("No sales in the last year yet, so I can't say what sells where or when. Log each sale (\"I sold 2 "
                "spoons for $50\"), and start a market day for each market or festival so I know where they sold.")
    items, places, time = by_item(sales), by_place(sales), by_time(sales)
    parts = [f"Over the last year, {len(sales)} sales, {_money(sum(s['amount'] for s in sales))}."]
    parts.append("Best sellers: " + "; ".join(f"{r['item']} {_money(r['money'])} ({r['pieces']:g}, most at "
                                              f"{r['best_place']})" for r in items[:3]) + ".")
    parts.append("Where: " + "; ".join(f"{p['place']} {_money(p['money'])} over {p['days']} "
                                       f"day{'s' if p['days'] != 1 else ''} ({_money(p['per_day'])} a day)"
                                       for p in places[:4]) + ".")
    months = sorted(time["months"], key=lambda m: -time["months"][m])[:2]
    weekday = max(time["weekdays"], key=time["weekdays"].get)
    parts.append("When: best months " + " and ".join(calendar.month_name[m] for m in months)
                 + f"; best day {calendar.day_name[weekday]}.")
    found = ideas(sales, today)
    if found:
        parts.append("Ideas: " + " ".join(found[:3]))
    else:
        parts.append(f"Ideas come once there are {MIN_SALES} sales or more to read patterns from.")
    return " ".join(parts)


def line(context, today: Optional[date] = None) -> str:
    """One idea for the business morning, or "" when there isn't one (so the briefing says nothing)."""
    today = today or date.today()
    try:
        found = ideas(rows(context, today), today)
    except Exception:  # noqa: BLE001 - a record that can't be read never breaks the briefing
        log.exception("Sales insights: the sales couldn't be read")
        return ""
    return f"An idea from your sales: {found[0]}" if found else ""
