"""
core.weather
==============

The weather on the Dashboard (DEC-0153, Zac 2026-11-11: "yes", she may
fetch it online). MIA had no weather source; this is it.

What it does: the person names their town once (on the Dashboard or by
voice); MIA finds it with Open-Meteo's geocoding and keeps it as their own
setting (`weather.place`: name, latitude, longitude). The Dashboard and the
frame then show the weather there: now, today's high and low, and
tomorrow, from Open-Meteo's forecast (no account, no key), in Fahrenheit
for the US and Celsius elsewhere (core/region.py).

How:
- `place(context)` / `unit_for(context)`: the person's town, and °F or °C.
- `read(raw, unit)` (pure): Open-Meteo's answer as the card's words.
- `find_place(words, fetch)`: a town by name, or None.
- `card(context, fetch)`: what the Dashboard shows. A forecast is kept for
  FRESH_MINUTES; an older one is shown while a new one is fetched on a
  thread of its own (the one network wait this module has), so a page never
  waits on the internet. With no town it says so; offline it keeps the last
  forecast or shows nothing. Nothing goes online from a test run unless the
  test hands in its own `fetch`.
- The action `weather.place` sets the town (undoable: the setting writes
  through atomic_write), from the Dashboard's box and the voice tool.
`say_days(context, words)`: the weather for the days his words name (a weekday, the weekend, the day after tomorrow,
this week; `days_meant`), from the week's forecast the card keeps, for the get_weather tool.
"""

from __future__ import annotations

import json
import os
import threading
import time
import re
import urllib.parse
import urllib.request
from datetime import date, timedelta
from typing import Callable, Optional

from core import person_settings
from core.actions import ACTION_TYPES, ActionError, ActionType, Unavailable
from core.logger import get_logger

log = get_logger(__name__)

KEY = "weather.place"
FRESH_MINUTES = 30
AGENT = "MIA-personal-assistant/1.0 (weather on her dashboard)"
GEOCODE = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST = "https://api.open-meteo.com/v1/forecast"
# WMO weather codes as Open-Meteo sends them, in plain words.
CODES = {0: "Clear", 1: "Mostly clear", 2: "Partly cloudy", 3: "Overcast", 45: "Fog", 48: "Freezing fog",
         51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle", 56: "Freezing drizzle", 57: "Freezing drizzle",
         61: "Light rain", 63: "Rain", 65: "Heavy rain", 66: "Freezing rain", 67: "Freezing rain", 71: "Light snow",
         73: "Snow", 75: "Heavy snow", 77: "Snow grains", 80: "Light showers", 81: "Showers", 82: "Heavy showers",
         85: "Snow showers", 86: "Heavy snow showers", 95: "Thunderstorms", 96: "Thunderstorms with hail",
         99: "Thunderstorms with hail"}
FAHRENHEIT_COUNTRIES = {"US", "LR", "BS", "BZ", "KY", "PW"}

_kept: dict[tuple, dict] = {}  # (lat, lon, unit) -> {"at": monotonic seconds, "card": the read forecast}
_fetching: set[tuple] = set()
_lock = threading.Lock()


def _fetch_json(url: str) -> dict:
    """One Open-Meteo request with MIA's own user agent (10-second timeout, at most 1 MB)."""
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=10) as answer:
        return json.loads(answer.read(1_000_000).decode("utf-8"))


def place(context) -> Optional[dict]:
    """The person's town for the weather ({name, lat, lon}), or None until they name one."""
    got = person_settings.get(context, KEY, None) if getattr(context, "config", None) is not None else None
    if isinstance(got, dict) and isinstance(got.get("lat"), (int, float)) and isinstance(got.get("lon"), (int, float)):
        return {"name": str(got.get("name") or ""), "lat": float(got["lat"]), "lon": float(got["lon"])}
    return None


def unit_for(context) -> str:
    """ "fahrenheit" in the countries that use it (the person's country, core/region.py), else "celsius"."""
    try:
        from core.region import country_of

        return "fahrenheit" if country_of(context) in FAHRENHEIT_COUNTRIES else "celsius"
    except Exception:  # noqa: BLE001 - no region to read: the metric default
        return "celsius"


