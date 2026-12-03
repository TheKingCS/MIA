"""
core.power_picture
====================

The whole property's power (Zac, 2026-11-24: "will manage ... my power systems"; docs/future/SMART_AG_PLAN.md phase
A3): what has to keep running, how long the battery carries it, what the solar has been making, and the generator's
days on the fuel in his records.

**The essentials** (`loads`): the loads that must not stop, each with its watts and hours a day. His own, set by
voice ("the well pump draws 1000 watts for an hour a day": `set_power_load`, kept as `power.loads`), else the usual
figures for a homestead's (`TYPICAL`: a well pump, the aquaponics air and water pumps, a fridge, a freezer, some
lights), said as typical, never as his.

**The battery** (`power.battery_kwh`, the usable kilowatt-hours, set by voice): how many hours it carries the
essentials with no sun.

**The solar** (core/energy_manager.py): the kilowatt-hours a day his solar sources' readings show over the last 30
days, against what the essentials take. Without readings in kWh it says so.
Today's alone (`solar_today`, `say_solar`: "how much solar did I make today?", a sweep 2026-12-03) leads with the
day's logged kWh, then the 30 days' average.

**The battery's hours** (`say_battery_hours`, `battery_charge`): "how long will my batteries last?", from its size,
its newest charge reading (a "Battery Bank" energy source's % meter) and the sun's average day, with the outage when
one is on.

**Charging the bank** (`charge_time`): "how long will it take my generator to charge my batteries?", from its size,
its charge, and the charger's amps and volts or watts (a sweep, 2026-12-01).

**One load's cost** (`say_load_cost`): "how much does it cost to run my freezer?", a month and a year at his rate.

**The biggest loads** (`say_biggest`): "what's using the most power?", the essentials by kWh a day, most first.

**The generator** (core/power_ready.py): its days on the fuel in his records, as "how prepared am I?" says it.

Read-only but for the settings he says. Sensor feeds (an inverter, a charge controller) come later (the plan's
phase D); until then the readings are his.
Another common appliance not among his loads (a space heater, a CPAP) has its typical draw (`COMMON`, `common_named`). The typical fridge and chest freezer cycle (10 and 12 hours a day at their running watts: 1.5 and 0.96 kWh, Energy Star's figures), never 24 hours flat out; a load a thermostat cycles is said by `cycles`, and the rows to match are `typical_rows` and `common_rows`.
Whether to run the generator is his battery bank's charge against its chemistry's floor (`run_generator`);
the day's power use is his loads' (`use_today`).
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# The usual essentials on a homestead with an aquaponics greenhouse: (name, watts, hours a day)
TYPICAL = (("well pump", 1000, 1.0), ("aquaponics air pump", 60, 24.0), ("aquaponics water pump", 100, 24.0),
           ("refrigerator", 150, 10.0), ("chest freezer", 80, 12.0), ("lights", 60, 5.0))
LOADS_KEY = "power.loads"  # {name: {"watts", "hours"}}
# Other common appliances' typical draw, used only when the one he names isn't one of his loads (a sweep, 2026-12-02:
# "how many watts does a cpap use?", a space heater's cost each went to the model): (name, watts, hours a day)
COMMON = (("space heater", 1500, 6.0), ("CPAP", 40, 8.0), ("window air conditioner", 900, 8.0),
          ("dehumidifier", 300, 12.0), ("sump pump", 800, 1.0), ("electric water heater", 4500, 3.0),
          ("clothes dryer", 5000, 1.0), ("washing machine", 500, 1.0), ("microwave", 1100, 0.25),
          ("coffee maker", 900, 0.25), ("TV", 100, 4.0), ("laptop", 60, 6.0), ("heat lamp", 250, 24.0),
          ("stock tank heater", 1500, 8.0), ("heated waterer", 125, 12.0), ("electric fence charger", 10, 24.0),
          ("incubator", 50, 24.0), ("box fan", 75, 8.0), ("electric blanket", 100, 8.0),
          ("fish tank heater", 100, 12.0), ("central air conditioner", 3500, 8.0), ("hot water heater", 4500, 3.0),
          ("tankless water heater", 24000, 1.0))
# a load a thermostat cycles: its day's energy is its average draw, never its running watts all day
_CYCLES = r"\b(?:refrigerator|fridge|freezer|waterer|tank heater|dehumidifier)\b"


def cycles(name: str) -> bool:
    """Pure logic. Whether a load is one a thermostat cycles (a fridge, a freezer, a waterer: `_CYCLES`)."""
    import re

    return bool(re.search(_CYCLES, str(name or ""), re.I))


def typical_rows() -> list:
    """The typical homestead's essentials (`TYPICAL`) as load rows."""
    return [{"name": n, "watts": w, "hours": h, "kwh_day": round(w * h / 1000, 2)} for n, w, h in TYPICAL]


