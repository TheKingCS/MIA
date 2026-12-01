"""
core.production
=================

What the homestead produced this month, and what it's worth (the goal Zac set 2026-12-01: MIA as the most useful
tool for self-sufficiency, making money and producing things). One picture across the apps that each keep a part:

- **Made** (each from its own records, a month at a time): eggs (the flock book, core/life_milestones.eggs_collected),
  harvest weighed (the grow lab and the greenhouse, produce_pounds), jars put up (the canning shelf, jars_canned),
  prints finished (core/print_queue.history), builds finished (the workshop's builds' finished_at), fish caught (the
  catch log).
- **Sold**: what came into the workshop's ledger in the month (core/ledger_manager.all_revenue).
- **Spent to make it**: feed bought (the flock book's feed lines' cost) and the workshop's expenses in the month.
- **Worth**: eggs, harvest and jars valued at what he'd pay for them at the store, his own numbers (`PRICES`, set by
  `production.price`: "eggs are $5 a dozen at the store"), never a price made up; one he hasn't given is said as not
  valued yet. What it saved him is that worth less what he sold of it is never double-counted: sales and worth are
  said apart.

`month(context, today)` is the picture (with last month's to compare); `say` answers "what did the homestead produce
this month?"; `line` is the one line the homestead's also-touches carries (core/also_touches.py); `why` says where
each number came from when he asks "why?"; `year` and `paying` answer "is the homestead paying for itself?"
with the last twelve months' food and sales against its costs.
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# What he'd pay at the store for each, his own number: (setting key, unit said, how many of the made count a unit is)
PRICES = {"eggs": ("production.price.eggs", "a dozen", 12.0), "harvest": ("production.price.harvest", "a pound", 1.0),
          "jars": ("production.price.jars", "a jar", 1.0)}


def _bounds(today: date, back: int = 0) -> tuple[str, str]:
    """The month `back` months before today's: its first day and the next month's first day, as YYYY-MM-DD."""
    from core.unusual import _month_bounds

    start, end = _month_bounds(today, back)
    return start.isoformat(), (end + timedelta(days=1)).isoformat()


def _between(count, context, start: str, end: str) -> float:
    """A since-counter's value between two days (all since `start`, less all since `end`)."""
    return max(0.0, float(count(context, start) or 0) - float(count(context, end) or 0))


def made(context, today: date, back: int = 0, to_day: int = 0) -> dict:
    """What was made in a month: {eggs, harvest_lb, jars, prints, builds, fish}; a record MIA doesn't keep here is 0.
    With `to_day`, only through that day of the month (last month to this month's same day, to compare fairly)."""
    from core import life_milestones as lm

    start, end = _bounds(today, back)
    if to_day:
        end = min(end, (date.fromisoformat(start) + timedelta(days=to_day)).isoformat())
    out = {"eggs": 0.0, "harvest_lb": 0.0, "jars": 0.0, "prints": 0, "builds": 0, "fish": 0}
    for key, count in (("eggs", lm.eggs_collected), ("harvest_lb", lm.produce_pounds), ("jars", lm.jars_canned)):
        try:
            out[key] = round(_between(count, context, start, end), 1)
        except Exception:  # noqa: BLE001 - a record that can't be read is left at 0
            log.exception("Production: %s couldn't be counted", key)
    try:
        from core import print_queue

        out["prints"] = sum(1 for h in print_queue.history(context, many=500)
                            if h.get("ok") and start <= str(h.get("at") or "")[:10] < end)
    except Exception:  # noqa: BLE001
        log.exception("Production: the prints couldn't be counted")
    jobs = getattr(context, "jobs", None)
    if jobs is not None:
        out["builds"] = sum(1 for j in jobs.all_jobs() if start <= str(j.finished_at or "")[:10] < end)
    try:
        from core import catch_log

        out["fish"] = sum(1 for c in catch_log.catches(context) if start <= str(c.get("at") or "")[:10] < end)
    except Exception:  # noqa: BLE001
        log.exception("Production: the catches couldn't be counted")
    return out


# a ledger line that's the homestead's food sold, or feed bought (the review, 2026-12-01: eggs sold were counted as
# food he didn't buy and again as a sale; feed in both books twice)
_FOOD_SOLD = re.compile(r"\b(?:eggs?|dozen|jams?|jars?|jelly|pickles?|salsa|produce|vegetables?|veggies|honey|"
                        r"tomato(?:es)?|potato(?:es)?|squash|beans|harvest)\b", re.I)
_FEED = re.compile(r"\b(?:feed|layer pellets?|scratch|chicken feed|fish feed)\b", re.I)


