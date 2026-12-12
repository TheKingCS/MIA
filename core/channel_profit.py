"""
core.channel_profit
=====================

True profit by channel and by event, and break-even before applying to one (docs/future/MAKER_BUSINESS_OS_PLAN.md
section 6, "Money"). Sales alone flatter Etsy and festivals; what he keeps is the sales less the channel's fees, the
booth, the gas, the materials of what sold, against his hours.

**The sales** are the workshop ledger's (the same reading as core/sales_insights.py: its `place_of` says where each
sold): Etsy, a market day (each market day is one event), custom orders, or direct.

**The costs, all his own settings** (`profit.settings`), each with a typical default said as typical and to check
against his own statements (`TYPICAL`, US rates as of late 2026; MIA never presents them as his):
- Etsy: a listing fee per sale, a transaction percent, and payment processing (percent + fixed);
- card sales at markets (Square): percent + fixed, on the share of market sales he takes by card (`card_share_pct`;
  every market sale counts as card until he says how much is cash, which overstates the fee, never understates it);
- booth fee and miles: per place (`booth_fees`, `miles`) or per market day (`events`), gas at his mile rate
  (`mile_rate`, else the IRS rate he entered for the year in core/business_use.py; without one, gas isn't counted
  and that's said);
- materials of what sold: the build's cost each (core/job_manager.Job.cost_each), else the product's materials a piece
  (core/product_pricing.per_piece); a sale with neither is counted as unknown, never guessed;
- his hours: making hours a piece (product_pricing) and booth hours per place when he set them.

**Reading.** `by_channel(context, today)` and `by_event(context, today)` (pure arithmetic in `tally`, `fees_for`);
`break_even(context, booth_fee, miles, days, place)` is how many pieces and how much money an event needs to pay for
itself, from his average sale a piece and what it costs him, against his typical day at that place when he has one
(sales_insights.by_place). `say(context, words)` answers "which channel makes me the most?" and "is the fair worth
it at $150 and 80 miles?". Read only, except the settings.
"""

from __future__ import annotations

import math
import re
from collections import defaultdict
from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger
from core.maker_store import MakerStore, day, money, number, store_for

log = get_logger(__name__)

WINDOW_DAYS = 365
ETSY, MARKET, ORDERS, DIRECT = "Etsy", "markets", "custom orders", "direct sales"

# Typical US rates as of late 2026; his own statements are what count (said as typical whenever used).
TYPICAL = {
    "etsy_listing_fee": 0.20,  # per listing, renewed per sale
    "etsy_transaction_pct": 6.5,  # of the item price and shipping
    "etsy_processing_pct": 3.0,  # Etsy Payments, US
    "etsy_processing_fixed": 0.25,
    "square_pct": 2.6,  # Square in person, US
    "square_fixed": 0.15,
    "card_share_pct": 100.0,  # every market sale counted as card until he says how much is cash
}
SETTING_KEYS = tuple(TYPICAL) + ("mile_rate",)


class ProfitSettings(MakerStore):
    """His cost settings (`channel_profit.json` settings): the fee keys of TYPICAL, `mile_rate`, `booth_fees` and
    `miles` by place key, `booth_hours` by place key, and `events` by market id ({booth_fee, miles, booth_hours})."""

    FILE = "channel_profit.json"
    ATTR = "channel_profit"
    LISTS = ()


def settings_book(context) -> ProfitSettings:
    """The household's profit settings, kept on the context."""
    return store_for(context, ProfitSettings)


def place_key(place: str) -> str:
    """Pure logic. A place's key for the per-place settings (lower case, single spaces)."""
    return " ".join(str(place or "").lower().split())


def rates(context) -> tuple[dict, list]:
    """(the fee rates in use, the keys that are the typical default rather than his own)."""
    own = settings_book(context).settings
    used, typical = {}, []
    for key, value in TYPICAL.items():
        if key in own:
            used[key] = float(own[key])
        else:
            used[key] = value
            typical.append(key)
    return used, typical


