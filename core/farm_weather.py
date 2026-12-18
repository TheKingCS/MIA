"""
core.farm_weather
===================

Whether the forecast suits a farm job, worked out in code (the hundred-and-eighty-fifth mixed sweep, 2026-12-18:
"is it safe to cut hay this week?", "is it a good day to mow?", "is it too wet to till?", "is it warm enough to plant
tomatoes?", "will the ground be frozen tomorrow?" and "should I bring the hoses in?" went to the model, which has no
forecast). Read from the forecast's days (core/build_sequence._forecast: each day's high, low, chance of rain and
gusts, in his unit), never guessed:

- **Hay** (`hay`): three dry days in a row (each under 30% rain) to cut, dry and bale; the first such run named,
  or the rain that's in the way.
- **Mowing** (`mow`): today's chance of rain, late morning once the dew is off.
- **Tilling** (`till`): today's chance of rain and the squeeze test (the ground decides, not the sky).
- **Tomatoes** (`tomatoes`): every night of the forecast at 50 F or warmer; a frost or a cold night named.
- **Frozen ground and hoses** (`frozen`): tomorrow's low against a hard freeze (28 F), the next freeze for the hoses.

`answer` gives None for anything else; without a forecast, the town is asked for. Read only.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

DRY = 30  # percent: a day dry enough for hay
_HAY = re.compile(r"\b(?:cut|bale|make|mow (?:the )?)hay\b|\bhay (?:cutting|weather|this week)\b", re.I)
_MOW = re.compile(r"\b(?:good|ok|okay|safe) (?:day|time) to mow\b|\bcan (?:i|we) mow (?:today|the (?:lawn|yard|grass))\b|"
                  r"\bshould (?:i|we) mow (?:today|the (?:lawn|yard|grass)(?: today)?)\b", re.I)
_TILL = re.compile(r"\b(?:too wet|dry enough|good day|ok|okay) to (?:till|plow|work the (?:soil|ground|garden))\b|"
                   r"\bcan (?:i|we) till(?: today| the garden)?\b", re.I)
_TOMATO = re.compile(r"\b(?:warm enough|safe|too cold|time) to (?:plant|set out|put out)(?: (?:the|my|our))? (?:tomato(?:es)?|"
                     r"peppers?|tomato plants)\b", re.I)
_FROZEN = re.compile(r"\b(?:will|is) the ground (?:be )?frozen\b|\bshould (?:i|we) (?:bring|take|put) (?:the |my )?hoses?(?: in| "
                     r"away)\b|\b(?:bring|put) (?:the |my )?hoses? (?:in|away)\b", re.I)


def _day(days: list, i: int, today: date) -> str:
    """Pure logic. "today", "tomorrow" or the weekday of the forecast's day i."""
    try:
        when = date.fromisoformat(str(days[i]["date"]))
    except (KeyError, ValueError, TypeError):
        return "that day"
    gap = (when - today).days
    return "today" if gap == 0 else "tomorrow" if gap == 1 else f"{when:%A}"


def _from_today(days: list, today: date) -> list:
    """Pure logic. The forecast's days from today on."""
    return [d for d in days if str(d.get("date") or "") >= today.isoformat()]


def hay(days: list, unit: str, today: date) -> str:
    """Three dry days in a row to cut, dry and bale."""
    days = _from_today(days, today)
    for i in range(0, max(0, len(days) - 2)):
        if all((d.get("rain") or 0) < DRY for d in days[i:i + 3]):
            lead = "Yes: " if i == 0 else f"Not today; the first good stretch starts {_day(days, i, today)}: "
            return (lead + f"{_day(days, i, today)} through {_day(days, i + 2, today)} are dry (each under {DRY}% "
                    "rain), the three days hay needs to cut, dry and bale. Cut once the dew is off, ted the next "
                    "morning, bale when a twisted handful snaps (under about 20% moisture).")
    wet = next((i for i, d in enumerate(days) if (d.get("rain") or 0) >= DRY), None)
    where = f" ({_day(days, wet, today)} has {days[wet]['rain']}% rain)" if wet is not None else ""
    return (f"No three dry days in a row in the forecast{where}, so not yet: cut hay rained on loses much of its "
            "feed value. Ask me again in a day or two.")


