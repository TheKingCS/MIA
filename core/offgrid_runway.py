"""
core.offgrid_runway
=====================

"How long can I go off grid?" (a whole-turn sweep, 2026-12-04: it went to the model): how many days his own stores
carry him with no grid and no deliveries, each from what he has logged, and which runs out first. Facts in code; the
model only phrases them, and nothing is guessed: a part with nothing logged is said as not counted, with how to add it.

- **Power** (`power_days`): his battery's usable kWh (`power.battery_kwh`) at its newest charge reading (else full),
  over his essential loads a day (or a typical homestead's, said so), less what his solar gives back on an average day
  of the last 30 (core/power_picture); more sun than load is "keeps up on a sunny day".
- **Water** (`water_days`): his tanks' last logged gallons over his uses a day, the house's included
  (core/water_budget).
- **Propane** (`propane_days`): his tank's last percent reading and its fall a day since the last refill, to empty
  (core/winter_house's readings); with only one reading, not counted yet.

`say(context)` puts them together, the weakest first. Read-only; never a figure his records don't give.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# "how long can I go off grid?", "how many days could we last off-grid?", "how long would we last without power?"
ASK = re.compile(r"^\s*(?:hey mia,? )?(?:how (?:long|many days) (?:can|could|would) (?:i|we) (?:go|last|live|stay|get by|"
                 r"make it|hold out) (?:off[- ]?(?:the )?grid|without (?:the )?(?:grid|power|town|resupply|deliveries)|"
                 r"in an outage|if the (?:power|grid) (?:went|goes) (?:out|down))|how off[- ]?grid (?:am i|are we))"
                 r"\s*[?.!]*\s*$", re.I)


def power_days(context, today: Optional[date] = None) -> Optional[dict]:
    """{days (None when the sun keeps up), kwh, pct, need, solar, typical} for his battery over his essentials, or
    None when his battery's size isn't set."""
    from core import person_settings, power_picture

    try:
        size = float(person_settings.get(context, "power.battery_kwh", 0) or 0)
    except (TypeError, ValueError, AttributeError):
        size = 0.0
    if size <= 0:
        return None
    rows, mine = power_picture.loads(context)
    need = sum(r["kwh_day"] for r in rows)
    if need <= 0:
        return None
    charge = power_picture.battery_charge(context)
    pct = charge[0] if charge else 100.0
    solar = power_picture.solar_kwh_day(context, today or date.today()) or 0.0
    held = size * pct / 100
    days = None if solar >= need else held / (need - solar)
    return {"days": days, "kwh": size, "pct": pct, "need": need, "solar": solar, "typical": not mine,
            "read": bool(charge)}


def water_days(context) -> Optional[dict]:
    """{days, gallons, a_day} for his tanks' last logged levels over every use a day, or None with no level logged
    (or no uses)."""
    from core import water_budget

    tanks = water_budget.stored(context)
    if not tanks:
        return None
    a_day = sum(u["gal_day"] for u in water_budget.uses(context))
    held = sum(t["gallons"] for t in tanks)
    if a_day <= 0:
        return None
    return {"days": held / a_day, "gallons": held, "a_day": a_day}


def propane_days(context) -> Optional[dict]:
    """{days, pct, per_day} to empty from his propane tank's percent readings since its last refill, or None with
    fewer than two readings a day or more apart (or none falling)."""
    from core.winter_house import _percent_readings

    found = _percent_readings(context)
    if len(found) < 2:
        return None
    since = 0
    for i in range(1, len(found)):
        if found[i][1] > found[i - 1][1]:
            since = i  # a refill: only what came after it
    last_at, last = found[-1]
    earlier = [(at, v) for at, v in found[since:-1] if v > last and (last_at - at).days >= 1]
    if not earlier:
        return None
    first_at, first = earlier[-1]
    per_day = (first - last) / max((last_at - first_at).total_seconds() / 86400, 1)
    if per_day <= 0:
        return None
    return {"days": last / per_day, "pct": last, "per_day": per_day}


def say(context, today: Optional[date] = None) -> str:
    """The days each logged store carries him, the first to run out named, and what isn't counted with how to add it."""
    parts, counted, missing = [], [], []
    try:
        power = power_days(context, today)
    except Exception:  # noqa: BLE001 - one part that can't be read leaves the others
        log.exception("Off-grid runway: power couldn't be read")
        power = None
    if power is None:
        missing.append(("power", "your battery's size (\"my battery is 10 kWh\")"))
    elif power["days"] is None:
        parts.append(f"power keeps up on a sunny day: your solar's {power['solar']:g} kWh a day covers the "
                     f"{power['need']:g} kWh essentials")
    else:
        counted.append(("power", power["days"]))
        parts.append(f"power about {power['days']:.1f} days ({power['kwh']:g} kWh at {power['pct']:g}%"
                     + ("" if power["read"] else " if it's full") + f", {power['need']:g} kWh a day of "
                     + ("typical " if power["typical"] else "your ") + "essentials"
                     + (f", less {power['solar']:g} kWh of sun" if power["solar"] else "") + ")")
    try:
        water = water_days(context)
    except Exception:  # noqa: BLE001
        log.exception("Off-grid runway: water couldn't be read")
        water = None
    if water is None:
        missing.append(("water", "a tank's level (\"the cistern is at 900 gallons\")"))
    else:
        counted.append(("water", water["days"]))
        parts.append(f"water about {water['days']:.0f} days ({water['gallons']:g} gallons stored, about "
                     f"{water['a_day']:g} a day with the house)")
    try:
        propane = propane_days(context)
    except Exception:  # noqa: BLE001
        log.exception("Off-grid runway: propane couldn't be read")
        propane = None
    if propane is None:
        missing.append(("propane", "the tank's percent twice, a few days apart (\"propane is at 60%\")"))
    else:
        counted.append(("propane", propane["days"]))
        parts.append(f"propane about {propane['days']:.0f} days to empty ({propane['pct']:g}%, dropping "
                     f"{propane['per_day']:.1f}% a day)")
    if not parts:
        return ("I can't say yet: nothing I'd count is logged. Tell me " + "; ".join(f"for {what}, {how}" for what, how
                                                                                   in missing)
                + ", and I'll work out the days each one carries you.")
    said = "Off grid, from what you've logged: " + "; ".join(parts) + "."
    if counted:
        first, days = min(counted, key=lambda c: c[1])
        said += f" {first.capitalize()} runs out first, in about {days:.0f} days." if len(counted) > 1 else ""
    if missing:
        said += " Not counted: " + "; ".join(f"{what} (tell me {how})" for what, how in missing) + "."
    return said + " Food stores aren't counted yet."


def reply(context, text: str, today: Optional[date] = None) -> Optional[str]:
    """`say` for the words `ASK` hears; None otherwise."""
    if not ASK.match((text or "").replace("’", "'")):
        return None
    return say(context, today)
