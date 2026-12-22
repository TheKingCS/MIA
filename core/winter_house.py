"""
core.winter_house
===================

The house through a freeze, in code (a winter sweep, 2026-12-02: each went to the model):

- **Drip tonight?** (`drip_tonight`): tonight's low from his town's forecast (core/weather.card: the lower of today's
  and tomorrow's lows), against the point where pipes in unheated places are at risk (`RISK_F`, 20 F, the Red Cross's
  and the insurers' rule of thumb): yes, and what else to do, or no; asks for his town when there's no forecast.
- **Keeping pipes from freezing** (`keep_pipes`) and **the well's pump** (`keep_well`): the usual steps, safe ones only
  (heat tape and well-house heaters rated for it, never an open flame or a bare heat lamp near wood).
- **When pipes freeze** (`freeze_point`): water at 32 F, a pipe in an unheated space at risk from about 20 F outside.
- **Propane's days** (`propane_lasts`): so many gallons (91,500 BTU each) at a house's usual winter burn (3 to 6
  gallons a day for a furnace in cold weather), a tank's percent left read; so many pounds on a grill, heater or camp
  stove; the tank filled to 80%. A fresh review (2026-12-02) fixed a grill's tank said as a furnace's, tonight's low
  read from this morning's, and Fahrenheit advice to a Celsius forecast.
- **When to order propane** (`propane_order`, a sweep 2026-12-03): his tank's readings worked out to the day it
  reaches 20%.
- **A winter's propane** (`propane_winter`, a sweep 2026-12-03): a house's winter heat (40 to 80 million BTU) through
  a 95% furnace, in gallons and at his price or a typical one.
- **Banking a wood stove** (`bank_stove`): an overnight burn, safely.
- **The cold said** (`cold_now`, sweep 332): "it's 15 degrees out" is what to do at that cold (pipes and the animals'
  water below `RISK_F`; hoses, tender plants and water at freezing).

Typical figures, said as such. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

RISK_F = 20
BTU_A_GALLON = 91_500
HOUSE_GALLONS_A_DAY = (3, 6)


def _f(value: float, unit: str) -> float:
    """Pure logic. A temperature in Fahrenheit, from his forecast's unit."""
    return value * 9 / 5 + 32 if str(unit).upper().lstrip("°").startswith("C") else value


def _in_unit(fahrenheit: float, unit: str) -> str:
    """Pure logic. A Fahrenheit figure said in his forecast's unit: "20 F" or "-7 °C"."""
    if str(unit).upper().lstrip("°").startswith("C"):
        return f"{round((fahrenheit - 32) * 5 / 9):g} °C"
    return f"{fahrenheit:g} F"


def _number(value) -> bool:
    """Pure logic. Whether a forecast field is a real number (never a True or a string)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def tonight_low(card: dict, now=None) -> Optional[float]:
    """Pure logic. Tonight's low from his forecast: the coldest hour from now until 10 in the morning (the card's
    hourly temperatures), else tomorrow's low (the night's coldest is near dawn), else today's; None without one.
    Never this morning's low, already past (the review, 2026-12-02)."""
    from datetime import datetime, timedelta

    now = now or datetime.now()
    morning = (now + timedelta(days=1 if now.hour >= 10 else 0)).replace(hour=10, minute=0, second=0, microsecond=0)
    temps = []
    for hour in card.get("hours") or []:
        try:
            when = datetime.fromisoformat(str(hour.get("time")))
        except (TypeError, ValueError):
            continue
        if now - timedelta(hours=1) <= when <= morning and _number(hour.get("temp")):
            temps.append(float(hour["temp"]))
    if temps:
        return min(temps)
    tomorrow = card.get("tomorrow") if isinstance(card.get("tomorrow"), dict) else {}
    for value in (tomorrow.get("low"), card.get("low")):
        if _number(value):
            return float(value)
    return None