def mile_rate(context, year: int) -> Optional[float]:
    """His mile rate: his own setting, else the IRS rate he entered for the year (core/business_use.py), else None."""
    own = settings_book(context).settings.get("mile_rate")
    if own not in (None, ""):
        return float(own)
    try:
        from core.business_use import mileage_rate

        return mileage_rate(context, year)
    except Exception:  # noqa: BLE001 - no config on this MIA
        return None


def set_settings(context, place: str = "", market_id: str = "", **values) -> dict:
    """Saves his settings: fee rates and mile rate as given; booth_fee, miles and booth_hours for a place or a market
    day when one is named. ValueError on a bad number or a place setting with no place."""
    store = settings_book(context)
    changes = {}
    for key in SETTING_KEYS:
        value = number(values.get(key), key.replace("_", " "))
        if value is not None:
            changes[key] = value
    per = {k: number(values.get(k), k.replace("_", " ")) for k in ("booth_fee", "miles", "booth_hours")}
    per = {k: v for k, v in per.items() if v is not None}
    if per:
        if market_id:
            events = dict(store.settings.get("events") or {})
            events[market_id] = {**events.get(market_id, {}), **per}
            changes["events"] = events
        elif place:
            key = place_key(place)
            for name, field in (("booth_fee", "booth_fees"), ("miles", "miles"), ("booth_hours", "booth_hours")):
                if name in per:
                    table = dict(store.settings.get(field) or {})
                    table[key] = per[name]
                    changes[field] = table
        else:
            raise ValueError("Which place or market day is that booth fee or mileage for?")
    if not changes:
        raise ValueError("Nothing to set: give a fee, a rate, or a booth fee and miles for a place.")
    return store.set_settings(**changes)


# ---------------------------------------------------------------- pure arithmetic


def fees_for(channel: str, amount: float, sales: int, r: dict) -> float:
    """Pure logic. The channel's fees on `sales` sales totalling `amount`, at rates `r`: Etsy's listing, transaction
    and processing; Square's on the card share of market sales; none on custom orders and direct sales."""
    if channel == ETSY:
        return round(sales * r["etsy_listing_fee"] + amount * (r["etsy_transaction_pct"] + r["etsy_processing_pct"])
                     / 100 + sales * r["etsy_processing_fixed"], 2)
    if channel == MARKET:
        share = r["card_share_pct"] / 100
        return round(amount * share * r["square_pct"] / 100 + sales * share * r["square_fixed"], 2)
    return 0.0


def tally(rows: list, r: dict) -> dict:
    """Pure logic. One group of sale rows ({channel, amount, materials (None unknown), hours}) and its fixed costs
    already on the rows' group: {sales, money, fees, materials, unknown_cost, hours}."""
    by_channel = defaultdict(lambda: [0, 0.0])
    for s in rows:
        by_channel[s["channel"]][0] += 1
        by_channel[s["channel"]][1] += s["amount"]
    fees = sum(fees_for(c, a, n, r) for c, (n, a) in by_channel.items())
    return {"sales": len(rows), "money": round(sum(s["amount"] for s in rows), 2), "fees": round(fees, 2),
            "materials": round(sum(s["materials"] or 0 for s in rows), 2),
            "unknown_cost": sum(1 for s in rows if s["materials"] is None),
            "hours": round(sum(s["hours"] or 0 for s in rows), 2)}


def profit_of(t: dict, booth: float = 0.0, gas: float = 0.0) -> float:
    """Pure logic. What's kept: the money less fees, booth, gas and materials."""
    return round(t["money"] - t["fees"] - booth - gas - t["materials"], 2)


# ---------------------------------------------------------------- reading the records