def money(context, today: date, back: int = 0) -> dict:
    """A month's money around what was made: {sold, food_sold (the part of sold that was homestead food: eggs, jars,
    produce, by the sale's words), feed (the flock book's, else the ledger's feed lines), workshop_spent (the ledger's
    other costs)}."""
    start, end = _bounds(today, back)
    ledger = getattr(context, "ledger", None)
    rows = [r for r in (ledger.all_revenue() if ledger is not None else []) if start <= str(r.date or "")[:10] < end]
    sold = sum(float(r.amount or 0) for r in rows)  # a refund (negative) takes its sale back
    food_sold = sum(float(r.amount or 0) for r in rows
                    if not getattr(r, "product_id", "") and
                    _FOOD_SOLD.search(f"{getattr(r, 'description', '')} {getattr(r, 'notes', '')}"))
    costs = [e for e in (ledger.all_expenses() if ledger is not None else []) if start <= str(e.date or "")[:10] < end]
    ledger_feed = sum(float(e.amount or 0) for e in costs if _FEED.search(f"{getattr(e, 'category', '')} {getattr(e, 'description', '')}"))
    spent = sum(float(e.amount or 0) for e in costs) - ledger_feed
    book = getattr(context, "flock", None)
    feed = sum(float(e.cost or 0) for e in (getattr(book, "entries", []) or [])
               if e.kind == "feed" and start <= str(e.date or "")[:10] < end)
    feed = feed or ledger_feed  # the same bag in both books is counted once
    return {"sold": round(sold, 2), "food_sold": round(max(food_sold, 0.0), 2), "feed": round(feed, 2),
            "workshop_spent": round(spent, 2)}


def prices(context) -> dict:
    """His store prices: {kind: price per unit or None}."""
    from core import person_settings

    out = {}
    for kind, (key, _unit, _per) in PRICES.items():
        try:
            value = person_settings.get(context, key, None)
            out[kind] = float(value) if value not in (None, "") else None
        except (TypeError, ValueError, AttributeError):
            out[kind] = None
    return out


def worth(made_: dict, prices_: dict) -> tuple[float, list]:
    """Pure logic. (what the eggs, harvest and jars made are worth at his store prices, the kinds made that have no
    price yet)."""
    amounts = {"eggs": made_["eggs"], "harvest": made_["harvest_lb"], "jars": made_["jars"]}
    total, unpriced = 0.0, []
    for kind, amount in amounts.items():
        if amount <= 0:
            continue
        price = prices_.get(kind)
        if price is None:
            unpriced.append(kind)
        else:
            total += amount / PRICES[kind][2] * price
    return round(total, 2), unpriced


def month(context, today: Optional[date] = None) -> dict:
    """This month's picture, and last month's made through the same day of the month (never a part month against a
    whole one)."""
    today = today or date.today()
    got = made(context, today)
    value, unpriced = worth(got, prices(context))
    return {"made": got, "last": made(context, today, 1, to_day=today.day), "money": money(context, today),
            "worth": value, "unpriced": unpriced}


def _made_words(m: dict) -> list[str]:
    """Pure logic. What was made, in words, only what's above zero."""
    words = []
    if m["eggs"]:
        words.append(f"{m['eggs']:g} eggs ({m['eggs'] / 12:.1f} dozen)")
    if m["harvest_lb"]:
        words.append(f"{m['harvest_lb']:g} lb of harvest")
    if m["jars"]:
        words.append(f"{m['jars']:g} jars put up")
    for key, one in (("prints", "print"), ("builds", "build"), ("fish", "fish")):
        if m[key]:
            words.append(f"{m[key]} {one}{'s' if m[key] != 1 and one != 'fish' else ''}" +
                         (" finished" if key in ("prints", "builds") else " caught"))
    return words


def say(context, today: Optional[date] = None) -> str:
    """For "what did the homestead produce this month?": what was made (against last month), what it's worth at his
    store prices, what sold, and what it cost."""
    from core.region import money as cash

    got = month(context, today)
    words = _made_words(got["made"])
    if not words:
        return ("Nothing logged as made this month yet: eggs in the flock book, harvests weighed, jars, prints and "
                "builds all count here as you log them.")
    said = "This month: " + ", ".join(words) + "."
    last = got["last"]
    for key, what in (("eggs", "eggs"), ("harvest_lb", "lb of harvest")):
        if last[key] and got["made"][key]:
            change = got["made"][key] - last[key]
            said += f" {abs(change):g} {what} {'more' if change >= 0 else 'fewer'} than last month by this day."
    if got["worth"]:
        said += f" At your store prices that's about {cash(got['worth'])} of food you didn't buy."
    if got["unpriced"]:
        said += (" Not valued yet: " + ", ".join(got["unpriced"]) +
                 " (tell me what you'd pay at the store, like \"eggs are $5 a dozen\").")
    m = got["money"]
    if m["sold"]:
        said += f" Sales brought in {cash(m['sold'])}."
    costs = [f"feed {cash(m['feed'])}" if m["feed"] else "", f"the workshop {cash(m['workshop_spent'])}"
             if m["workshop_spent"] else ""]
    costs = [c for c in costs if c]
    if costs:
        said += " Spent: " + ", ".join(costs) + "."
    return said


def line(context, today: Optional[date] = None) -> str:
    """One line for the homestead's sheet: what's been made this month ("" with nothing)."""
    words = _made_words(made(context, today or date.today()))
    return ("Made this month: " + ", ".join(words) + ".") if words else ""


