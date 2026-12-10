"""
core.web_power
================

Power's web screen (DEC-0113 canvas, DEC-0125: Power had no phone screen).
Two parts:

- **Battery**: this device's battery from core/power_manager.py (percent,
  plugged in, time left), or that it has none (a desktop on mains);
- **Energy sources**: each source the person tracks by hand
  (core/energy_manager.py) with its latest reading on each meter, how long
  ago that was, and, for a reading in percent, a meter to fill and its tone
  (amber under LOW_PERCENT: it needs you soon), and its series id so the
  page can open its history chart in the Lab.

Readings are entered by hand; no sensors are connected yet. Changes are the
actions in core/power_actions.py. The web only draws.

- **Salvage builds** (DEC-0310, DEC-0125's screen twin of the voice tools):
  each build (`SALVAGE_BUILDS`, and first what he could build with what he's got,
  core/junk_pile) with an example of what to type, and what his
  land could give (core/land_options.say); `salvage()` answers one build from
  what he typed, the same words the voice tool says, nothing kept.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

LOW_PERCENT = 25

# (id, name, an example of what to type): each build's answer is its voice tool's (core/improvise and its siblings)
SALVAGE_BUILDS = (
    ("pile", "What you've got", "an old bike, a treadmill motor, a car battery and a 55 gallon drum"),
    ("water", "Water from salvage", "I have a truck water pump and the water is 18 ft down my well"),
    ("wind", "A junkyard windmill", "a treadmill motor and PVC pipe, battery 40 ft away, 12 volt"),
    ("creek", "Power from a creek", "it drops 40 ft and runs 60 gpm, with a treadmill motor"),
    ("hot_water", "Hot water from the sun", "an old 40 gallon water heater tank and a sliding glass door"),
    ("pedal", "Pedal power", "a bike and a direct-drive washer motor, 12 volt"),
    ("rocket", "A rocket cookstove", "coffee cans, 4 inch"),
    ("cellar", "A root cellar", "a 55 gallon drum, for potatoes and carrots"),
    ("dryer", "A solar food dryer", "an old window and roofing tin, for 10 lb of apples"),
    ("filter", "A sand water filter", "a 55 gallon drum, for 4 people"),
)
# what each build's answer needs his words to say, so what he typed alone is enough
_SALVAGE_LEAD = {"water": "could I rig a pump: ", "wind": "could I build a windmill with ",
                 "creek": "could I build micro hydro on my creek: ", "hot_water": "could I build a solar water heater with ",
                 "pedal": "could I build a pedal generator with ", "rocket": "could I build a rocket stove from ",
                 "dryer": "could I build a solar dryer from ",
                 "cellar": "could I make a root cellar from ",
                 "filter": "could I build a sand filter with ", "pile": ""}


def salvage(context, build: str, words: str) -> dict:
    """One salvage build's answer from what he typed (`SALVAGE_BUILDS`): {answer}, the same words its voice tool
    says (his land records filling what he left out, and where to read more offline), or {error} in plain words for
    an unknown build or one the words don't answer (the builds include a solar food dryer, core/solar_dryer, and a root cellar,
    core/root_cellar). "pile" is what he could build with what he's got
    (core/junk_pile.say: what he typed and his inventory). Nothing is kept."""
    from core import (hydro_power, improvise, junk_pile, pedal_power, rocket_stove, root_cellar, solar_dryer,
                      solar_heat, water_filter)

    if build not in _SALVAGE_LEAD:
        return {"error": "Pick one of the builds."}
    said = _SALVAGE_LEAD[build] + str(words or "")[:300]
    records = improvise.land_records(context)
    answer = {"water": lambda: improvise.rig_water(said, records), "wind": lambda: improvise.rig_wind(said, records),
              "creek": lambda: hydro_power.rig_hydro(said, records), "hot_water": lambda: solar_heat.rig_hot_water(said),
              "pedal": lambda: pedal_power.rig_pedal(said), "rocket": lambda: rocket_stove.rig_rocket(said),
              "dryer": lambda: solar_dryer.rig_dryer(said),
              "cellar": lambda: root_cellar.rig_cellar(said),
              "filter": lambda: water_filter.rig_filter(said),
              "pile": lambda: junk_pile.say(context, said, records)}[build]()
    if not answer:
        return {"error": "Say what you have for it (the example shows how)."}
    return {"answer": improvise._with_more(answer, context, build)}


def _salvage_panel(context) -> dict:
    """The Salvage tab's data: each build {id, name, example} and what his land could give."""
    from core import land_options

    try:
        land = land_options.say(context)
    except Exception:  # noqa: BLE001 - the builds still work without his land
        log.exception("Couldn't read his land's options")
        land = ""
    return {"builds": [{"id": i, "name": n, "example": e} for i, n, e in SALVAGE_BUILDS], "land": land}


