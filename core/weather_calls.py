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


NOT_TODAY = "The forecast I have doesn't reach today yet; ask me again in a little while."


def _num(value) -> bool:
    """Pure logic. Whether a forecast figure is a real number (never None, a string or a True)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _deg(value: float, unit: str) -> str:
    """Pure logic. A temperature as said: rounded, with its unit ("33°F", never "33.4°F")."""
    return f"{round(value):g}{unit}"


def _tonight(card: dict, now: Optional[datetime] = None) -> Optional[float]:
    """Tonight's low: core/winter_house.tonight_low (the hours until morning, else the card's lows), else tomorrow's
    forecast day's low, the night's coldest being near dawn; None without one."""
    from datetime import timedelta

    from core.winter_house import tonight_low

    low = tonight_low(card, now)
    if low is not None:
        return low
    when = (now or datetime.now()).date()
    later = when + timedelta(days=1 if (now or datetime.now()).hour >= 10 else 0)
    day = next((d for d in _days(card) if d["date"] == later.isoformat() and _num(d.get("low"))), None)
    return float(day["low"]) if day else None


def frost_tonight(context, words: str = "", now: Optional[datetime] = None) -> str:
    """For "will it frost tonight?" or "should I cover my plants tonight?": tonight's low (`_tonight`) against
    freezing and frost, rounded, and what to do; what to cover and what comes through a hard freeze on its own."""
    from core.build_sequence import _f, temp_words

    card = _card(context)
    low = _tonight(card, now) if card else None
    if low is None:
        return NO_FORECAST if not card else NOT_TODAY
    unit = _unit(card)
    low_f = _f(low, unit)
    said = _deg(low, unit)
    if low_f <= HARD_FREEZE_F:
        return (f"A hard freeze tonight: about {said}. Tender plants won't make it uncovered: pick what's ripe and bring "
                "in pots; cover what you want to keep (lettuce, chard, young plants) with frost cloth or a doubled sheet "
                "to the ground, held down. Kale, collards and carrots come through it on their own.")
    if low_f <= FREEZE_F:
        return (f"Yes, a freeze: tonight's low is about {said}. Cover tomatoes, peppers, beans and squash in the "
                "evening with frost cloth or sheets reaching the ground (no plastic touching the leaves), water the "
                "beds in the afternoon (wet soil holds heat), and uncover in the morning once it's above freezing.")
    if low_f <= FROST_F:
        return (f"Frost is possible: tonight's low is about {said}, and on a clear, still night the ground can frost "
                f"above {temp_words(FREEZE_F, unit)}. Covering the tender plants is cheap insurance.")
    return f"No frost: tonight's low is about {said}."


def next_freeze(context, words: str = "", today: Optional[date] = None, now: Optional[datetime] = None) -> str:
    """For "when is the next freeze?": tonight's low first (from the hours until morning, never this morning's, already
    past), then the first later forecast day with a low at or below freezing; days without a low skipped, and said
    when none has one."""
    from core.build_sequence import _day_name, _f

    card = _card(context)
    days = _days(card)
    if not card:
        return NO_FORECAST
    unit, today = _unit(card), today or date.today()
    tonight = _tonight(card, now)
    if tonight is not None and _f(tonight, unit) <= FREEZE_F:
        return f"Tonight: a low of about {_deg(tonight, unit)}."
    later = [d for d in days if d["date"] > today.isoformat() and _num(d.get("low"))]
    for day in later:
        if _f(day["low"], unit) <= FREEZE_F:
            return f"The next freeze is {_day_name(day['date'], today)}, a low of about {_deg(day['low'], unit)}."
    if not later:
        return "The forecast I have doesn't give the coming nights' lows yet."
    return (f"No freeze in the next {len(later)} day{'s' if len(later) != 1 else ''} of the forecast; the lowest is about "
            f"{_deg(min(d['low'] for d in later), unit)}.")


def next_rain(context, words: str = "", today: Optional[date] = None) -> str:
    """For "when is it going to rain next?": the first forecast day with a `RAIN_LIKELY` chance or more, else the
    likeliest day, or that none shows any."""
    from core.build_sequence import _day_name

    card = _card(context)
    days = [d for d in _days(card) if _num(d.get("rain"))]
    if not days:
        return NO_FORECAST if not card else "The forecast doesn't give a chance of rain right now."
    today = today or date.today()
    likely = next((d for d in days if d["rain"] >= RAIN_LIKELY), None)
    if likely:
        return f"Rain is likely {_day_name(likely['date'], today)}: a {likely['rain']}% chance."
    best = max(days, key=lambda d: d["rain"])
    span = f"{len(days)} day{'s' if len(days) != 1 else ''}"
    if best["rain"] <= 0:
        return f"No rain in the next {span} of the forecast."
    return (f"No day in the next {span} looks likely to rain; the best chance is {_day_name(best['date'], today)} "
            f"at {best['rain']}%.")


def _today(card: dict, today: date) -> Optional[dict]:
    """Today's forecast day, or None."""
    return next((d for d in _days(card) if d["date"] == today.isoformat()), None)