def common_rows() -> list:
    """The typical essentials and the other common appliances (`TYPICAL`, `COMMON`) as load rows: what's matched when
    the one he names isn't one of his own loads."""
    return typical_rows() + [{"name": n, "watts": w, "hours": h, "kwh_day": round(w * h / 1000, 2)}
                             for n, w, h in COMMON]


def loads(context) -> tuple[list[dict], bool]:
    """The essentials: ([{name, watts, hours, kwh_day}], his own?) from `power.loads`, else `TYPICAL`."""
    from core import person_settings

    mine = person_settings.get(context, LOADS_KEY, {}) if getattr(context, "config", None) is not None else {}
    rows = [(n, float(v.get("watts") or 0), float(v.get("hours") or 0)) for n, v in (mine or {}).items()] \
        if isinstance(mine, dict) and mine else list(TYPICAL)
    return ([{"name": n, "watts": w, "hours": h, "kwh_day": round(w * h / 1000, 2)} for n, w, h in rows],
            bool(isinstance(mine, dict) and mine))


def set_load(context, name: str, watts, hours) -> str:
    """Keeps one of his essential loads (watts, hours a day); 0 watts takes it off. Says it back."""
    from core import person_settings

    name = " ".join(str(name or "").lower().split())
    if not name:
        return "Which load: the well pump, the freezer...?"
    try:
        watts = float(watts)
        hours = float(hours) if hours not in (None, "") else 24.0
    except (TypeError, ValueError):
        return f"How many watts does the {name} draw, and how many hours a day does it run?"
    if not 0 <= watts <= 20000 or not 0 < hours <= 24:
        return "Watts should be 0 to 20,000 and hours 1 to 24 a day."
    mine = dict(person_settings.get(context, LOADS_KEY, {}) or {})
    if watts == 0:
        mine.pop(name, None)
        person_settings.put(context, LOADS_KEY, mine)
        return f"Took the {name} off your essentials."
    mine[name] = {"watts": watts, "hours": hours}
    person_settings.put(context, LOADS_KEY, mine)
    return f"Kept: the {name} draws {watts:g} watts for {hours:g} hours a day ({watts * hours / 1000:g} kWh)."


def solar_kwh_day(context, today: date) -> Optional[float]:
    """His solar's kilowatt-hours a day over the last 30 days: one meter a source (never a running or lifetime
    total), each reading by its own unit first (Wh is a thousandth of a kWh), the 30 days' sum over 30; None
    without any."""
    energy = getattr(context, "energy", None)
    if energy is None:
        return None
    since = (today - timedelta(days=29)).isoformat()
    total, found = 0.0, False
    for source in energy.all_energy_sources():
        if source.source_type != "Solar":
            continue
        meters = [m for m in energy.energy_source_meter_names(source.source_id)
                  if not re.search(r"\b(total|lifetime|cumulative)\b", m, re.I)]  # a running total isn't a day's
        for meter in meters[:1]:  # one meter a source: two kWh meters on one array aren't added together
            for r in energy.energy_source_readings(source.source_id, meter):
                if str(r.timestamp)[:10] < since:
                    continue
                unit = (r.unit or meter).lower()  # the reading's own unit first, then the meter's name
                if "kwh" in unit:
                    total += float(r.value)
                elif "wh" in unit:
                    total += float(r.value) / 1000
                else:
                    continue
                found = True
    return round(total / 30, 1) if found else None  # the 30 days' production, a day