def drip_tonight(context, words: str = "", now=None) -> str:
    """For "should I drip my faucets tonight?": tonight's low (`tonight_low`) against `RISK_F`, with what to do, the
    thresholds in his forecast's own unit; asks for his town without a forecast."""
    from core import weather

    try:
        got = weather.card(context) or {}
    except Exception:  # noqa: BLE001
        log.exception("Drip tonight: no forecast")
        got = {}
    low = tonight_low(got, now) if isinstance(got, dict) else None
    if low is None:
        return ("I don't have tonight's forecast: tell me your town (\"my town is ...\") and I'll check it. The rule: "
                f"drip the faucets on outside walls when it's going below about {RISK_F} F.")
    unit = str(got.get("unit") or "°F")  # the forecast's own sign, "°F" or "°C"
    low_f = _f(low, unit)
    said_low = f"{low:g}{unit if unit.startswith('°') else '°' + unit}"
    if low_f <= RISK_F:
        return (f"Yes: tonight's low is about {said_low}. Let the faucets on outside walls drip (hot and cold), open "
                f"the cabinet doors under the sinks, keep the heat at {_in_unit(55, unit)} or more, and make sure the "
                "well house or crawl space heat is on.")
    if low_f <= 32:
        return (f"Tonight's low is about {said_low}: freezing, but above the {_in_unit(RISK_F, unit)} where pipes in "
                "unheated places are at risk. Dripping isn't needed unless a pipe has frozen before at this "
                "temperature; disconnect the hoses outside.")
    return f"No: tonight's low is about {said_low}, above freezing."


_COLD_NOW = re.compile(r"^\s*(?:hey mia,?\s+)?(?:it'?s|it is|its|we'?re at|we are at|the thermometer (?:says|reads|is at)) "
                       r"(?P<minus>minus |-)?(?P<n>\d{1,2})(?: degrees?| f)?(?: (?:out|outside|out there|right now|now|"
                       r"this morning|tonight))*\s*[.!]?\s*$", re.I)


def cold_now(words: str = "", country: str = "US") -> Optional[str]:
    """Pure logic. "It's 15 degrees out" (sweep 332: the model's): what to do at that cold, in Fahrenheit, as said,
    below `RISK_F` (pipes, the animals' water, the well) or at or below freezing (hoses, tender plants, water); None
    above freezing, for words that aren't that, or where "degrees" are Celsius (any country but the US and its
    neighbours that say Fahrenheit: 15 degrees there is mild)."""
    found = _COLD_NOW.match(str(words or "").replace("’", "'"))
    if not found or str(country or "US").upper() not in ("US", "LR", "PR", "BS", "BZ", "KY", "PW", "FM", "MH"):
        return None
    temp = -int(found.group("n")) if found.group("minus") else int(found.group("n"))
    if temp > 32:
        return None
    if temp <= RISK_F:
        return (f"At {temp} F, pipes in unheated places can freeze: let the faucets on outside walls drip (hot and "
                "cold), open the cabinet doors under the sinks, keep the heat at 55 F or more, and make sure the well "
                "house or crawl space heat is on. The animals' water will ice over: break it or use heated buckets, "
                "and give them extra hay or feed, since they burn more to stay warm.")
    return (f"At {temp} F it's freezing: disconnect the hoses, cover tender plants (a sheet, not plastic touching the "
            "leaves), and check the animals' water for ice. Pipes are at risk below about 20 F.")


def keep_pipes(context=None, words: str = "") -> str:
    """For "how do I keep my pipes from freezing?": the usual steps, cheapest first."""
    return ("Keeping pipes from freezing: disconnect and drain the hoses and shut off the outside faucets from inside; "
            "insulate pipes in the crawl space, attic, garage and outside walls with foam sleeves, and seal the drafts "
            "near them; on the coldest nights (about 20 F and below) drip the faucets on outside walls and open the "
            "cabinet doors under the sinks; keep the house at 55 F or more even when you're away. For a run that "
            "always freezes, heat tape (self-regulating, UL-listed, on a GFCI outlet) under the insulation. Know where "
            "your main shut-off is before you need it.")


