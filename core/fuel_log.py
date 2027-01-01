"""
core.fuel_log
===============

Fill-ups and gas mileage (a sweep, 2026-12-01: "what's my gas mileage?" went to the model with nothing to read, and
"when is my truck due for an oil change?" had no miles logged). One sentence does three things it used to take three
screens for:

- **Logging a fill-up** (`log_fill`): "filled up the truck with 15 gallons for $52 at 52,300 miles" keeps the gallons
  on the vehicle's own Fuel meter (core/maintenance_manager.log_asset_reading, with the odometer and the cost in its
  note), the odometer on its mileage upkeep (each task whose trigger is mileage, `log_reading`, so "when is the oil
  change due?" can answer) or its Odometer meter, and the money as a Transportation expense tagged to the vehicle (so
  its cost of ownership counts it, core/homestead_costs). Only what's said is kept; nothing is guessed:
  - it's a fill-up only when it says "filled up", or gas, fuel or diesel by name (never rain, honey or a gas can),
    with one gallon figure and at most one amount (`parse`);
  - the odometer only beside "miles", "k" or "odometer" (never a street number or "300 miles since last fill"), and
    never below the vehicle's last one or more than `MAX_TANK_MILES` above it (then it's said back, not kept, so an
    oil change's due date is never broken);
  - the vehicle is the one his words name best, or his one vehicle when nothing else is named ("in the boat" isn't
    the truck's); with two and none named, he's asked to say it again with the vehicle;
  - the same fill-up said twice the same day is kept once.
- **Gas mileage** (`say_mpg`): from the fill-ups with an odometer, in odometer order, each tank's miles over every
  gallon put in since the last one (`tanks`, the full-tank method, a fill-up with no odometer counted in the next),
  tanks outside 3 to 100 mpg left out; the last tank and the average of the last five, the cost a mile when the
  fill-ups carry their cost, and this month's gas; without two such fill-ups, how to start.

Read and write through the stores' own methods, which write through atomic_write, so "undo that" restores them.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

METER = "Fuel"
MAX_TANK_MILES = 2000  # an odometer more than this past the last one is checked, never kept
MPG_RANGE = (3.0, 100.0)  # a tank outside it is a misread or a missed fill-up
_GALLONS = re.compile(r"(\d+(?:\.\d+)?)\s*(?:gallons?|gal)\b", re.I)
_COST = re.compile(r"(?:\$\s?(\d[\d,]*(?:\.\d+)?)|(\d[\d,]*(?:\.\d+)?)\s*(?:dollars|bucks))", re.I)
_PER_GALLON = re.compile(r"(?:\$\s?)?(\d+(?:\.\d+)?)\s*(?:a|per|/)\s*(?:gallon|gal)\b", re.I)
_MILES = re.compile(r"(?:odometer(?: (?:at|is|was|reads|read|says|of))?\s+(?P<o>\d{1,3}(?:,\d{3})+|\d{3,7}|\d+(?:\.\d+)?\s*k)\b|"
                    r"(?P<n>\d{1,3}(?:,\d{3})+|\d{3,7})\s*(?:miles|mi)\b|(?P<k>\d+(?:\.\d+)?)\s*k\b(?:\s*(?:miles|mi)\b)?)",
                    re.I)
_TRIP = re.compile(r"\s*(?:miles\s+|mi\s+)?(?:since|on (?:this|that|the) tank|this trip|trip|driven|ago)\b", re.I)
_FILLED = re.compile(r"^\s*(?:hey mia,? )?(?:i |we )?(?:just )?(?:filled up|fill(?:ed)? up|fill(?:ed)? (?:the|my|our) "
                     r"[a-z0-9 -]{2,30}? up|topped (?:off|up))\b", re.I)
_BOUGHT = re.compile(r"^\s*(?:hey mia,? )?(?:i |we )?(?:just )?(?:got|put|bought|paid|spent|pumped)\b", re.I)
# "I put 15 gallons in the truck for 48 dollars" (sweep 327: only noted): gallons put in a road vehicle are its fuel
_INTO_VEHICLE = re.compile(r"\b\d+(?:\.\d+)?\s*(?:gallons?|gal)\s+(?:in|into)\s+(?:the|my|our)\s+(?:[a-z]+\s+)?(?:truck|car|"
                           r"van|suv|jeep|pickup|vehicle)\b", re.I)
_FUEL_WORD = re.compile(r"\b(?:gas|gasoline|fuel|diesel|unleaded|premium|regular)\b", re.I)
_NOT_FUEL = re.compile(r"\b(?:water|milk|paint|propane|diesel exhaust|def|oil|coolant|antifreeze|kerosene|rain|honey|"
                       r"syrup|sap|gas can|fuel can|jerry ?can|can of|jug|bucket|cistern|barrel|tank of water|"
                       r"rain barrel)\b", re.I)
_OTHER_MACHINE = re.compile(r"\b(?:in|into|for) (?:the|my|our) (boat|chainsaw|saw|mower|tractor|atv|utv|side by side|"
                            r"generator|tiller|splitter|log splitter|snowblower|snow blower|motorcycle|four wheeler|"
                            r"camper|rv|jet ski)\b", re.I)
_STOP = {"the", "my", "our", "old", "new", "and", "a", "an", "his", "her", "of"}


def _note_value(note: str, key: str) -> Optional[float]:
    """Pure logic. A number kept in a fill-up's note ("odometer=52300 cost=52.0"), or None."""
    found = re.search(rf"\b{key}=(\d+(?:\.\d+)?)", str(note or ""))
    return float(found.group(1)) if found else None