def set_price(context, kind: str, price) -> str:
    """Keeps what he'd pay at the store for eggs (a dozen), harvest (a pound) or jars (a jar). ValueError for another
    kind or a price that isn't a positive number."""
    from core import person_settings

    if kind not in PRICES:
        raise ValueError("I keep store prices for eggs, harvest and jars.")
    try:
        value = round(float(str(price).replace("$", "").replace(",", "")), 2)
    except (TypeError, ValueError):
        raise ValueError("What does it cost at the store? A number, like 5.") from None
    if value <= 0:
        raise ValueError("A price above zero.")
    person_settings.put(context, PRICES[kind][0], value)
    return f"Kept: {kind} at {value:g} {PRICES[kind][1]} at the store."


def _describe(context, params) -> str:
    """The approval sentence for production.price."""
    from core.actions import ActionError

    kind = str((params or {}).get("kind") or "")
    if kind not in PRICES:
        raise ActionError("I keep store prices for eggs, harvest and jars.")
    return f"Keep {kind} at {params.get('price')} {PRICES[kind][1]} at the store"


def _do(context, params) -> str:
    """Does production.price."""
    from core.actions import ActionError

    try:
        return set_price(context, str((params or {}).get("kind") or ""), (params or {}).get("price"))
    except ValueError as problem:
        raise ActionError(str(problem)) from None


def _register() -> None:
    """Puts production.price on the action contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES["production.price"] = ActionType("production.price", "Set The Store Price",
                                                  {"kind": "eggs, harvest or jars", "price": "what it costs at the store"},
                                                  _describe, _do)


_register()


def why(context, question: str = "") -> str:
    """For "why?" after what the homestead made: where each number came from and what values it, never a new
    estimate."""
    from core.region import money as cash

    priced = [f"{kind} at {cash(price)} {PRICES[kind][1]}" for kind, price in prices(context).items() if price]
    return ("Each number is counted from its own record for this month alone: eggs from the flock book, harvest from "
            "the weights in the grow lab's harvest log, jars from the canning shelf, prints from the printer's "
            "finished prints, builds from the workshop's builds finished, fish from the catch log. Last month is "
            "counted to the same day, so a part month isn't set against a whole one. What it's worth is only at your "
            "own store prices" + (": " + ", ".join(priced) if priced else ", and you haven't given any yet") +
            "; sales are the workshop ledger's money in, and the costs its expenses and the feed bought.")


def year(context, today: Optional[date] = None) -> dict:
    """The last twelve full months (this one, not over yet, left out, so a year is never short on the 1st or long on
    the 30th): {made (each kind's total), worth (at his store prices, less the food he sold, which counts once, at what it
    sold for), unpriced, sold, food_sold, feed, workshop_spent, net}: what the homestead gave and earned against what
    it cost, from the same records as a month."""
    today = today or date.today()
    total = {"eggs": 0.0, "harvest_lb": 0.0, "jars": 0.0, "prints": 0, "builds": 0, "fish": 0}
    cash = {"sold": 0.0, "food_sold": 0.0, "feed": 0.0, "workshop_spent": 0.0}
    for back in range(1, 13):
        for k, v in made(context, today, back).items():
            total[k] += v
        for k, v in money(context, today, back).items():
            cash[k] += v
    value, unpriced = worth(total, prices(context))
    value = round(max(value - cash["food_sold"], 0.0), 2)  # sold food is in "sold" already
    net = round(value + cash["sold"] - cash["feed"] - cash["workshop_spent"], 2)
    return {"made": total, "worth": value, "unpriced": unpriced, **{k: round(v, 2) for k, v in cash.items()},
            "net": net}


def paying(context, today: Optional[date] = None) -> str:
    """For "is the homestead paying for itself?": the last twelve full months' food he kept at his store prices and
    his sales (food sold counted once, at what it sold for), against the feed and the workshop's costs, and what that leaves; what isn't counted said plainly (his time, costs not
    logged, food with no store price)."""
    from core.region import money as cash

    got = year(context, today)
    came_in = got["worth"] + got["sold"]
    went_out = got["feed"] + got["workshop_spent"]
    if not came_in and not went_out:
        return ("Nothing to weigh yet: log eggs in the flock book, harvests by weight, sales in the workshop ledger and "
                "the feed you buy, and tell me what eggs and produce cost at the store, and I'll say whether it pays.")
    verdict = "it's ahead" if got["net"] > 0 else "it's behind" if got["net"] < 0 else "it's even"
    said = (f"Over the last twelve full months, {verdict} by {cash(abs(got['net']))}: {cash(got['worth'])} of food you kept, "
            f"at your store prices, and {cash(got['sold'])} in sales, against {cash(got['feed'])} of feed and "
            f"{cash(got['workshop_spent'])} of workshop costs.")
    if got["unpriced"]:
        said += " Not valued: " + ", ".join(got["unpriced"]) + " (tell me the store price)."
    return said + " Not counted: your time, and any cost you haven't logged (seed, fencing, fuel)."