def mow(days: list, unit: str, today: date) -> str:
    """Today's rain chance for mowing."""
    days = _from_today(days, today)
    if not days:
        return ""
    rain = days[0].get("rain") or 0
    if rain >= 50:
        return f"Probably not today: {rain}% chance of rain. Wet grass clumps, tears and ruts the lawn."
    return (f"Yes: {rain}% chance of rain today. Mow late morning once the dew is off, with a sharp blade, taking no "
            "more than a third of the grass.")


def till(context, days: list, unit: str, today: date) -> str:
    """Today's chance of rain and the squeeze test."""
    days = _from_today(days, today)
    rain = (days[0].get("rain") or 0) if days else 0
    lead = f"{rain}% chance of rain today. " if days else ""
    return (lead + "The ground decides: squeeze a handful from a few inches down. If it holds a ball that won't "
            "crumble when you poke it, it's too wet, and tilling now packs it into clods; wait a day or two after a "
            "soaking rain. If it crumbles, till.")


def tomatoes(days: list, unit: str, today: date) -> str:
    """Every night at 50 F or warmer."""
    from core.build_sequence import _f, temp_words

    days = _from_today(days, today)
    frost = next((i for i, d in enumerate(days) if _f(d["low"], unit) <= 32), None)
    if frost is not None:
        return (f"Not yet: frost {_day(days, frost, today)} (a low of {temp_words(_f(days[frost]['low'], unit), unit)}). "
                "Tomatoes go out after the last frost, once nights stay at 50 F or warmer.")
    cold = next((i for i, d in enumerate(days) if _f(d["low"], unit) < 50), None)
    if cold is not None:
        return (f"Not yet: {_day(days, cold, today)} drops to {temp_words(_f(days[cold]['low'], unit), unit)}. "
                "Tomatoes stall below 50 F at night; set them out once nights stay above that, or cover them.")
    return ("Yes: every night in the forecast stays at 50 F or warmer. Harden them off for a week first, and plant "
            "deep, up to the first leaves.")


def frozen(days: list, unit: str, today: date, words: str) -> str:
    """Tomorrow's low against a hard freeze, or the next freeze for the hoses."""
    from core.build_sequence import _f, temp_words

    days = _from_today(days, today)
    freeze = next((i for i, d in enumerate(days) if _f(d["low"], unit) <= 32), None)
    if re.search(r"\bhoses?\b", words, re.I):
        if freeze is None:
            return "No freeze in the forecast yet, but bring them in before the first one: a frozen hose splits."
        return (f"Yes, before {_day(days, freeze, today)} (a low of {temp_words(_f(days[freeze]['low'], unit), unit)}): "
                "drain them, coil them inside, and put a cover on the outdoor spigots.")
    tomorrow = days[1] if len(days) > 1 else None
    if tomorrow is None:
        return "Tomorrow isn't in the forecast I have yet."
    low = _f(tomorrow["low"], unit)
    if low <= 28:
        return (f"The top inch or so, likely: tomorrow drops to {temp_words(low, unit)}, a hard freeze. Ground frozen "
                "deep takes several days well below freezing.")
    return f"Probably not: tomorrow's low is {temp_words(low, unit)}, above a hard freeze (28 F)."


def answer(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """For a farm job asked against the forecast (see the module's opening): the answer, or None for anything else."""
    said = str(words or "").replace("’", "'")
    kind = next((k for k, p in (("hay", _HAY), ("mow", _MOW), ("till", _TILL), ("tomatoes", _TOMATO),
                                ("frozen", _FROZEN)) if p.search(said)), None)
    if kind is None:
        return None
    from core.build_sequence import _forecast
    from core.weather_calls import NO_FORECAST

    days, unit = _forecast(context)
    today = today or date.today()
    if not days:
        if kind == "till":
            return till(context, [], "", today)
        return NO_FORECAST
    if kind == "hay":
        return hay(days, unit, today)
    if kind == "mow":
        return mow(days, unit, today) or NO_FORECAST
    if kind == "till":
        return till(context, days, unit, today)
    if kind == "tomatoes":
        return tomatoes(days, unit, today)
    return frozen(days, unit, today, said)
