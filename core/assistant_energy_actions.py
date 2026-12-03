"""
core.assistant_energy_actions
===============================

Energy by voice (T-0053, from the weekly interconnection audit, DEC-0108):
"how's the solar doing?", "what did the generator read last?". The energy
store (core/energy_manager.py: solar, a generator, propane, tracked by hand)
had no Assistant tool, so nothing about it could be asked out loud.

`get_energy` reads every source (or the one named) with the latest reading on
each of its meters and when it was taken. `log_energy_reading` (2026-11-07,
DEC-0125: what the Power screen does, by voice too) logs one through the
screen's own action (`energy.reading`), on the meter named or the source's
latest, so "undo that" takes it back.
"""

from __future__ import annotations

import re

from core.assistant_actions import AssistantAction, AssistantActionRegistry


def _latest(store, source) -> list[str]:
    """Each meter's latest reading for a source, said plainly ("output 4.2 kWh on 2026-11-06")."""
    out = []
    for meter in store.energy_source_meter_names(source.source_id):
        readings = sorted(store.energy_source_readings(source.source_id, meter), key=lambda r: r.timestamp)
        if readings:
            last = readings[-1]
            out.append(f"{meter} {last.value:g}{(' ' + last.unit) if last.unit else ''} on {last.timestamp[:10]}")
    return out


def _action_get_energy(context, arguments: dict) -> str:
    """Tool get_energy: each energy source (or the one named, or the one his words name: "how much propane do I have
    left?") with its latest reading on every meter."""
    store = getattr(context, "energy", None)
    if store is None:
        return "Energy tracking isn't on this MIA."
    sources = store.all_energy_sources()
    if not sources:
        return "No energy sources yet: add one under Apps → Power (solar, a generator, propane...)."
    named = str(arguments.get("source") or "").strip().lower()
    question = str(arguments.get("question") or "").lower()
    if not named and question:
        named = next((s.source_type.lower() for s in sources if s.source_type and s.source_type.lower() in question),
                     next((s.name.lower() for s in sources if s.name and s.name.lower() in question), ""))
    if named:
        sources = [s for s in sources if named in s.name.lower() or named in s.source_type.lower()] or sources
    said = []
    for s in sources:
        latest = _latest(store, s)
        said.append(f"{s.name} ({s.source_type}): " + ("; ".join(latest) if latest else "no readings yet") + ".")
    return " ".join(said)


def _number(raw):
    """Pure logic. A reading as a number ("62", "62%", "3.8 kWh"), or None."""
    import re

    found = re.search(r"-?\d+(?:\.\d+)?", str(raw if raw is not None else ""))
    return float(found.group()) if found else None


def _action_log_energy_reading(context, arguments: dict) -> str:
    """Tool log_energy_reading: logs a reading on the named source (its meter named; else, among several, the one its
    unit fits, asked when none or two do; else its one meter, else "Level") through energy.reading; undoable."""
    from core.actions import ActionError

    store, actions = getattr(context, "energy", None), getattr(context, "actions", None)
    if store is None or actions is None:
        return "Energy tracking isn't on this MIA."
    named = " ".join(str(arguments.get("source") or "").lower().split())
    found = [s for s in store.all_energy_sources() if named and (named in s.name.lower() or named in s.source_type.lower())]
    if len(found) != 1:
        names = ", ".join(s.name for s in (found or store.all_energy_sources()))
        return f"Which source? {names}." if names else "No energy sources yet: add one under Apps → Power."
    value = _number(arguments.get("value"))
    if value is None:
        return f"What does {found[0].name} read?"
    source = found[0]
    meters = store.energy_source_meter_names(source.source_id)
    unit = str(arguments.get("unit") or "").strip()
    if not unit and "%" in str(arguments.get("value")) or unit.lower() in ("percent", "pct"):
        unit = "%"
    meter = str(arguments.get("meter") or "").strip()
    if not meter and unit and len(meters) > 1:
        # the meter its unit fits, never just the last one named (a sweep's review, 2026-12-03)
        fits = {"kwh": r"kwh|energy|produc|daily|made|output", "%": r"%|percent|level|charge|soc|fuel|tank",
                "gal": r"gal|fuel|level|tank", "hours": r"hour|hrs|runtime|run time"}
        pattern = fits.get(unit.lower().rstrip("s") if unit.lower() != "hours" else "hours", re.escape(unit.lower()))
        matched = [m for m in meters if re.search(pattern, m, re.I)]
        if len(matched) != 1:
            return f"Which meter on {source.name}: {', '.join(meters)}?"
        meter = matched[0]
    meter = meter or (meters[-1] if meters else "Level")
    try:
        done = actions.approve(context, actions.propose(context, "energy.reading", {
            "source_id": source.source_id, "meter": meter, "value": value, "unit": unit}, proposed_by="mia").proposal_id)
    except ActionError as problem:
        return str(problem)
    if done.status != "executed":
        return done.result or "That didn't work; nothing was logged."
    return f"{done.result} (Say “undo that” to take it back.)"