def sale_rows(context, today: Optional[date] = None, days: int = WINDOW_DAYS) -> list:
    """The ledger's sales in the window: {date, channel, place, market_id, amount, pieces, materials, hours}."""
    from core.product_pricing import per_piece
    from core.sales_insights import ETSY as SI_ETSY, ORDERS as SI_ORDERS, place_of

    today = today or date.today()
    ledger = getattr(context, "ledger", None)
    if ledger is None:
        return []
    business = getattr(context, "business", None)
    markets = {m.market_id: m.place for m in getattr(business, "markets", []) or []}
    jobs = getattr(context, "jobs", None)
    try:
        pieces = per_piece(context)
    except Exception:  # noqa: BLE001 - costs that can't be read are unknown, never guessed
        pieces = {}
    since = today - timedelta(days=days)
    out = []
    for e in ledger.all_revenue():
        when = day(e.date)
        if when is None or not since <= when <= today or (e.amount or 0) <= 0:
            continue
        notes = str(e.notes or "")
        place = place_of(notes, markets)
        channel = (ETSY if place == SI_ETSY else ORDERS if place == SI_ORDERS
                   else MARKET if notes.startswith("market:") else DIRECT)
        count = float(e.quantity_sold or 0) or 1.0
        job = jobs.get_job(e.job_id) if jobs is not None and e.job_id else None
        known = pieces.get(e.product_id) if e.product_id else None
        if job is not None and job.cost_each:
            materials = float(job.cost_each) * count
        elif known:
            materials = known["materials"] * count
        else:
            materials = None
        hours = known["hours"] * count if known and known.get("timed") else 0.0
        out.append({"date": when, "channel": channel, "place": place,
                    "market_id": notes[len("market:"):] if channel == MARKET else "",
                    "amount": float(e.amount), "pieces": count, "materials": materials, "hours": hours})
    return out


def event_costs(context, market_id: str, place: str, year: int) -> dict:
    """{booth, miles, gas (None without a rate), booth_hours} for one market day, from its own settings, else its
    place's."""
    s = settings_book(context).settings
    own = (s.get("events") or {}).get(market_id, {})
    key = place_key(place)
    booth = own.get("booth_fee", (s.get("booth_fees") or {}).get(key, 0.0))
    miles = own.get("miles", (s.get("miles") or {}).get(key, 0.0))
    rate = mile_rate(context, year)
    return {"booth": float(booth or 0), "miles": float(miles or 0),
            "gas": round(float(miles or 0) * rate, 2) if rate is not None else None,
            "booth_hours": float(own.get("booth_hours", (s.get("booth_hours") or {}).get(key, 0.0)) or 0)}


def by_event(context, today: Optional[date] = None) -> list:
    """Each market day with sales in the window: {market_id, place, date, money, fees, booth, gas, miles,
    booth_hours, materials, unknown_cost, hours (making and booth), profit, per_hour}, the most kept first."""
    r, _typical = rates(context)
    groups = defaultdict(list)
    for s in sale_rows(context, today):
        if s["channel"] == MARKET:
            groups[(s["market_id"], s["place"])].append(s)
    out = []
    for (market_id, place), rows in groups.items():
        t = tally(rows, r)
        when = min(s["date"] for s in rows)
        c = event_costs(context, market_id, place, when.year)
        hours = t["hours"] + c["booth_hours"]
        kept = profit_of(t, c["booth"], c["gas"] or 0)
        out.append({**t, "market_id": market_id, "place": place, "date": when.isoformat(), "booth": c["booth"],
                    "gas": c["gas"], "miles": c["miles"], "booth_hours": c["booth_hours"], "hours": round(hours, 2), "profit": kept,
                    "per_hour": round(kept / hours, 2) if hours else None})
    return sorted(out, key=lambda x: -x["profit"])