def keep_well(context=None, words: str = "") -> str:
    """For "how do I keep my well pump from freezing?": the well house or pit, its heat (a heater made for it or heat
    tape, never a heat lamp) and the pressure tank."""
    return ("Keeping the well's pump and lines from freezing: a submersible pump is safe below the frost line; it's "
            "the pressure tank, the pressure switch and the pipe from the well to the house that freeze. Insulate the "
            "well house or pit (rigid foam on the walls and lid, the gaps sealed), and give it heat on a thermostat: a "
            "well-house heater made for it, kept clear of anything that burns, or heat tape on the exposed pipe; never a "
            "heat lamp, they start well-house fires. A thermometer inside tells you; the lines from the well need to "
            "run below your frost depth.")


def freeze_point(context=None, words: str = "") -> str:
    """For "what temperature do pipes freeze?": water at 32 F; a pipe in an unheated place is at risk from about
    `RISK_F` outside."""
    return (f"Water freezes at 32 F, but pipes in an unheated crawl space, attic or outside wall are at risk when it's "
            f"about {RISK_F} F or colder outside, sooner with wind or a few nights in a row. Pipes inside the heated "
            "house rarely freeze.")


LB_A_GALLON = 4.24
GRILL_BTU = 25_000  # a gas grill at medium


WINTER_MMBTU = (40, 80)  # a house's heat for a winter, in millions of BTU delivered (as core/follow_on.heat_winter)


def propane_winter(context, words: str = "") -> str:
    """For "how much propane will I use this winter?" (a whole-turn sweep, 2026-12-03: it went to the model): a
    house heated by propane, a winter's heat (`WINTER_MMBTU`) through a 95% furnace (core/heat_cost's propane), in
    gallons and at his own price a gallon when he's said one, else a typical one said as typical."""
    from core import heat_cost
    from core.region import money

    fuel = next(f for f in heat_cost.FUELS if f.id == "propane")
    low, high = (m * 1_000_000 / (fuel.btu * fuel.efficiency) for m in WINTER_MMBTU)
    his = heat_cost._his_price(context, fuel)
    price = his if his else fuel.price
    whose = "at your" if his else "at a typical"
    return (f"Heating a house with propane through a winter takes about {low:,.0f} to {high:,.0f} gallons ({WINTER_MMBTU[0]} "
            f"to {WINTER_MMBTU[1]} million BTU through a 95% furnace): about {money(round(low * price), ',.0f')} to "
            f"{money(round(high * price), ',.0f')} {whose} {money(price)} a gallon. A small tight house "
            "is at the low end, a big drafty one or an older 80% furnace past the high; a water heater adds about 200 "
            "to 300 gallons a year, a range about 30 to 60. Your own fill-ups say which you are."
            + ("" if his else f" Tell me yours (\"propane is {money(2.6)} a gallon here\") for your cost."))


ORDER_AT = 20  # percent: the level propane suppliers usually ask a refill be ordered at (a week or two's lead)


def _percent_readings(context) -> list:
    """His propane tank's readings in percent, oldest first: (when, percent), from the energy source that is propane
    (or "LP"), never a reading in gallons or pounds."""
    from datetime import datetime

    store = getattr(context, "energy", None)
    if store is None:
        return []
    out = []
    for source in store.all_energy_sources():
        if not re.search(r"\b(?:propane|lp)\b", f"{source.name} {source.source_type}", re.I):
            continue
        for meter in store.energy_source_meter_names(source.source_id):
            for r in store.energy_source_readings(source.source_id, meter):
                unit = str(getattr(r, "unit", "") or "").lower()
                if unit in ("gal", "gals", "gallon", "gallons", "lb", "lbs", "pounds") or (unit and unit not in ("%", "percent")):
                    continue  # gallons or pounds are never a percent (the review)
                if unit in ("%", "percent") or "level" in meter.lower() or "%" in meter:
                    try:
                        out.append((datetime.fromisoformat(str(r.timestamp)[:19]), float(r.value)))
                    except (TypeError, ValueError):
                        continue
    return sorted(out)