def _tomorrow(card: dict, today: date) -> Optional[dict]:
    """Tomorrow's forecast day, or None."""
    from datetime import timedelta

    return next((d for d in _days(card) if d["date"] == (today + timedelta(days=1)).isoformat()), None)


def _driest(card: dict, today: date) -> Optional[float]:
    """Pure logic. Today's lowest relative humidity from the forecast's hours, or None."""
    rh = [h.get("rh") for h in card.get("hours") or [] if str(h.get("time", "")).startswith(today.isoformat())
          and _num(h.get("rh"))]
    return min(rh) if rh else None


def burn_ok(context, words: str = "", today: Optional[date] = None) -> str:
    """For "is it a good day to burn brush?": today's gusts, dryness and rain against the usual limits, the burn ban
    and permit first; an unknown wind said as unknown, never "light"."""
    from core.build_sequence import _mph, gust_words

    card = _card(context)
    if not card:
        return NO_FORECAST
    today = today or date.today()
    day = _today(card, today)
    if day is None:
        return NOT_TODAY
    unit = _unit(card)
    first = "Check your county's burn ban and permit first (and never on a red flag day). "
    gust = day.get("gust")
    if not _num(gust):
        return first + "I don't have today's wind, so I can't say it's calm enough; look for under about 15 mph."
    if _mph(gust, unit) >= BURN_GUST_MPH:
        return first + f"Not today: gusts to {gust_words(gust, unit)} carry embers; wait for a calm day, under about 15 mph."
    dry = _driest(card, today)
    if dry is not None and dry < 25:
        return first + f"Not today: the air gets as dry as {dry:g}% humidity, and a fire runs in dry air; wait for a damper day."
    rain = day.get("rain") if _num(day.get("rain")) else 0
    wet = f" With a {rain}% chance of rain today, it may not burn well, but it won't run." if rain >= RAIN_LIKELY else ""
    return (first + f"By the forecast today suits it: gusts to {gust_words(gust, unit)}.{wet} Keep the pile small, a "
            "hose and a shovel at hand, clear 10 ft around it, and stay until it's cold.")


def spray_ok(context, words: str = "", today: Optional[date] = None) -> str:
    """For "is it too windy to spray?": today's gusts, today's and tomorrow's rain and the heat against the label's
    usual limits (a gust over 10 mph means the wind's too gusty; no rain within a day; under about 85 F), the figures
    it doesn't have said so."""
    from core.build_sequence import _f, _mph, gust_words

    card = _card(context)
    if not card:
        return NO_FORECAST
    today = today or date.today()
    day = _today(card, today)
    if day is None:
        return NOT_TODAY
    unit = _unit(card)
    breeze = "5 to 16 km/h" if unit == "°C" else "3 to 10 mph"
    reasons, unknown = [], []
    gust = day.get("gust")
    if not _num(gust):
        unknown.append("the wind")
    elif _mph(gust, unit) > SPRAY_GUST_MPH:
        reasons.append(f"gusts to {gust_words(gust, unit)} would drift it")
    tomorrow = _tomorrow(card, today) or {}
    rains = [(d.get("rain"), when) for d, when in ((day, "today"), (tomorrow, "tomorrow")) if _num(d.get("rain"))]
    for chance, when in rains:
        if chance >= RAIN_LIKELY:
            reasons.append(f"a {chance}% chance of rain {when} would wash it off")
            break
    if not any(when == "today" for _c, when in rains):
        unknown.append("today's rain")
    if _num(day.get("high")):
        if _f(day["high"], unit) > 85:
            reasons.append("the heat makes many sprays drift as vapor and burn leaves")
    else:
        unknown.append("today's high")
    if reasons:
        return "Not today: " + "; ".join(reasons) + f". Spray in a steady {breeze} breeze, early or late, with a dry day ahead."
    missing = f" I don't have {' or '.join(unknown)}, so check before you start." if unknown else ""
    return (f"Today looks fine for it by the forecast: spray early or late, in a steady {breeze} breeze (dead calm can "
            f"drift too), with no rain due by tomorrow, and follow the label.{missing}")


def hens_tonight(context, words: str = "", now: Optional[datetime] = None) -> str:
    """For "should I bring the chickens in tonight?": hens handle cold dry and out of drafts; tonight's low
    (`_tonight`) said, rounded, with what to watch; a forecast that doesn't reach today said so."""
    from core.build_sequence import _f

    card = _card(context)
    low = _tonight(card, now) if card else None
    if low is None:
        return NO_FORECAST if not card else NOT_TODAY
    unit = _unit(card)
    low_f = _f(low, unit)
    lead = f"Tonight's low is about {_deg(low, unit)}. "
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