SOLAR_DAY_MAX_KWH = 300  # past it a reading is a lifetime meter's, never one homestead array's day


def solar_today(context, today: date) -> Optional[float]:
    """His solar's kilowatt-hours today: on each Solar source, the first meter in kWh or Wh (by the reading's unit,
    else the meter's name) that has a reading today, its newest one (an inverter logs the day's running total, so the
    day's readings are never added: the review), never a meter named total, lifetime or cumulative nor a reading past
    `SOLAR_DAY_MAX_KWH` (a lifetime count); the sources added. None with no reading today."""
    energy = getattr(context, "energy", None)
    if energy is None:
        return None
    total, found = 0.0, False
    for source in energy.all_energy_sources():
        if source.source_type != "Solar":
            continue
        for meter in energy.energy_source_meter_names(source.source_id):
            if re.search(r"\b(total|lifetime|cumulative)\b", meter, re.I):
                continue
            newest = None
            for r in energy.energy_source_readings(source.source_id, meter):
                if str(r.timestamp)[:10] != today.isoformat():
                    continue
                unit = (r.unit or meter).lower()
                kwh = float(r.value) if "kwh" in unit else float(r.value) / 1000 if "wh" in unit else None
                if kwh is None or not 0 <= kwh <= SOLAR_DAY_MAX_KWH:
                    continue
                if newest is None or str(r.timestamp) > newest[0]:
                    newest = (str(r.timestamp), kwh)
            if newest is not None:
                total += newest[1]
                found = True
                break  # one meter a source
    return round(total, 2) if found else None


def use_today(context, today: Optional[date] = None) -> str:
    """For "how much power am I using today?" (a whole-turn sweep, 2026-12-03: it went to the model): his loads' kWh a
    day (`loads`; his own when he's listed them, else typical, said as typical), the three biggest, and the solar
    logged today when there is some; a meter's own reading is the real figure, said so."""
    today = today or date.today()
    rows, mine = loads(context)
    total = sum(r["kwh_day"] for r in rows)
    if not rows or not total:
        return ("I don't have your loads yet: list them on the Power page (\"the well pump draws 1000 watts for an hour "
                "a day\") and I'll add up your day.")
    top = sorted(rows, key=lambda r: -r["kwh_day"])[:3]
    whose = "your loads" if mine else "a typical homestead's essentials"
    said = (f"From {whose}, about {total:.1f} kWh a day; the biggest: "
            + "; ".join(f"{r['name']} {r['kwh_day']:.1f}" for r in top) + ".")
    solar = solar_today(context, today)
    if solar is not None:
        said += f" Your solar has made {solar:g} kWh so far today."
    return said + " Your meter's own reading is the real figure: log it morning and night and I'll say the day's."


def say_solar(context, today: Optional[date] = None) -> str:
    """For "how much solar did I make today?" (a whole-turn sweep, 2026-12-03: it went to the model): today's solar
    logged, the last 30 days' average a day and against the essentials a day; how to log it when nothing is."""
    today = today or date.today()
    rows, _mine = loads(context)
    need = sum(r["kwh_day"] for r in rows)
    day, month = solar_today(context, today), solar_kwh_day(context, today)
    if day is None and month is None:
        return ("No solar readings logged yet, so I can't say what it made. In Power, under Energy Sources, add your "
                "array as a Solar source and log its day's kWh from the inverter, and I'll keep the days and set them "
                "against your essentials.")
    parts = [f"Today: {day:g} kWh logged." if day is not None else "Nothing logged for today yet."]
    if month is not None:
        word = "more than" if month >= need else "less than"
        parts.append(f"The last 30 days averaged {month:g} kWh a day, {word} the essentials' {need:g} kWh a day.")
    return " ".join(parts)