def propane_order(context, words: str = "", now=None) -> Optional[str]:
    """For "when do I need to order propane?" (a whole-turn sweep, 2026-12-03: it went to the model): his tank's last
    reading and its fall a day since his last refill (never across one), worked out to the day it reaches `ORDER_AT`
    (with its year when that's another year), percent readings only (never gallons), an "LP" tank too; one reading
    said with the level to order at; None with none logged (the model, or the tank's own question)."""
    from datetime import datetime, timedelta

    found = _percent_readings(context)
    if not found:
        return None
    now = now or datetime.now()
    last_at, last = found[-1]
    said = f"Your propane read {last:g}% on {last_at:%b} {last_at.day}"
    if last <= ORDER_AT:
        return said + f": order now (suppliers usually want the call at about {ORDER_AT}%, a week or two ahead)."
    since = 0  # the readings since his last refill (a level that went up), never across it (the review)
    for i in range(1, len(found)):
        if found[i][1] > found[i - 1][1]:
            since = i
    earlier = [(at, v) for at, v in found[since:-1] if v > last and (last_at - at).days >= 1]
    if not earlier:
        return (said + f". Order when it reaches about {ORDER_AT}%; log it again in a few days (\"propane is at 40%\") "
                "and I'll work out the day from how fast it drops.")
    first_at, first = earlier[-1]
    per_day = (first - last) / max((last_at - first_at).total_seconds() / 86400, 1)
    days = (last - ORDER_AT) / per_day
    when = last_at + timedelta(days=days)
    if when <= now:
        return said + f", dropping about {per_day:.1f}% a day: it's likely at {ORDER_AT}% already, so order now."
    day = f"{when:%b} {when.day}" + (f", {when.year}" if when.year != now.year else "")
    return (said + f", dropping about {per_day:.1f}% a day: it reaches {ORDER_AT}%, the usual time to order, about "
            f"{day} ({(when - now).days} days). Cold snaps burn it faster.")