def _load_cost(context, arguments: dict) -> str:
    """Tool load_cost: what one of his loads costs to run (core/power_picture.say_load_cost)."""
    from core import power_picture

    return power_picture.say_load_cost(context, str(arguments.get("question") or ""))


def _battery_charge_time(context, arguments: dict) -> str:
    """Tool battery_charge_time: the hours to charge his bank (core/power_picture.charge_time)."""
    from core import power_picture

    return power_picture.charge_time(context, str(arguments.get("question") or ""))


def _battery_hours(context, arguments: dict) -> str:
    """Tool battery_hours: how long his battery bank carries the essentials (core/power_picture.say_battery_hours)."""
    from core import power_picture

    return power_picture.say_battery_hours(context)


def _power_picture(context, arguments: dict) -> str:
    """Tool power_picture: the homestead's essentials, battery, solar and generator (core/power_picture.say)."""
    from core import power_picture

    return power_picture.say(context)


def _battery_level(context, arguments: dict) -> str:
    """Tool battery_level: his battery bank's newest logged charge (core/power_picture.say_battery_level)."""
    from core import power_picture

    return power_picture.say_battery_level(context)


def _solar_made(context, arguments: dict) -> str:
    """Tool solar_made: his solar today and over the last 30 days (core/power_picture.say_solar)."""
    from core import power_picture

    return power_picture.say_solar(context)


def _set_power_load(context, arguments: dict) -> str:
    """Tool set_power_load: one of his essential loads, its watts and hours a day (core/power_picture.set_load); 0
    watts takes it off only when his words say so (the Fable re-audit: the model's 0 had deleted a load)."""
    from core import power_picture

    try:
        zero = float(arguments.get("watts")) == 0
    except (TypeError, ValueError):
        zero = False
    said = str(arguments.get("question") or "")
    if zero and not re.search(r"\b(?:remove|take\b.{0,30}\boff|delete|drop|no longer|don'?t (?:have|run)|0 watts|"
                              r"zero)\b", said, re.I):
        return "How many watts does it draw? Say \"take the freezer off\" to remove it."  # never off on a 0 he didn't say
    return power_picture.set_load(context, str(arguments.get("load") or ""), arguments.get("watts"),
                                  arguments.get("hours"))