def by_channel(context, today: Optional[date] = None) -> list:
    """Each channel in the window: {channel, money, fees, booth, gas, materials, unknown_cost, hours, profit,
    per_hour}; markets include every event's booth and gas. The most kept first."""
    r, _typical = rates(context)
    groups = defaultdict(list)
    for s in sale_rows(context, today):
        groups[s["channel"]].append(s)
    events = by_event(context, today)
    out = []
    for channel, rows in groups.items():
        t = tally(rows, r)
        booth = sum(e["booth"] for e in events) if channel == MARKET else 0.0
        gas = sum(e["gas"] or 0 for e in events) if channel == MARKET else 0.0
        hours = t["hours"] + (sum(e["booth_hours"] for e in events) if channel == MARKET else 0.0)
        kept = profit_of(t, booth, gas)
        out.append({**t, "channel": channel, "booth": round(booth, 2), "gas": round(gas, 2), "hours": round(hours, 2),
                    "profit": kept, "per_hour": round(kept / hours, 2) if hours else None})
    return sorted(out, key=lambda x: -x["profit"])


def break_even(context, booth_fee=0, miles=0, days=1, place: str = "", today: Optional[date] = None) -> dict:
    """What an event must sell to pay for itself: {fixed, gas, margin_each, average_sale, pieces, money, typical_day,
    typical_total, known}. From his market sales over the last year (all sales when he has none at markets yet):
    the average sale a piece, less its materials and the card fee. `known` False without sales to work from."""
    today = today or date.today()
    fee, trip, n = number(booth_fee, "The booth fee", 0), number(miles, "The miles", 0), number(days, "The days", 1)
    rate = mile_rate(context, today.year)
    gas = round(trip * rate, 2) if rate is not None else None
    fixed = round(fee + (gas or 0), 2)
    rows = sale_rows(context, today)
    market = [s for s in rows if s["channel"] == MARKET] or rows
    costed = [s for s in market if s["materials"] is not None]
    out = {"fixed": fixed, "booth": fee, "gas": gas, "miles": trip, "days": n or 1, "known": False, "pieces": None,
           "money": None, "average_sale": None, "margin_each": None, "typical_day": None, "typical_total": None,
           "costed": len(costed), "sales": len(market)}
    if not market:
        return out
    r, _typical = rates(context)
    pieces = sum(s["pieces"] for s in market)
    average = sum(s["amount"] for s in market) / pieces
    materials_each = (sum(s["materials"] for s in costed) / sum(s["pieces"] for s in costed)) if costed else 0.0
    card_each = fees_for(MARKET, average, 1, r)
    margin = round(average - materials_each - card_each, 2)
    out.update(known=True, average_sale=round(average, 2), margin_each=margin)
    if margin > 0:
        need = math.ceil(fixed / margin) if fixed else 0
        out.update(pieces=need, money=round(need * average, 2))
    if place:
        from core.sales_insights import by_place, rows as si_rows

        here = next((p for p in by_place(si_rows(context, today)) if place_key(p["place"]) == place_key(place)), None)
        if here:
            out.update(typical_day=here["per_day"], typical_total=round(here["per_day"] * (n or 1), 2))
    return out


# ---------------------------------------------------------------- words


_FEE_PLACES = {"etsy": "Etsy's fees", "square": "Square's fees", "paypal": "PayPal's fees", "ebay": "eBay's fees",
               "card": "the share paid by card"}


def _typical_note(context) -> str:
    """The sentence naming what's still at the typical default, in words, never the rates' key names: "Etsy's fees, Square's fees and the share paid by card are typical US figures..."; or
    ""."""
    _r, typical = rates(context)
    if not typical:
        return ""
    named = []
    for key in typical:  # "etsy_listing_fee" -> "Etsy's fees"; what's still the typical figure, in words
        said = _FEE_PLACES.get(key.split("_", 1)[0], key.split("_", 1)[0].title() + "'s fees")
        if said not in named:
            named.append(said)
    listed = named[0] if len(named) == 1 else ", ".join(named[:-1]) + " and " + named[-1]
    return " " + listed[0].upper() + listed[1:] + " are typical US figures: check your own statements and set yours."