def parse(words: str) -> Optional[dict]:
    """Pure logic. {gallons, cost, miles} from a fill-up said aloud, or None when it isn't one: "filled up", or got,
    put, bought or paid for gas, fuel or diesel by name (or gallons put in the truck or car, sweep 327); never rain, honey, water, propane or a gas can, never two
    gallon figures or two amounts (two things said at once are the model's). A price a gallon is multiplied out; the
    odometer only beside "miles", "k" or "odometer", never a trip's miles ("300 miles since last fill")."""
    said = str(words or "")
    if not (_FILLED.match(said) or (_BOUGHT.match(said) and (_FUEL_WORD.search(said) or _INTO_VEHICLE.search(said)))) \
            or _NOT_FUEL.search(said):
        return None
    gallons = list(_GALLONS.finditer(said))
    if len(gallons) != 1:
        return None
    count = float(gallons[0].group(1))
    per = _PER_GALLON.search(said)
    costs = [c for c in _COST.finditer(said) if not (per and c.start() >= per.start() and c.end() <= per.end())]
    if len(costs) > 1:
        return None  # two amounts: which is the gas is the model's to ask
    if costs and re.match(r"\s+on\s+(?!gas\b|fuel\b|diesel\b|it\b|that\b)\w", said[costs[0].end():], re.I):
        return None  # "and spent $10 on snacks": money for something else in the same sentence
    if per:
        amount = round(float(per.group(1)) * count, 2)
    elif costs:
        amount = float((costs[0].group(1) or costs[0].group(2)).replace(",", ""))
    else:
        amount = None
    odometer = None
    for found in _MILES.finditer(said):
        if _TRIP.match(said[found.end():]) or re.search(r"\b(?:drove|went|got)\s*$", said[:found.start()], re.I):
            continue  # "300 miles since last fill", "drove 300 miles": a trip, never the odometer
        raw = (found.group("o") or found.group("n") or found.group("k") or "").replace(",", "").strip()
        thousands = found.group("k") is not None or raw.lower().endswith("k")
        value = float(raw.rstrip("kK").strip()) * (1000 if thousands else 1)
        if value >= 100:
            odometer = value
            break
    return {"gallons": count, "cost": amount, "miles": odometer}


def _vehicles(context) -> list:
    """His vehicles in Maintenance (the Vehicle category), or []."""
    maintenance = getattr(context, "maintenance", None)
    return [a for a in (maintenance.all_assets() if maintenance is not None else [])
            if getattr(a, "category", "") == "Vehicle"]


def _name_words(name: str) -> list[str]:
    """Pure logic. An asset name's own words, lowercased, without "the", "my", "old"... ("The Red Truck" red, truck)."""
    return [w for w in re.findall(r"[a-z0-9][a-z0-9-]*", str(name or "").lower()) if w not in _STOP]


def vehicle_named(context, words: str):
    """(the vehicle his words name best, or his one vehicle when they name nothing else; None) and a question when
    it can't be told. Names match by whole words; the one with the most of its words said wins, a whole name said
    over part of one ("the red truck" over the blue one, "the truck" over "Truck Bed Cover"); "in the boat" when the
    boat isn't one of his vehicles is never the truck's."""
    cars = _vehicles(context)
    if not cars:
        return None, None
    said = set(re.findall(r"[a-z0-9][a-z0-9-]*", str(words or "").lower())) - _STOP
    scored = []
    for car in cars:
        own = _name_words(car.name)
        hits = sum(1 for w in own if w in said)
        if hits:
            scored.append((hits == len(own), hits, -len(own), car))
    if scored:
        scored.sort(key=lambda s: (s[0], s[1], s[2]), reverse=True)
        best = scored[0]
        if len(scored) == 1 or best[:3] != scored[1][:3]:
            return best[3], None
        return None, ("Which one: " + " or ".join(s[3].name for s in scored[:3]) + "? Say the fill-up again with it "
                      "named.")
    other = _OTHER_MACHINE.search(str(words or ""))
    if other:
        return None, None  # the boat's or the chainsaw's, never the truck's
    if len(cars) == 1:
        return cars[0], None
    return None, "Which one: " + " or ".join(a.name for a in cars[:3]) + "? Say the fill-up again with it named."