def say(context, today: Optional[date] = None) -> str:
    """The power picture in words: the essentials a day, the battery's hours on them, the solar against them, and
    the generator's days on his fuel."""
    from core import person_settings

    today = today or date.today()
    rows, mine = loads(context)
    need = sum(r["kwh_day"] for r in rows)
    parts = [("Your essentials" if mine else "Typical essentials (tell me yours, like \"the well pump draws 1000 watts "
              "for an hour a day\")") + ": " + "; ".join(f"{r['name']} {r['watts']:g} W for {r['hours']:g} h"
                                                     for r in rows)
             + f", about {need:g} kWh a day."]
    battery = person_settings.get(context, "power.battery_kwh", 0) if getattr(context, "config", None) else 0
    if battery:
        parts.append(f"Your {float(battery):g} kWh battery carries them about {float(battery) / need * 24:.0f} hours "
                     "with no sun." if need else "")
    else:
        parts.append("No battery size set: tell me its usable kilowatt-hours, like \"my battery is 10 kWh\".")
    solar = solar_kwh_day(context, today)
    if solar is None:
        parts.append("No solar readings in kWh in the last 30 days, so I can't set the panels against them.")
    else:
        word = "more than" if solar >= need else "less than"
        parts.append(f"Your solar averaged {solar:g} kWh a day over the last 30 days: {word} the essentials take.")
    try:
        from core.power_ready import say as generator

        parts.append(generator(context))
    except Exception:  # noqa: BLE001 - the generator line is one part
        log.exception("The power picture couldn't read the generator")
    parts.append("The greenhouse's own battery and load-shedding are the greenhouse node's; this is the house side.")
    return " ".join(p for p in parts if p)


def say_biggest(context) -> str:
    """For "what's using the most power?": the essentials by what they take a day, most first (his own figures, or
    the typical homestead's said as typical)."""
    rows, mine = loads(context)
    rows = sorted(rows, key=lambda r: -r["kwh_day"])
    if not rows:
        return "No loads to compare: tell me one, like \"the well pump draws 1000 watts for an hour a day\"."
    top = "; ".join(f"{r['name']} {r['kwh_day']:g} kWh a day ({r['watts']:g} W for {r['hours']:g} h)" for r in rows[:3])
    said = f"The most power a day: {top}."
    if not mine:
        said += (" These are a typical homestead's figures, not yours: tell me your own (\"the freezer draws 150 watts for "
                 "8 hours a day\") and I'll use them; a plug-in watt meter shows what each one really draws.")
    return said


def battery_charge(context) -> Optional[tuple]:
    """His battery bank's newest state of charge from its energy readings: (percent, when) from a "Battery Bank"
    source's meter whose readings are in % (or, with no unit, a meter named charge, SOC or %; one in kWh is never
    a percent), or None when none is logged."""
    import re

    energy = getattr(context, "energy", None)
    if energy is None:
        return None
    best = None
    try:
        for source in energy.all_energy_sources():
            if source.source_type != "Battery Bank":
                continue
            for meter in energy.energy_source_meter_names(source.source_id):
                for r in energy.energy_source_readings(source.source_id, meter):
                    unit = str(r.unit or "").strip().lower()
                    if not (unit in ("%", "percent", "pct") or (not unit and re.search(r"%|percent|charge|\bsoc\b",
                                                                                      meter, re.I))):
                        continue  # a meter in kWh is never a percent
                    if best is None or str(r.timestamp) > best[1]:
                        best = (max(0.0, min(100.0, float(r.value))), str(r.timestamp))
    except Exception:  # noqa: BLE001 - a reading that can't be read leaves the charge unknown
        log.exception("The battery's charge couldn't be read")
        return None
    return best


RUN_GENERATOR_BELOW = {"lithium": 20, "lead": 50}  # a bank's charge to start the generator at, by its chemistry


