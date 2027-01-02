"""
core.date_said
================

Plain date questions answered in code (a hundred-and-seventy-ninth mixed sweep, 2026-12-18: "what's the
date next Tuesday?", "what day of the week is January 1?" and "how long until the weekend?" went to the model,
which can't count days reliably). `answer` reads the question and works it out from today: a weekday named ("next
Tuesday", "this Friday": core/weather.days_meant, the same reading the calendar uses), a month and day ("January 1",
"July 4th", the next one coming), the days left to Saturday, and the days to a season's usual first day (sweep
185: "how long until spring?"), and (sweep 619) when daylight saving time starts and ends by the person's country
(`_DST`), the shortest and longest days and the solstices by hemisphere (`_SOLSTICE`), and whether a year is a leap
year (`_LEAP`). None for anything else, so the model or another route answers. Pure logic but for today's date.
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Optional

_MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
           "november", "december")
_DATE_OF = re.compile(r"^\s*(?:hey mia,? )?what(?:'s| is) (?:the )?date (?:of |for |on )?(?P<when>(?:next|this|last|"
                      r"coming) (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|(?:monday|tuesday|wednesday|"
                      r"thursday|friday|saturday|sunday)(?: next week)?|tomorrow|the day after tomorrow)\s*[?.!]*\s*$",
                      re.I)
_WEEKDAY_OF = re.compile(r"^\s*(?:hey mia,? )?what day (?:of the week )?(?:is|does|will) (?P<month>" + "|".join(_MONTHS)
                         + r") (?P<day>\d{1,2})(?:st|nd|rd|th)?(?:,? (?P<year>\d{4}))?(?: (?:fall|land) on| be)?"
                         r"\s*[?.!]*\s*$", re.I)
_WEEKEND = re.compile(r"^\s*(?:hey mia,? )?how (?:long|many days) (?:is it )?(?:until|till|til|to) (?:the )?weekend"
                      r"\s*[?.!]*\s*$", re.I)


# "how long until spring?" (sweep 185): the seasons by their usual first days in the north (the equinoxes and solstices
# move a day either way by year, so "about")
_SEASONS = {"spring": (3, 20), "summer": (6, 21), "fall": (9, 22), "autumn": (9, 22), "winter": (12, 21)}
_SEASON = re.compile(r"^\s*(?:hey mia,? )?how (?:long|many (?:days|weeks)) (?:is it )?(?:until|till|til|to|before) "
                     r"(?:the first day of )?(?P<season>spring|summer|fall|autumn|winter)\s*[?.!]*\s*$", re.I)


# sweep 619: daylight saving time ("when does daylight saving time start/end"), the solstices ("what's the shortest day
# of the year", "what is the winter solstice") and leap years ("is it a leap year") went to the model
_DST = re.compile(r"^\s*(?:hey mia,? )?(?:when (?:does|do|is|will)|what day (?:does|do|is)) (?:the )?(?:daylight sav\w+(?: time)?|dst|"
                  r"the (?:time|clocks?) change|(?:the )?clocks? (?:go|spring|fall|change))(?: (?P<which>start|begin|end|stop|"
                  r"forward|back|ahead|change))?(?: this year| next)?\s*[?.!]*\s*$", re.I)
_SOLSTICE = re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) the (?P<length>shortest|longest) day (?:of the year)?|when is the "
                       r"(?P<length2>shortest|longest) day(?: of the year)?|what(?:'s| is) (?:the )?(?P<which>winter|summer) "
                       r"solstice|when is (?:the )?(?P<which2>winter|summer) solstice)\s*[?.!]*\s*$", re.I)
_LEAP = re.compile(r"^\s*(?:hey mia,? )?is (?:it a|this a|this year a|(?P<year>\d{4}) a) leap year\s*[?.!]*\s*$", re.I)
_SOUTH = ("AU", "NZ")  # the listed regions south of the equator: their seasons are the other way round


def _nth_sunday(year: int, month: int, nth: int) -> date:
    """Pure logic. The nth Sunday of a month (nth -1 for the last)."""
    if nth > 0:
        first = date(year, month, 1)
        return first + timedelta(days=(6 - first.weekday()) % 7 + 7 * (nth - 1))
    last = date(year + (month == 12), month % 12 + 1, 1) - timedelta(days=1)
    return last - timedelta(days=(last.weekday() + 1) % 7)


def _dst_days(country: str, year: int):
    """Pure logic. (clocks forward, clocks back) in a listed region's rules, or None where it isn't known here."""
    if country in ("US", "CA"):
        return _nth_sunday(year, 3, 2), _nth_sunday(year, 11, 1)
    if country in ("GB", "IE"):
        return _nth_sunday(year, 3, -1), _nth_sunday(year, 10, -1)
    if country == "AU":
        return _nth_sunday(year, 10, 1), _nth_sunday(year, 4, 1)
    if country == "NZ":
        return _nth_sunday(year, 9, -1), _nth_sunday(year, 4, 1)
    return None


def _dst(found, today: date, country: str) -> Optional[str]:
    """Pure logic. When the clocks next go forward or back where the person lives."""
    which = (found.group("which") or "").lower()
    ending = which in ("end", "stop", "back") or re.search(r"\bfall\b", found.group(0), re.I)
    days = _dst_days(country, today.year)
    if days is None:
        return None
    forward, back = days
    if forward < today:
        forward = _dst_days(country, today.year + 1)[0]
    if back < today:
        back = _dst_days(country, today.year + 1)[1]
    note = {"US": " (not in Hawaii or most of Arizona)", "AU": " (not in Queensland, Western Australia or the Northern "
            "Territory)", "CA": " (not in most of Saskatchewan)"}.get(country, "")
    when = "2 a.m." if country in ("US", "CA", "AU", "NZ") else "1 a.m."
    if ending:
        return f"Daylight saving time ends {_day(back)}, {back.year}, at {when}: clocks go back an hour{note}."
    if which in ("start", "begin", "forward", "ahead"):
        return f"Daylight saving time starts {_day(forward)}, {forward.year}, at {when}: clocks go forward an hour{note}."
    first, second = sorted(((forward, "forward"), (back, "back")))
    return (f"The clocks next go {first[1]} an hour on {_day(first[0])}, {first[0].year}, at {when}, and {second[1]} on "
            f"{_day(second[0])}, {second[0].year}{note}.")


def _solstice(found, today: date, country: str) -> str:
    """Pure logic. The shortest or longest day, or a solstice, in the person's hemisphere."""
    south = country in _SOUTH
    length = (found.group("length") or found.group("length2") or "").lower()
    which = (found.group("which") or found.group("which2") or "").lower()
    if not which:
        which = "winter" if length == "shortest" else "summer"
    december = (which == "winter") != south
    month, day = (12, 21) if december else (6, 21)
    when = date(today.year, month, day)
    if when < today:
        when = date(today.year + 1, month, day)
    kind = "shortest" if which == "winter" else "longest"
    return (f"The {which} solstice, the {kind} day of the year {'south' if south else 'north'} of the equator, is around "
            f"{_day(when)}, {when.year} (the 20th to 22nd, by year). After it the days get "
            f"{'longer' if kind == 'shortest' else 'shorter'} again.")


