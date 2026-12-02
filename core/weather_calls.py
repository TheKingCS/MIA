"""
core.weather_calls
====================

The homestead's weather calls from his town's forecast, in code (a weather sweep, 2026-12-02: "will it frost
tonight?", "should I cover my plants?", "is it a good day to burn brush?", "is it too windy to spray?", "when is it
going to rain next?" and "when is the next freeze?" went to the model):

- **Frost tonight** (`frost_tonight`): tonight's low (core/winter_house.tonight_low: the hours until morning) against
  freezing, frost possible to about 36 F on a clear, still night; what to cover and how.
- **The next freeze and the next rain** (`next_freeze`, `next_rain`): the first forecast day with a low at or below
  freezing, the first with a 50% chance of rain or more (else the likeliest day).
- **Burning brush, spraying** (`burn_ok`, `spray_ok`): today's gusts against the usual limits (brush under about 15
  mph and never on a dry, windy day, with the county's burn ban and permit first; spraying in 3 to 10 mph winds,
  never before rain or in the heat).
- **The chickens tonight** (`hens_tonight`): hens handle cold dry and out of drafts; what to watch at tonight's low.

The forecast's own unit throughout (core/build_sequence's helpers). Read only; asks for his town without a forecast.
"""

from __future__ import annotations

import re
from datetime import date, datetime
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

FROST_F, FREEZE_F, HARD_FREEZE_F = 36, 32, 28
BURN_GUST_MPH, SPRAY_GUST_MPH = 15, 10
RAIN_LIKELY = 50
NO_FORECAST = "Tell me your town (\"my town is ...\") and I'll check the forecast for it."


def _card(context) -> dict:
    """His town's forecast card, or {} without one."""
    try:
        from core import weather

        got = weather.card(context) or {}
    except Exception:  # noqa: BLE001
        log.exception("Weather calls: no forecast")
        return {}
    return got if isinstance(got, dict) and not got.get("set") and not got.get("loading") else {}


def _days(card: dict) -> list:
    """The forecast's days with a readable date."""
    out = []
    for day in card.get("days") or []:
        try:
            date.fromisoformat(str(day.get("date")))
            out.append(day)
        except (TypeError, ValueError, AttributeError):
            continue
    return out


def _unit(card: dict) -> str:
    """The forecast's unit, "°F" or "°C"."""
    return str(card.get("unit") or "°F")


def frost_tonight(context, words: str = "", now: Optional[datetime] = None) -> str:
    """For "will it frost tonight?" or "should I cover my plants tonight?": tonight's low against freezing and frost,
    and what to do."""
    from core.build_sequence import _f, temp_words
    from core.winter_house import tonight_low

    card = _card(context)
    low = tonight_low(card, now) if card else None
    if low is None:
        return NO_FORECAST
    unit = _unit(card)
    low_f = _f(low, unit)
    said = f"{low:g}{unit}"
    if low_f <= HARD_FREEZE_F:
        return (f"A hard freeze tonight: about {said}. Tender plants won't make it uncovered: pick what's ripe, and "
                "cover the hardy greens with frost cloth or a doubled sheet to the ground, held down; bring in pots. "
                "Kale, collards and carrots shrug it off.")
    if low_f <= FREEZE_F:
        return (f"Yes, a freeze: tonight's low is about {said}. Cover tomatoes, peppers, beans and squash in the "
                "evening with frost cloth or sheets reaching the ground (no plastic touching the leaves), water the "
                "beds in the afternoon (wet soil holds heat), and uncover in the morning once it's above freezing.")
    if low_f <= FROST_F:
        return (f"Frost is possible: tonight's low is about {said}, and on a clear, still night the ground can frost "
                f"above {temp_words(FREEZE_F, unit)}. Covering the tender plants is cheap insurance.")
    return f"No frost: tonight's low is about {said}."


def next_freeze(context, words: str = "", today: Optional[date] = None) -> str:
    """For "when is the next freeze?": the first forecast day with a low at or below freezing, else none in it."""
    from core.build_sequence import _day_name, _f

    card = _card(context)
    days = _days(card)
    if not days:
        return NO_FORECAST
    unit, today = _unit(card), today or date.today()
    for day in days:
        try:
            if _f(day["low"], unit) <= FREEZE_F:
                return f"The next freeze is {_day_name(day['date'], today)}, a low of about {day['low']:g}{unit}."
        except (KeyError, TypeError, ValueError):
            continue
    return f"No freeze in the next {len(days)} days of the forecast; the lowest is about {min(d['low'] for d in days):g}{unit}."


def next_rain(context, words: str = "", today: Optional[date] = None) -> str:
    """For "when is it going to rain next?": the first forecast day with a `RAIN_LIKELY` chance or more, else the
    likeliest day."""
    from core.build_sequence import _day_name

    card = _card(context)
    days = [d for d in _days(card) if isinstance(d.get("rain"), (int, float))]
    if not days:
        return NO_FORECAST if not card else "The forecast doesn't give a chance of rain right now."
    today = today or date.today()
    likely = next((d for d in days if d["rain"] >= RAIN_LIKELY), None)
    if likely:
        return f"Rain is likely {_day_name(likely['date'], today)}: a {likely['rain']}% chance."
    best = max(days, key=lambda d: d["rain"])
    return (f"No day in the next {len(days)} looks likely to rain; the best chance is {_day_name(best['date'], today)} "
            f"at {best['rain']}%.")