def run_generator(context) -> Optional[str]:
    """For "should I run the generator?" (a whole-turn sweep, 2026-12-03: it went to the model): from his battery
    bank's newest logged charge, yes below the charge his bank's chemistry is kept above (`RUN_GENERATOR_BELOW`: 20%
    lithium, 50% lead-acid, by `power.battery_type`, lithium unless said), else no with what's left; None with no
    charge logged (the model's)."""
    charge = battery_charge(context)
    if charge is None:
        return None
    pct, when = charge
    from core import person_settings

    kind = str(person_settings.get(context, "power.battery_type", "lithium") or "lithium").lower()
    kind = "lead" if "lead" in kind or "agm" in kind or "flooded" in kind else "lithium"
    floor = RUN_GENERATOR_BELOW[kind]
    said = f"Your battery bank was at {pct:g}% ({when[:16].replace('T', ' ')})"
    if pct <= floor:
        return (said + f": yes, run the generator to charge it (a {'lead-acid' if kind == 'lead' else 'lithium'} bank is "
                f"kept above about {floor}%), and run your big loads (the well pump, the washer) while it's on.")
    return (said + f": no need yet; start it below about {floor}%, or to run a big load (a well pump, a welder, the "
            "washer) the inverter can't.")


def say_battery_level(context) -> str:
    """For "how full is my battery bank?" (a whole-turn sweep, 2026-12-03): its newest logged charge and when, with
    the hours that carries his essentials when its size is set; never a guess when no charge is logged (the review:
    the hours answer took it as full)."""
    charge = battery_charge(context)
    if charge is None:
        return ("No charge logged for your battery bank yet. Log it from the inverter's display, like \"battery bank "
                "at 60%\", and I'll say what that carries.")
    pct, when = charge
    said = f"Your battery bank was at {pct:g}% ({when[:16].replace('T', ' ')})."
    from core import person_settings

    try:
        size = float(person_settings.get(context, "power.battery_kwh", 0) or 0)
    except (TypeError, ValueError, AttributeError):
        size = 0.0
    rows, mine = loads(context)
    need = sum(r["kwh_day"] for r in rows)
    if size and need:
        said += (f" That's about {size * pct / 100:.1f} kWh of your {size:g} kWh, about {size * pct / 100 / need * 24:.0f} "
                 "hours of " + ("your" if mine else "a typical homestead's") + " essentials with no sun.")
    elif not size:
        said += " Tell me its usable size, like \"my battery is 10 kWh\", and I'll say how long that carries you."
    return said


def say_battery_hours(context, today: Optional[date] = None) -> str:
    """For "how long will my batteries last?": the hours his battery carries the essentials (his loads or the typical
    homestead's, said as typical), from its newest charge reading when there is one (else full), and what the sun
    gives back on an average day of the last 30; with an outage on, said from it. His battery size is asked for
    when it isn't set."""
    from core import person_settings

    today = today or date.today()
    try:
        size = float(person_settings.get(context, "power.battery_kwh", 0) or 0)
    except (TypeError, ValueError, AttributeError):
        size = 0.0
    if not size:
        return ("I don't know your battery's size yet: tell me its usable kilowatt-hours, like \"my battery is 10 "
                "kWh\", and I'll say how long it carries your essentials.")
    rows, mine = loads(context)
    need = sum(r["kwh_day"] for r in rows)
    if not need:
        return "No essential loads to run it on: tell me one, like \"the freezer draws 150 watts for 8 hours a day\"."
    charge = battery_charge(context)
    pct = charge[0] if charge else 100.0
    hours = size * pct / 100 / need * 24
    said = (f"At {pct:g}% ({charge[1][:16].replace('T', ' ')})" if charge else "Full") + \
        f", your {size:g} kWh battery carries " + ("your" if mine else "a typical homestead's") + \
        f" essentials ({need:g} kWh a day) about {hours:.0f} hours with no sun."
    if not charge:
        said += " Log its charge (\"battery bank at 60%\") and I'll go by what's in it."
    solar = solar_kwh_day(context, today)
    if solar:
        said += (f" On an average day of the last 30 your solar puts back {solar:g} kWh, " +
                 ("more than they take: on a sunny day it keeps up." if solar >= need else
                  f"so it stretches to about {size * pct / 100 / (need - solar):.1f} days."))
    try:
        from core import outage

        began = outage.since(context)
        if began is not None:
            said += " The power's been out since " + began.strftime("%a %H:%M") + \
                ": run only the essentials, and the freezer stays shut."
    except Exception:  # noqa: BLE001 - the outage line is one part
        log.exception("The battery's hours couldn't read the outage")
    if not mine:
        said += " Tell me your own loads and it's your number, not a typical one."
    return said