def ago(when: Optional[datetime], now: datetime) -> str:
    """Pure logic. How long ago a reading was, in a few words: "just now", "3 h ago", "today", "yesterday",
    "4 days ago", "2 weeks ago"; "" without a time."""
    if when is None:
        return ""
    seconds = (now - when).total_seconds()
    if seconds < 3600:
        return "just now" if seconds < 120 else f"{int(seconds // 60)} min ago"
    if when.date() == now.date():
        return f"{int(seconds // 3600)} h ago"
    days = (now.date() - when.date()).days
    if days == 1:
        return "yesterday"
    if days < 14:
        return f"{days} days ago"
    return f"{days // 7} weeks ago"


def meter_of(value: float, unit: str) -> Optional[dict]:
    """Pure logic. A reading in percent as a meter: its fill and tone (attention under LOW_PERCENT); None for any
    other unit (a kWh count has no full)."""
    if (unit or "").strip() != "%":
        return None
    pct = max(0.0, min(100.0, float(value)))
    return {"pct": round(pct), "tone": "attention" if pct < LOW_PERCENT else "ok"}


def reading_text(value: float, unit: str) -> str:
    """Pure logic. A reading in words: "62%", "3.8 kWh", "40"."""
    unit = (unit or "").strip()
    return f"{value:g}%" if unit == "%" else f"{value:g} {unit}".strip()


def _battery(context) -> dict:
    """This device's battery: {available, percent, plugged_in, minutes_left}; available False when it has none."""
    power = getattr(context, "power", None)
    try:
        status = power.read() if power is not None and power.is_available() else None
    except Exception:
        log.exception("Power: battery read failed")
        status = None
    if status is None:
        return {"available": False}
    return {"available": True, "percent": round(status.percent), "plugged_in": bool(status.plugged_in),
            "minutes_left": round(status.seconds_left / 60) if status.seconds_left else None,
            "meter": meter_of(status.percent, "%")}


def power_page(context, now: Optional[datetime] = None) -> dict:
    """The Power screen's data: the battery, and each energy source with its latest reading per meter (value, unit,
    when, a meter for percent readings, its Lab series for the history chart), most needing attention first; the forms;
    and the outage clock (`outage`: whether the power's out, since when, and what it means now, core/outage.py);
    and the Salvage tab's builds and what his land could give (`salvage`)."""
    from core.power_actions import forms

    now = now or datetime.now()
    energy = getattr(context, "energy", None)
    sources = []
    for s in (energy.all_energy_sources() if energy is not None else []):
        meters = []
        for name in energy.energy_source_meter_names(s.source_id):
            readings = energy.energy_source_readings(s.source_id, name)
            if not readings:
                continue
            last = max(readings, key=lambda r: r.timestamp)
            try:
                at = datetime.fromisoformat(str(last.timestamp)[:19])
            except ValueError:
                at = None
            meters.append({"name": name, "value": last.value, "unit": last.unit or "",
                           "text": reading_text(last.value, last.unit or ""),
                           "when": ago(at, now), "at": str(last.timestamp)[:19], "meter": meter_of(last.value, last.unit or ""),
                           "count": len(readings),
                           # its history is charted in the Lab (core/web_lab.py lists Power's series read only)
                           "series": energy._energy_source_series_id(s.source_id, name)})
        low = min((m["meter"]["pct"] for m in meters if m["meter"]), default=101)
        sources.append({"id": s.source_id, "name": s.name, "type": s.source_type, "notes": s.notes, "meters": meters,
                        "needs_you": low < LOW_PERCENT,
                        "values": {"name": s.name, "source_type": s.source_type, "notes": s.notes}})
    sources.sort(key=lambda x: (not x["needs_you"], x["name"].lower()))
    from core import outage

    out_since = outage.since(context)
    return {"available": energy is not None, "battery": _battery(context), "sources": sources, "forms": forms(),
            "low_percent": LOW_PERCENT, "salvage": _salvage_panel(context),
            # The outage clock (core/outage.py): what it means now while the power's out.
            "outage": {"out": out_since is not None, "since": out_since.isoformat(timespec="minutes") if out_since else "",
                       "status": outage.status(context, now) if out_since else ""}}