def _today(card: dict, today: date) -> Optional[dict]:
    """Today's forecast day, or None."""
    return next((d for d in _days(card) if d["date"] == today.isoformat()), None)


def burn_ok(context, words: str = "", today: Optional[date] = None) -> str:
    """For "is it a good day to burn brush?": today's gusts and rain chance against the usual limits, the burn ban
    and permit first."""
    from core.build_sequence import _mph, gust_words

    card = _card(context)
    today = today or date.today()
    day = _today(card, today)
    if day is None:
        return NO_FORECAST
    unit = _unit(card)
    first = "Check your county's burn ban and permit first (and never on a red flag day). "
    gust = day.get("gust")
    if gust is not None and _mph(gust, unit) >= BURN_GUST_MPH:
        return first + f"Not today: gusts to {gust_words(gust, unit)} carry embers; wait for a calm day, under about 15 mph."
    damp = " with a damp day behind it" if (day.get("rain") or 0) >= 30 else ""
    return (first + f"By the forecast today suits it{damp}: " + (f"gusts to {gust_words(gust, unit)}" if gust is not None
                                                                else "light wind")
            + ". Keep the pile small, a hose and a shovel at hand, clear 10 ft around it, and stay until it's cold.")


def spray_ok(context, words: str = "", today: Optional[date] = None) -> str:
    """For "is it too windy to spray?": today's gusts, the rain chance and the heat against the label's usual limits
    (3 to 10 mph; no rain within a day; under about 85 F)."""
    from core.build_sequence import _f, _mph, gust_words

    card = _card(context)
    today = today or date.today()
    day = _today(card, today)
    if day is None:
        return NO_FORECAST
    unit = _unit(card)
    reasons = []
    gust = day.get("gust")
    if gust is not None and _mph(gust, unit) > SPRAY_GUST_MPH:
        reasons.append(f"gusts to {gust_words(gust, unit)} would drift it")
    if (day.get("rain") or 0) >= RAIN_LIKELY:
        reasons.append(f"a {day['rain']}% chance of rain would wash it off")
    try:
        if _f(day["high"], unit) > 85:
            reasons.append("the heat makes many sprays drift as vapor and burn leaves")
    except (KeyError, TypeError, ValueError):
        pass
    if reasons:
        return "Not today: " + "; ".join(reasons) + ". Spray in a 3 to 10 mph breeze, early or late, with a dry day ahead."
    return ("Today looks fine for it by the forecast: spray early or late, in a steady 3 to 10 mph breeze (dead calm "
            "can drift too), and follow the label.")


def hens_tonight(context, words: str = "", now: Optional[datetime] = None) -> str:
    """For "should I bring the chickens in tonight?": hens handle cold dry and out of drafts; tonight's low said, with
    what to watch."""
    from core.build_sequence import _f
    from core.winter_house import tonight_low

    card = _card(context)
    low = tonight_low(card, now) if card else None
    if low is None:
        return NO_FORECAST
    unit = _unit(card)
    low_f = _f(low, unit)
    said = f"{low:g}{unit}"
    lead = f"Tonight's low is about {said}. "
    if low_f <= 0:
        return lead + ("Grown hens in a dry, draft-free coop with good roosts are fine even now; no need to bring them "
                       "in. Close the pop door, keep the water from freezing, and check combs for frostbite (a dab of "
                       "petroleum jelly on big combs helps). Chicks or wet birds are another matter: keep those warm.")
    return lead + ("Grown, feathered hens don't need bringing in: a dry, draft-free coop with ventilation up high is "
                   "what matters. Close them in at dusk against predators.")


def register_weather_call_actions(registry) -> None:
    """Registers frost_tonight, next_freeze, next_rain, burn_ok, spray_ok and hens_tonight (the Dashboard's, beside its
    weather): read only."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, description, phrases in (
        ("frost_tonight", frost_tonight, "Whether it will frost or freeze tonight, and what to cover.",
         ("frost tonight", "cover my plants", "freeze tonight")),
        ("next_freeze", next_freeze, "The next forecast day with a freeze.", ("next freeze", "next frost")),
        ("next_rain", next_rain, "The next forecast day likely to rain.", ("rain next", "next rain")),
        ("burn_ok", burn_ok, "Whether today suits burning brush, by the forecast's wind.", ("burn brush", "burn pile")),
        ("spray_ok", spray_ok, "Whether today suits spraying, by wind, rain and heat.", ("too windy to spray",)),
        ("hens_tonight", hens_tonight, "Whether the hens need bringing in tonight, by tonight's low.",
         ("bring the chickens in",)),
    ):
        registry.register(AssistantAction(name=name, domain="today", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