GENERIC = {"pump", "pumps", "heater", "lights", "light", "fan", "motor", "lamp", "conditioner"}  # a word many loads share


def _named(r: dict, said: set) -> int:
    """Pure logic. How well one load is named: 0 unless its last word is said (plural or not), and for a generic last
    word ("pump", "heater") another of its words too; else how many of its words are said."""
    import re

    name = re.findall(r"[a-z]+", r["name"].lower())
    if not name:
        return 0
    said_word = lambda w: w in said or w + "s" in said or w.rstrip("s") in said  # noqa: E731
    if not said_word(name[-1]):
        return 0
    hits = sum(1 for w in name if said_word(w))
    if name[-1] in GENERIC and len(name) > 1 and hits < 2:
        return 0  # "the pool pump" is never the well pump, "the water heater" never the water pump
    return hits


def _said(words: str) -> set:
    """Pure logic. His words as a set, with the usual other names (fridge for refrigerator, a lamp for the lights,
    never the heat lamp)."""
    import re

    said = set(re.findall(r"[a-z]+", str(words or "").lower()))
    return said | {full for short, full in (("fridge", "refrigerator"), ("lamps", "lights"), ("lamp", "lights"),
                                            ("light", "lights")) if short in said}


def load_named(rows: list, words: str):
    """Pure logic. The load his words name: its own last word said ("the freezer", "the well pump"), and for a
    generic one ("pump") another of its words too, so "the pool pump" is never the well pump and "the water heater"
    never the aquaponics water pump; the most words said wins. None when none is."""
    said = _said(words)
    scored = [(_named(r, said), -len(r["name"]), r) for r in rows]
    scored = [x for x in scored if x[0]]
    return max(scored, key=lambda x: (x[0], x[1]))[2] if scored else None


def loads_named(rows: list, words: str) -> list:
    """Pure logic. Every load his words name ("the freezer and the well pump"), by `load_named`'s rule."""
    said = _said(words)
    return [r for r in rows if _named(r, said)]


def common_named(words: str):
    """Pure logic. A typical essential or a common appliance (`common_rows`) his words name, as a load row; None when
    none is (a fridge stays known when his own loads have none: the review)."""
    return load_named(common_rows(), words)


def say_load_cost(context, words: str = "") -> str:
    """For "how much does it cost to run my freezer?": the load his words name (his own figures, or the typical
    homestead's said as typical; another common appliance, a space heater or a CPAP, at its typical draw, `COMMON`,
    when it isn't one of his), its kWh a day, its amps at 120 V when amps are asked, and a month and a year at his rate (from his bill and meter, else a
    typical 17 cents a kWh, said as typical)."""
    from core.region import money

    said = str(words or "").lower()
    rows, mine = loads(context)
    found = load_named(rows, said)
    if found is None:  # an appliance that isn't one of his loads: its typical draw, said as typical
        found, mine = common_named(said), False
    if found is None:
        return ("Which one? Tell me what it draws, like \"the freezer draws 150 watts for 8 hours a day\", and I'll "
                "price it.")
    rate, his_rate = 0.17, False
    try:
        from core import utility_bills

        budget = getattr(context, "budget", None)
        bills = utility_bills.monthly(budget.all_expenses() if budget is not None else [], "electric")
        if bills:
            latest = max(bills)
            used = utility_bills.kwh_used(context, latest)
            if used and utility_bills.RATE_SENSE[0] <= bills[latest] / used <= utility_bills.RATE_SENSE[1]:
                rate, his_rate = bills[latest] / used, True
    except Exception:  # noqa: BLE001 - the typical rate stands
        log.exception("Load cost: his rate couldn't be read")
    month = found["kwh_day"] * 30 * rate
    return (f"The {found['name']} ({found['watts']:g} W for {found['hours']:g} h a day"
            + ("" if mine else ", a typical one's") + f"): {found['kwh_day']:g} kWh a day, about {money(month)} a month "
            f"and {money(month * 12)} a year at {money(rate)} a kWh" + ("" if his_rate else " (a typical rate)")
            + "." + (f" At 120 V that's about {found['watts'] / 120:.1f} A while it runs." if re.search(
                r"\bamps?\b", said) else "") + " A plug-in watt meter for a day shows what yours really draws.")