def propane_lasts(context, words: str = "") -> str:
    """For "how long will 100 gallons of propane last?": the days at a house's usual winter burn
    (`HOUSE_GALLONS_A_DAY`); so many pounds (a 20 lb tank, a 1 lb bottle) on a grill, heater or stove, by its BTU when
    said, else a grill at medium (`GRILL_BTU`); a tank's size with the percent left read as the gallons in it; a tank
    of 100 gallons or more filled to 80%. A winter's use asked ("how much propane will I use this winter?") is
    `propane_winter`'s; when to order is `propane_order`'s."""
    if re.search(r"\bwhen\b[^?]*\border\b|\border\b[^?]*\bpropane\b[^?]*\bwhen\b|\bneed (?:more |to order )?propane\b",
                 str(words or ""), re.I):
        ordered = propane_order(context, words)
        if ordered:
            return ordered
    if re.search(r"\bhow much (?:propane|lp)\b[^?]*\b(?:winter|year|season)\b", str(words or ""), re.I):
        return propane_winter(context, words)
    said = re.sub(r"(?<=\d),(?=\d{3}\b)", "", str(words or ""))
    found = re.search(r"\b(\d+(?:\.\d+)?)\s*-?\s*(gal(?:lons?)?|lb|lbs|pounds?)\b", said, re.I)
    if not found:
        return ("How many gallons? A gallon of propane holds about 91,500 BTU; a house's furnace burns about 3 to 6 "
                "gallons a day in cold weather.")
    amount = float(found.group(1))
    by_pound = found.group(2).lower().startswith(("lb", "pound"))
    gallons = amount / LB_A_GALLON if by_pound else amount
    percent = re.search(r"\b(\d{1,3})\s*%|\b(\d{1,3}) percent\b", said)
    left = ""
    if percent and not by_pound:
        share = float(percent.group(1) or percent.group(2)) / 100
        if 0 < share <= 1:
            left = f" ({share:.0%} of a {amount:g} gallon tank)"
            gallons = amount * share
    btu = gallons * BTU_A_GALLON
    rated = re.search(r"\b(\d[\d.]*)\s*(k)?\s*btu\b", said, re.I)
    if rated:
        per_hour = float(rated.group(1)) * (1000 if rated.group(2) else 1)
        if per_hour > 0:
            return (f"{gallons:,.1f} gallons{left} hold about {btu:,.0f} BTU: about {btu / per_hour:,.0f} hours at "
                    f"{per_hour:,.0f} BTU an hour on high, longer turned down.")
    if by_pound or re.search(r"\b(?:grill|heater|stove|burner|lantern|fryer|torch|bottle|cylinder)\b", said, re.I):
        grill = btu / GRILL_BTU
        small = " A 1 lb bottle runs a camp stove's burner about 2 hours on high, a lantern 6 to 12." if amount <= 2 \
            and by_pound else ""
        hours = f"{grill:,.0f} hours" if grill >= 2 else f"{grill * 60:,.0f} minutes"
        return (f"{amount:g} {'lb' if by_pound else 'gallons'} of propane hold about {btu:,.0f} BTU: about {hours} "
                f"on a gas grill at medium, less on high; on a heater, divide by its BTU rating (say it, like "
                f"\"on a 30,000 BTU heater\").{small}")
    low, high = HOUSE_GALLONS_A_DAY
    tank = ""
    if re.search(r"\btank\b", said, re.I) and gallons >= 100 and not left:
        tank = (f" If that's the tank's size, it's filled to 80%, about {gallons * 0.8:,.0f} gallons: about "
                f"{gallons * 0.8 / high:,.0f} to {gallons * 0.8 / low:,.0f} days.")
    return (f"{gallons:,.0f} gallons of propane{left} last a house's furnace about {gallons / high:,.0f} to "
            f"{gallons / low:,.0f} days in cold weather (3 to 6 gallons a day; more for a big, drafty house or a "
            f"hard cold snap, much longer in mild weather).{tank} Log the tank's percentage now and then and I'll say "
            "your own rate.")


def bank_stove(context=None, words: str = "") -> str:
    """For "how do I bank a wood stove overnight?": an overnight burn, safely."""
    return ("Banking a wood stove for the night: rake the coals toward the front, load big, dry splits tight together "
            "on top (oak and other dense hardwood last longest), let them burn hot for 15 to 30 minutes until they're "
            "charred and the flue is hot, then turn the air down, not shut. A fire smothered on wet or green wood makes "
            "creosote fast. Keep the smoke and CO alarms working, and never leave the door open.")


def register_winter_house_actions(registry) -> None:
    """Registers drip_tonight, keep_pipes, keep_well, freeze_point, propane_lasts and bank_stove (Power's and the
    house's): read only."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, description, phrases in (
        ("drip_tonight", drip_tonight, "Whether to drip the faucets tonight, from tonight's forecast low.",
         ("drip my faucets", "drip the faucets", "pipes freeze tonight")),
        ("keep_pipes", keep_pipes, "How to keep pipes from freezing.", ("keep my pipes from freezing",)),
        ("keep_well", keep_well, "How to keep a well pump and its lines from freezing.", ("well pump from freezing",)),
        ("freeze_point", freeze_point, "At what temperature pipes freeze.", ("temperature do pipes freeze",)),
        ("propane_lasts", propane_lasts, "How long so many gallons of propane last a house or an appliance.",
         ("how long will propane last", "gallons of propane last")),
        ("bank_stove", bank_stove, "How to bank a wood stove for an overnight burn.", ("bank a wood stove",)),
    ):
        registry.register(AssistantAction(name=name, domain="power", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