def forecast_url(lat: float, lon: float, unit: str) -> str:
    """Pure logic. The forecast request: now, and the week's highs, lows, weather, chances of rain and strongest
    gusts (mph with Fahrenheit, km/h with Celsius; today and tomorrow for the Dashboard, the weekend for "what should
    I do this weekend?", a storm for core/storm_ready.py), and each hour's temperature, humidity and wind (the heat
    index and wind chill for core/outdoor_work.py)."""
    query = {"latitude": f"{lat:.4f}", "longitude": f"{lon:.4f}", "current": "temperature_2m,weather_code",
             "daily": "temperature_2m_max,temperature_2m_min,weather_code,precipitation_probability_max,"
                      "wind_gusts_10m_max",
             "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m",
             "forecast_days": 7,
             "temperature_unit": unit, "wind_speed_unit": "mph" if unit == "fahrenheit" else "kmh",
             "timezone": "auto"}
    return FORECAST + "?" + urllib.parse.urlencode(query)


def read(raw: dict, unit: str) -> Optional[dict]:
    """Pure logic. Open-Meteo's answer as {temp, words (now), today_words (the whole day's), high, low, tomorrow:
    {high, low, words, rain?, gust?}, days: [{date, high, low, words, rain?, gust?}], hours: [{time, temp, rh, wind}]
    (the first 48, as given; [] without them), elevation (metres, as Open-Meteo gives it, or None), unit: "°F"}, every
    daily temperature
    rounded, a day's chance of rain and strongest gust (mph with °F, km/h with °C) when it's given (tomorrow None, and a day left out of `days`, when its figures have a gap);
    None when it isn't a forecast."""
    try:
        now, daily = raw["current"], raw["daily"]
        sign = "°F" if unit == "fahrenheit" else "°C"

        def day(i: int) -> dict:
            """One day's high, low and words, and its chance of rain (`rain`, percent) when the forecast has it."""
            got = {"high": round(daily["temperature_2m_max"][i]), "low": round(daily["temperature_2m_min"][i]),
                   "words": CODES.get(int(daily["weather_code"][i]), "")}
            chances = daily.get("precipitation_probability_max")
            if chances and len(chances) > i and chances[i] is not None:
                got["rain"] = round(chances[i])
            gusts = daily.get("wind_gusts_10m_max")
            if gusts and len(gusts) > i and gusts[i] is not None:
                got["gust"] = round(gusts[i])
            return got

        today = day(0)
        try:  # a gap in tomorrow's figures leaves tomorrow out, never today (review 2026-11-23)
            tomorrow = day(1) if len(daily.get("time") or []) > 1 else None
        except (KeyError, IndexError, TypeError, ValueError):
            tomorrow = None
        days = []
        for i, when in enumerate(daily.get("time") or []):
            try:  # each whole day, by its date; one with a gap is left out
                days.append({"date": str(when), **day(i)})
            except (KeyError, IndexError, TypeError, ValueError):
                continue
        hourly, hours = raw.get("hourly") or {}, []
        for i, when in enumerate((hourly.get("time") or [])[:48]):  # today's and tomorrow's
            try:
                hours.append({"time": str(when), "temp": hourly["temperature_2m"][i],
                              "rh": hourly["relative_humidity_2m"][i], "wind": hourly["wind_speed_10m"][i]})
            except (KeyError, IndexError, TypeError):
                continue
        return {"temp": round(now["temperature_2m"]), "words": CODES.get(int(now["weather_code"]), ""),
                "high": today["high"], "low": today["low"], "tomorrow": tomorrow, "unit": sign,
                "today_words": today["words"],  # the whole day's, not only now (a clear morning, storms later)
                "days": days, "hours": hours,
                "elevation": raw.get("elevation")}  # metres, the town's (core/canning_times.py reads it)
    except (KeyError, IndexError, TypeError, ValueError):
        return None