CHARGE_EFFICIENCY = 0.85  # the charger's and the battery's losses together


def charge_time(context, words: str = "") -> str:
    """For "how long will it take my generator to charge my batteries?": the battery's usable kilowatt-hours (his
    words, else `power.battery_kwh`), how much to put back (from the charge his words say, else his bank's newest
    reading, `battery_charge`, else from empty), over what the charger puts in (its amps at the bank's 12, 24, 36 or 48
    volts, the ones beside "bank" first and never a 120 volt outlet, or its watts, from his words) less
    `CHARGE_EFFICIENCY`; asks for what's missing. Lead-acid slows for the last fifth."""
    import re

    from core import person_settings

    said = str(words or "")
    size = re.search(r"(\d+(?:\.\d+)?)\s*kwh\b", said, re.I)
    kwh = float(size.group(1)) if size else float(person_settings.get(context, "power.battery_kwh", 0) or 0) \
        if getattr(context, "config", None) is not None else (float(size.group(1)) if size else 0.0)
    if not kwh:
        return ("How big is the battery bank? Tell me its usable kilowatt-hours (\"my battery is 10 kWh\"), and the "
                "charger, like \"a 40 amp charger on a 48 volt bank\".")
    at = re.search(r"(?:at|from)\s+(\d{1,3})\s*%", said, re.I)
    if at:
        start = float(at.group(1))
    else:
        reading = battery_charge(context)
        start = reading[0] if reading else 0.0
    amps = re.search(r"(\d+(?:\.\d+)?)\s*(?:a|amps?)\b(?:\s*(?:battery )?charger)?", said, re.I)
    # the bank's volts (12, 24, 36 or 48), the one beside "bank" first; never a 120 or 240 volt outlet
    volts = (re.search(r"\b(12|24|36|48)\s*(?:v|volt)s?\b(?=[^.?!]{0,20}\bbank\b)", said, re.I)
             or re.search(r"\b(12|24|36|48)\s*(?:v|volts?)\b", said, re.I))
    watts = re.search(r"(\d[\d,]*)\s*(?:w|watts?)\s*(?:battery )?charger", said, re.I)
    if amps and volts:
        power = float(amps.group(1)) * float(volts.group(1))
    elif watts:
        power = float(watts.group(1).replace(",", ""))
    else:
        return (f"A {kwh:g} kWh bank from {start:g}% needs {kwh * (100 - start) / 100:.1f} kWh put back. How much does "
                "the charger put in? Say its amps and the bank's volts (\"a 40 amp charger on a 48 volt bank\") or its "
                "watts. The generator only has to cover the charger's draw plus a little.")
    need = kwh * (100 - start) / 100
    hours = need / (power / 1000 * CHARGE_EFFICIENCY)
    return (f"Putting back {need:.1f} kWh ({start:g}% to full on a {kwh:g} kWh bank) at {power:,.0f} W in: about "
            f"{hours:.1f} hours of generator time, with {round((1 - CHARGE_EFFICIENCY) * 100)}% lost to charging. "
            "Lithium charges at nearly full rate to the top; lead-acid slows for its last fifth, so add 2 to 3 hours "
            "there, or stop at 80 to 90% and let the sun finish it.")