def register_energy_actions(registry: AssistantActionRegistry) -> None:
    """Registers the get_energy and log_energy_reading tools, and the homestead's power picture: power_picture and
    set_power_load, battery_hours, battery_level, battery_charge_time, load_cost and solar_made (core/power_picture.py; get_power_status is this computer's own battery, not the homestead's).
    set_power_load is reached by watts or amps with a time ("watts for"), never a bare "draws" ("the dog draws
    attention").
    set_power_load is given his words, so 0 watts takes a load off only when he says to."""
    registry.register(AssistantAction(
        name="load_cost", domain="power",
        description="What one of his loads (the freezer, the well pump) costs to run a month and a year at his rate.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []}, handler=_load_cost, prompt_arg="question",
        trigger_phrases=("cost to run my freezer", "cost to run the freezer", "cost to run my well pump",
                         "cost to run the well pump", "cost to run my fridge", "cost to run the fridge"),
    ))
    registry.register(AssistantAction(
        name="battery_hours", domain="power",
        description="How long his homestead battery bank carries the essentials: from its size, its newest charge "
                    "reading and the sun's average day; never this computer's battery (get_power_status).",
        parameters={"type": "object", "properties": {}, "required": []}, handler=_battery_hours,
        trigger_phrases=("batteries last", "battery last", "battery bank last", "hours on the battery",
                         "battery carry"),
    ))
    registry.register(AssistantAction(
        name="battery_charge_time", domain="power",
        description="How long the generator (or any charger) takes to charge his battery bank: its size, its charge "
                    "now, and the charger's amps and volts or watts.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []}, handler=_battery_charge_time, prompt_arg="question",
        trigger_phrases=("charge my batteries", "charge the batteries", "charge my battery bank", "charging time"),
    ))
    registry.register(AssistantAction(
        name="power_picture", domain="power",
        description="The homestead's power: the essential loads a day (well pump, aquaponics pumps, fridge, "
                    "freezer...), how long his battery carries them, his solar's last 30 days against them, and the "
                    "generator's days on his fuel. Not this computer's battery (get_power_status).",
        parameters={"type": "object", "properties": {}, "required": []}, handler=_power_picture,
        trigger_phrases=("power picture", "power budget", "how long will my battery", "how long would the battery",
                         "if the power goes out", "power goes out", "off grid", "off-grid", "enough solar",
                         "enough power", "power outage", "essential loads"),
        subjects=("power", "battery", "solar"),
    ))
    registry.register(AssistantAction(
        name="battery_level", domain="power",
        description="His homestead battery bank's newest logged charge, and the hours it carries; never this "
                    "computer's battery (get_power_status).",
        parameters={"type": "object", "properties": {}, "required": []}, handler=_battery_level,
        trigger_phrases=("battery bank at", "how full is my battery bank", "battery bank charge"),
    ))
    registry.register(AssistantAction(
        name="solar_made", domain="power",
        description="What his solar made today and averaged a day over the last 30 days, against his essentials.",
        parameters={"type": "object", "properties": {}, "required": []}, handler=_solar_made,
        trigger_phrases=("solar did i make", "solar made today", "how much solar today"),
        subjects=("solar",),
    ))
    registry.register(AssistantAction(
        name="set_power_load", domain="power",
        description="Keep one of his essential loads: its watts and hours a day (0 watts takes it off).",
        parameters={"type": "object", "properties": {
            "load": {"type": "string", "description": "e.g. 'well pump'"},
            "watts": {"type": "number", "description": "what it draws"},
            "hours": {"type": "number", "description": "hours a day it runs (24 if always on)"},
            "question": {"type": "string", "description": "his words"}},
            "required": ["load", "watts"]},
        handler=_set_power_load, prompt_arg="question",
        trigger_phrases=("watts for", "uses watts", "pulls watts", "amps for"),
    ))
    registry.register(AssistantAction(
        name="get_energy", domain="power",
        description=("The energy sources tracked by hand (solar, a generator, propane, a utility meter) and each "
                     "one's latest readings."),
        parameters={"type": "object", "properties": {
            "source": {"type": "string", "description": "Which source, only if they named one."}}, "required": []},
        handler=_action_get_energy,
        trigger_phrases=("how's the solar", "how is the solar", "solar doing", "generator reading", "propane level",
                         "energy readings", "my energy", "solar output", "how much power did", "the generator read"),
        subjects=("solar", "generator", "propane", "energy"),
    ))
    registry.register(AssistantAction(
        name="log_energy_reading", domain="power",
        description="Log a reading the user took on an energy source: the propane level, the solar output, the "
                    "generator's fuel or hours.",
        parameters={"type": "object", "properties": {
            "source": {"type": "string", "description": "Which source: propane, solar, generator, or its name."},
            "value": {"type": "string", "description": "The reading, e.g. 60 or 60% or 3.8."},
            "unit": {"type": "string", "description": "%, kWh, gal, hours, only if they said one."},
            "meter": {"type": "string", "description": "Which meter, only if they named one."}}, "required": ["source", "value"]},
        handler=_action_log_energy_reading,
        trigger_phrases=("log the propane", "propane is at", "propane's at", "log the solar", "log the generator",
                         "generator is at", "solar made", "log a reading", "tank is at"),
        subjects=("solar", "generator", "propane"),
    ))