def _is_leap(year: int) -> bool:
    """Pure logic. The Gregorian rule: every fourth year, but not centuries unless they divide by 400."""
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def _day(when: date) -> str:
    """A day as he'd say it: "Tuesday, December 22"."""
    return f"{when:%A}, {when:%B} {when.day}"


def answer(words: str, today: Optional[date] = None, country: str = "US") -> Optional[str]:
    """The date a weekday names, the weekday a date falls on, the days to the weekend, or to a season ("how long until
    spring?", `_SEASON`, sweep 185), worked out from today; daylight saving time by `country`, the solstices by its
    hemisphere and leap years (sweep 619); None when the words aren't one of those (or the date doesn't exist,
    "February 30", or daylight saving isn't known for the country)."""
    said = str(words or "")
    today = today or date.today()
    country = (country or "US").upper()
    found = _DST.match(said)
    if found:
        return _dst(found, today, country)
    found = _SOLSTICE.match(said)
    if found:
        return _solstice(found, today, country)
    found = _LEAP.match(said)
    if found:
        year = int(found.group("year") or today.year)
        if _is_leap(year):
            return f"Yes: {year} is a leap year, so February has 29 days."
        after = next(y for y in range(year + 1, year + 9) if _is_leap(y))
        return f"No: {year} isn't a leap year. The next one is {after}."
    found = _SEASON.match(said)
    if found:
        name = found.group("season").lower()
        month, day = _SEASONS[name]
        start = date(today.year, month, day)
        if start < today:
            start = date(today.year + 1, month, day)
        gap = (start - today).days
        if gap == 0:
            return f"It's the first day of {name} today."
        weeks = f", about {round(gap / 7)} weeks" if gap >= 14 else ""
        return f"About {gap} day{'s' if gap != 1 else ''}{weeks}: {name} starts around {start:%B} {start.day}, {start.year}."
    found = _DATE_OF.match(said)
    if found:
        from core.weather import days_meant

        days = days_meant(found.group("when"), today)
        if not days:
            return None
        return f"{found.group('when')[:1].upper() + found.group('when')[1:]} is {_day(days[0])}, {days[0].year}."
    found = _WEEKDAY_OF.match(said)
    if found:
        month = _MONTHS.index(found.group("month").lower()) + 1
        year = int(found.group("year")) if found.group("year") else today.year
        try:
            when = date(year, month, int(found.group("day")))
            if not found.group("year") and when < today:
                when = date(year + 1, month, int(found.group("day")))  # the next one coming
        except ValueError:
            return None
        verb = "was" if when < today else "is"
        return f"{when:%B} {when.day}, {when.year} {verb} a {when:%A}."
    if _WEEKEND.match(said):
        left = (5 - today.weekday()) % 7
        if today.weekday() >= 5:
            return "It's the weekend now."
        saturday = today + timedelta(days=left)
        return f"{left} day{'s' if left != 1 else ''} until the weekend ({_day(saturday)})."
    return None