def say_break_even(context, words: str, today: Optional[date] = None) -> str:
    """"Is it worth $150 and 80 miles?": the booth fee, miles and days read from his words, and the break-even."""
    text = str(words or "")
    fee = re.search(r"\$\s*(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*(?:dollar|booth)", text)
    trip = re.search(r"(\d+(?:\.\d+)?)\s*(?:mi\b|miles?)", text)
    span = re.search(r"(\d+)\s*days?", text)
    place = place_in(context, text)
    found = break_even(context, (fee.group(1) or fee.group(2)) if fee else 0, trip.group(1) if trip else 0,
                       span.group(1) if span else 1, place, today)
    return words_for_break_even(found, place) + _typical_note(context)


def place_in(context, words: str) -> str:
    """The place his words name: the longest of his market days' places found in them, else ""."""
    said = place_key(words)
    places = {m.place for m in getattr(getattr(context, "business", None), "markets", []) or [] if m.place}
    found = [p for p in places if place_key(p) and place_key(p) in said]
    return max(found, key=len) if found else ""


def words_for_break_even(f: dict, place: str = "") -> str:
    """Pure logic. The break-even in sentences."""
    cost = f"{money(f['booth'])} booth" + (f" and {money(f['gas'])} gas ({f['miles']:g} miles)" if f["gas"] is not None
                                           else (f"; {f['miles']:g} miles not counted: set a mile rate"
                                                 if f["miles"] else ""))
    if not f["known"]:
        return f"It costs {cost}. I can't say what it takes to cover it until you have sales logged to work from."
    if f["pieces"] is None:
        return (f"It costs {cost}, and your average sale of {money(f['average_sale'])} a piece doesn't cover its "
                "materials and card fee, so no number of pieces breaks even.")
    said = (f"It costs {cost}. At your average sale of {money(f['average_sale'])} a piece, keeping "
            f"{money(f['margin_each'])} after materials and the card fee, you break even at {f['pieces']} pieces "
            f"({money(f['money'])} in sales).")
    if f["typical_total"] is not None:
        verdict = "more than" if f["typical_total"] >= f["money"] else "less than"
        said += (f" Your typical day at {place} brings {money(f['typical_day'])}, {money(f['typical_total'])} over "
                 f"{f['days']:g} day{'s' if f['days'] != 1 else ''}: {verdict} it needs.")
    if f["costed"] < f["sales"]:
        said += f" ({f['sales'] - f['costed']} of {f['sales']} sales have no known materials cost.)"
    return said


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """Which channel and event keep the most after every cost; or the break-even when his words give a booth fee or
    miles."""
    if re.search(r"break.?even|worth (?:it|applying|going)|\$\s*\d+.*miles?|miles?.*\$\s*\d+", str(words or ""), re.I):
        return say_break_even(context, words, today)
    if getattr(context, "ledger", None) is None:
        return "The workshop ledger isn't on this MIA."
    channels = by_channel(context, today)
    if not channels:
        return "No sales in the last year yet, so there's no profit by channel to show."
    parts = ["Over the last year, what you kept after fees, booth, gas and materials: " + "; ".join(
        f"{c['channel']} {money(c['profit'])} of {money(c['money'])}"
        + (f" ({money(c['per_hour'])} an hour)" if c["per_hour"] is not None else "") for c in channels) + "."]
    events = by_event(context, today)
    if events:
        best, worst = events[0], events[-1]
        parts.append(f"Best event: {best['place']} on {best['date']}, {money(best['profit'])} kept.")
        if len(events) > 1:
            parts.append(f"Least: {worst['place']} on {worst['date']}, {money(worst['profit'])}.")
        if any(e["gas"] is None and e["miles"] for e in events):
            parts.append("Gas isn't counted: set a mile rate.")
    unknown = sum(c["unknown_cost"] for c in channels)
    if unknown:
        parts.append(f"{unknown} sales have no known materials cost, so they're counted without one.")
    return " ".join(parts) + _typical_note(context)