def find_place(words: str, fetch: Callable[[str], dict] = _fetch_json) -> Optional[dict]:
    """A town by name through Open-Meteo's geocoding: {name ("Springfield, Illinois"), lat, lon}, or None."""
    words = " ".join(str(words or "").split())[:80]
    if not words:
        return None
    raw = fetch(GEOCODE + "?" + urllib.parse.urlencode({"name": words.split(",")[0], "count": 5, "language": "en"}))
    results = raw.get("results") or []
    rest = [w.strip().lower() for w in words.split(",")[1:] if w.strip()]
    if rest:  # "Springfield, Illinois": the one in the state or country they named
        results = [r for r in results if any(w in (str(r.get("admin1", "")) + " " + str(r.get("country", ""))).lower()
                                             for w in rest)] or results
    if not results:
        return None
    r = results[0]
    name = ", ".join(x for x in (r.get("name"), r.get("admin1") or r.get("country")) if x)
    return {"name": name, "lat": float(r["latitude"]), "lon": float(r["longitude"])}


def _refresh(key: tuple, fetch: Callable[[str], dict]) -> None:
    """Fetches and keeps one forecast; a failure leaves the last one in place."""
    try:
        got = read(fetch(forecast_url(key[0], key[1], key[2])), key[2])
        if got is not None:
            with _lock:
                _kept[key] = {"at": time.monotonic(), "card": got}
    except Exception as problem:  # noqa: BLE001 - offline or Open-Meteo down: keep what we had
        log.info("Weather: no forecast this time (%s)", problem)
    finally:
        with _lock:
            _fetching.discard(key)


def card(context, fetch: Optional[Callable[[str], dict]] = None) -> dict:
    """The Dashboard's weather: {status, place, ...the forecast} once there is one; {status: "PLANNED", set: True} with
    no town yet; {status: "REAL", loading: True} the first time, while it's fetched. A forecast older than
    FRESH_MINUTES is shown while a new one comes (fetched on its own thread, never during a test run unless `fetch` is
    given, which runs at once)."""
    where = place(context)
    if where is None:
        return {"status": "PLANNED", "set": True, "text": None}
    key = (round(where["lat"], 3), round(where["lon"], 3), unit_for(context))
    with _lock:
        kept = _kept.get(key)
        stale = kept is None or time.monotonic() - kept["at"] > FRESH_MINUTES * 60
        start = stale and key not in _fetching
        if start:
            _fetching.add(key)
    if start:
        if fetch is not None:
            _refresh(key, fetch)
        elif os.environ.get("PYTEST_CURRENT_TEST"):
            with _lock:
                _fetching.discard(key)  # never online from a test run
        else:
            threading.Thread(target=_refresh, args=(key, _fetch_json), daemon=True, name="mia-weather").start()
        with _lock:
            kept = _kept.get(key)
    if kept is None:
        return {"status": "REAL", "place": where["name"], "loading": True, "text": None}
    c = kept["card"]
    text = f"{c['temp']}{c['unit']}, {c['words'].lower()}" if c["words"] else f"{c['temp']}{c['unit']}"
    return {"status": "REAL", "place": where["name"], "text": text, **c}


def say(context) -> str:
    """The weather in a sentence, for "what's the weather?" (now, today and tomorrow; a named day is `say_days`)."""
    got = card(context)
    if got.get("set"):
        return "I don't know your town yet. Tell me which one, like \"my town is Springfield, Illinois\"."
    if got.get("loading") or not got.get("text"):
        return f"I'm getting the weather for {got.get('place') or 'your town'}; ask me again in a moment."
    line = f"In {got['place']} it's {got['text']}; today {got['high']} and {got['low']}."
    t = got.get("tomorrow")
    return line + (f" Tomorrow: {t['words'].lower()}, {t['high']} and {t['low']}." if t else "")


WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def days_meant(words: str, today: date) -> Optional[list]:
    """Pure logic. The days a question asks about ("Saturday", "the day after tomorrow", "this weekend", "this week",
    "tomorrow"), today on; only a follow-up's own words count (before its " (after: ...)"), so "and the day after?"
    after "what's the weather tomorrow?" is the day after tomorrow. None when it names no day.
    A weekday named wins over "this week", and the weekend asked on a Sunday is that day. A holiday ("christmas",
    core/holidays.py) or a written date ("december 25") is its next date (sweep 344)."""
    own = str(words or "").lower().replace("’", "'").split(" (after:")[0]
    from core import holidays

    name = holidays.named(own)
    if name and re.search(rf"\b(?:{holidays.HOLIDAYS[name][0]})\b", own):
        falls = holidays.day_of(name, today.year)
        return [falls if falls >= today else holidays.day_of(name, today.year + 1)]
    written = re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? (\d{1,2})(?:st|nd|rd|th)?\b", own)
    if written:
        month = "jan feb mar apr may jun jul aug sep oct nov dec".split().index(written.group(1)) + 1
        try:
            when = date(today.year, month, int(written.group(2)))
            return [when if when >= today else date(today.year + 1, month, int(written.group(2)))]
        except ValueError:
            pass  # "february 30": no such day, so no day named
    if "weekend" in own:
        if today.weekday() == 6:
            return [today]  # asked on a Sunday: the weekend is today (review 2026-11-24: it said next Saturday too)
        saturday = today + timedelta(days=(5 - today.weekday()) % 7)
        return [saturday, saturday + timedelta(days=1)]
    for n, name in enumerate(WEEKDAYS):  # a day named wins over "this week" ("wednesday this week")
        if re.search(rf"\b{name}\b", own):
            return [today + timedelta(days=(n - today.weekday()) % 7)]
    if "week" in own:
        return [today + timedelta(days=i) for i in range(7)]
    if "day after" in own:
        return [today + timedelta(days=2)]
    if "tomorrow" in own:
        return [today + timedelta(days=1)]
    if re.search(r"\b(?:today|tonight)\b", own):
        return [today]
    return None


def _day_words(day: dict, unit: str) -> str:
    """Pure logic. One day in words: "Saturday: light rain, 54 and 39, a 60% chance of rain, gusts to 30 mph"."""
    when = date.fromisoformat(day["date"])
    parts = [str(day.get("words") or "").lower(), f"{day['high']} and {day['low']}{unit}"]
    if day.get("rain") is not None:
        parts.append(f"a {day['rain']}% chance of rain")
    if day.get("gust") is not None:
        parts.append(f"gusts to {day['gust']} {'mph' if 'F' in unit else 'km/h'}")
    return f"{when.strftime('%A')}: " + ", ".join(p for p in parts if p)


def say_days(context, words: str, today: Optional[date] = None) -> str:
    """The weather for the days his words ask about (`days_meant`), from the week's forecast; `say` when they name
    none; a day past the forecast said as that."""
    today = today or date.today()
    asked = days_meant(words, today)
    if asked is None:
        return say(context)
    got = card(context)
    if got.get("set") or got.get("loading") or not got.get("days"):
        return say(context)
    by_day = {d["date"]: d for d in got["days"]}
    said = [_day_words(by_day[d.isoformat()], got.get("unit", "")) for d in asked if d.isoformat() in by_day]
    if not said:
        return f"The forecast I have doesn't reach that far for {got.get('place') or 'your town'}; it covers the next week."
    return f"In {got.get('place') or 'your town'}: " + "; ".join(said) + "."


def _describe(context, params) -> str:
    """The approval sentence for `weather.place`."""
    words = " ".join(str(params.get("place") or "").split())
    if not words:
        raise ActionError("Which town? Its name, and the state or country if there are several.")
    return f"Use {words[:80]} for the weather"


def _do(context, params, fetch: Callable[[str], dict] = _fetch_json) -> str:
    """Does `weather.place`: finds the town online and keeps it as the person's own; Unavailable when the
    weather service can't be reached."""
    _describe(context, params)
    try:
        found = find_place(str(params["place"]), fetch)
    except Exception:  # noqa: BLE001 - offline
        raise Unavailable("I couldn't reach the weather service to find that town. Try again when you're online.") from None
    if found is None:
        raise ActionError("I couldn't find a town by that name. Try adding the state or country.")
    person_settings.put(context, KEY, found)
    return f"The weather is for {found['name']} now."


WEATHER_ACTIONS = {a.kind: a for a in (
    ActionType("weather.place", "Use This Town", {"place": "the town's name, with its state or country if needed"},
               _describe, _do),
)}
ACTION_TYPES.update(WEATHER_ACTIONS)