def _last_odometer(context, car) -> Optional[float]:
    """The vehicle's highest odometer known: its fill-ups', its mileage tasks' readings and its Odometer meter's."""
    maintenance = context.maintenance
    seen = [f["miles"] for f in fills(context, car) if f["miles"] is not None]
    for task in _mileage_tasks(context, car):
        try:
            seen += [float(r.value) for r in maintenance.readings_for_task(task.task_id)]
        except Exception:  # noqa: BLE001 - a stand-in without readings
            pass
    try:
        seen += [float(r.value) for r in maintenance.asset_readings(car.asset_id, "Odometer")]
    except Exception:  # noqa: BLE001
        pass
    return max(seen) if seen else None


def _mileage_tasks(context, car) -> list:
    """The vehicle's upkeep tasks triggered by mileage (core/business_use reads the odometer from the same)."""
    return [t for t in context.maintenance.tasks_for_asset(car.asset_id)
            if getattr(t, "trigger_type", "") == "mileage"
            or (getattr(t, "trigger_type", None) is None and str(getattr(t, "meter_unit", "")).lower().startswith("mile"))]


def log_fill(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """Keeps a fill-up (see the module's opening) and says back what was kept, with the tank's mileage when there's
    one; None when the words aren't a fill-up or he has no vehicle (the model has it)."""
    from core.region import money

    today = today or date.today()
    got = parse(words)
    if got is None:
        return None
    car, ask = vehicle_named(context, words)
    if car is None:
        return ask  # None (no vehicle, or another machine's): the model's
    maintenance = context.maintenance
    before = fills(context, car)
    if any(f["on"] == today.isoformat() and f["gallons"] == got["gallons"] and f["cost"] == got["cost"]
           and f["miles"] in (got["miles"], None) for f in before):  # said twice (an odometer not kept is None)
        return f"That fill-up is already logged for the {car.name} today."
    odometer, checked = got["miles"], ""
    if odometer is not None:
        last = _last_odometer(context, car)
        if last is not None and not last < odometer <= last + MAX_TANK_MILES:
            checked = (f" I didn't keep {odometer:,.0f} miles: the last odometer I have is {last:,.0f}, so check it and "
                       "tell me again.")
            odometer = None
    note = " ".join(f"{k}={v:g}" for k, v in (("odometer", odometer), ("cost", got["cost"])) if v is not None)
    maintenance.log_asset_reading(car.asset_id, METER, got["gallons"], unit="gal", note=note)
    parts = [f"Logged {got['gallons']:g} gallons for the {car.name}"]
    if odometer is not None:
        tasks = _mileage_tasks(context, car)
        for task in tasks:  # its oil change and the rest read the odometer from their own series
            maintenance.log_reading(task.task_id, odometer, unit=task.meter_unit or "miles", note="From a fill-up",
                                    share=False)  # each task is logged here itself
        if not tasks:
            maintenance.log_asset_reading(car.asset_id, "Odometer", odometer, unit="miles", note="From a fill-up")
        parts.append(f"at {odometer:,.0f} miles")
    if got["cost"]:
        budget = getattr(context, "budget", None)
        try:
            if budget is not None:
                budget.add_expense(amount=got["cost"], category="Transportation",
                                   description=f"Gas ({got['gallons']:g} gal) for the {car.name}", asset_id=car.asset_id)
                parts.append(f"{money(got['cost'])} as Transportation")
        except Exception:  # noqa: BLE001 - the gallons are kept; the money is said as not
            log.exception("Couldn't keep the fill-up's cost")
            parts.append(f"but not the {money(got['cost'])}: add it in Money")
    out = ", ".join(parts) + "." + checked
    if odometer is not None:
        made = tanks(fills(context, car))
        if made and made[-1]["to"] == odometer:
            out += f" That tank went {made[-1]['miles']:,.0f} miles: {made[-1]['mpg']:.1f} mpg."
    elif not checked:
        out += " Say the odometer next time (\"at 52,300 miles\") and I'll work out the mileage."
    return out


def fills(context, car) -> list[dict]:
    """A vehicle's fill-ups in the order logged: [{on, gallons, miles, cost}] from its Fuel meter."""
    maintenance = getattr(context, "maintenance", None)
    if maintenance is None:
        return []
    out = []
    for r in maintenance.asset_readings(car.asset_id, METER):
        out.append({"on": str(getattr(r, "timestamp", ""))[:10], "gallons": float(r.value),
                    "miles": _note_value(getattr(r, "note", ""), "odometer"),
                    "cost": _note_value(getattr(r, "note", ""), "cost"), "at": str(getattr(r, "timestamp", ""))})
    return sorted(out, key=lambda f: f["at"])


def tanks(rows: list[dict]) -> list[dict]:
    """Pure logic. Each tank between two fill-ups with an odometer, in odometer order: {from, to, miles, gallons,
    mpg, cost}, the gallons every fill-up put in after the first up to the second (one without an odometer counted
    in); a tank outside `MPG_RANGE` (a misread, a missed fill-up) left out."""
    out, last, gallons, cost = [], None, 0.0, 0.0
    for f in rows:
        if last is None:
            if f["miles"] is not None:
                last = f["miles"]
            continue
        gallons += f["gallons"]
        cost += f["cost"] or 0
        if f["miles"] is None:
            continue
        if f["miles"] <= last:
            continue  # out of order or the same reading again: wait for a higher one
        driven = f["miles"] - last
        mpg = driven / gallons if gallons else 0
        if MPG_RANGE[0] <= mpg <= MPG_RANGE[1]:
            out.append({"from": last, "to": f["miles"], "miles": driven, "gallons": gallons, "mpg": mpg,
                        "cost": cost or None})
        last, gallons, cost = f["miles"], 0.0, 0.0
    return out


def _example() -> str:
    """A fill-up said aloud, its amount in his currency."""
    from core.region import money

    return f"\"filled up the truck with 15 gallons for {money(52, ',.0f')} at 52,300 miles\""


def say_mpg(context, words: str = "", today: Optional[date] = None) -> str:
    """For "what's my gas mileage?": each vehicle's (or the one named) last tank and the average of the last five,
    its cost a mile, and this month's gas; how to start without two fill-ups with an odometer."""
    from core.region import money

    today = today or date.today()
    cars = _vehicles(context)
    if not cars:
        return f"Add your vehicle in Garage, then tell me each fill-up ({_example()}) and I'll work out its mileage."
    car, _ask = vehicle_named(context, words)
    out = []
    for c in ([car] if car is not None else cars):
        rows = fills(context, c)
        made = tanks(rows)
        month = sum(f["cost"] or 0 for f in rows if f["on"][:7] == today.strftime("%Y-%m"))
        if not made:
            out.append(f"The {c.name}: no two fill-ups with an odometer yet; tell me the next ones with the miles "
                       f"({_example()}) and I'll work out its mileage.")
            continue
        recent = made[-5:]
        average = sum(t["miles"] for t in recent) / sum(t["gallons"] for t in recent)
        line = (f"The {c.name}: {made[-1]['mpg']:.1f} mpg on the last tank, {average:.1f} averaged over the last "
                f"{len(recent)}")
        costed = [t for t in recent if t["cost"]]
        if costed:
            line += f", about {money(sum(t['cost'] for t in costed) / sum(t['miles'] for t in costed))} a mile in gas"
        if month:
            line += f"; {money(month)} on gas this month"
        out.append(line + ".")
    return " ".join(out)


def register_fuel_actions(registry) -> None:
    """Registers log_fill_up (keeps a fill-up) and gas_mileage (read only)."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    registry.register(AssistantAction(
        name="log_fill_up", domain="maintenance", parameters=words, prompt_arg="question",
        description="Keep a fill-up as he said it: the gallons on the vehicle's fuel meter, the odometer for its "
                    "mileage upkeep, and the cost as a Transportation expense. Undoable.",
        handler=lambda c, a: log_fill(c, str(a.get("question") or "")) or f"Tell me the gallons, like {_example()}.",
        trigger_phrases=("filled up", "fill up the truck", "gallons of gas", "fill-up")))
    registry.register(AssistantAction(
        name="gas_mileage", domain="maintenance", parameters=words, prompt_arg="question",
        description="His vehicle's gas mileage from his fill-ups: the last tank, the average, the cost a mile and this "
                    "month's gas.",
        handler=lambda c, a: say_mpg(c, str(a.get("question") or "")),
        trigger_phrases=("gas mileage", "miles per gallon", "mpg", "fuel economy", "spend on gas a mile")))
