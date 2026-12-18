"""
core.date_said
================

Plain date questions answered in code (a hundred-and-seventy-ninth mixed sweep, 2026-12-18: "what's the
date next Tuesday?", "what day of the week is January 1?" and "how long until the weekend?" went to the model,
which can't count days reliably). `answer` reads the question and works it out from today: a weekday named ("next
Tuesday", "this Friday": core/weather.days_meant, the same reading the calendar uses), a month and day ("January 1",
"July 4th", the next one coming), the days left to Saturday, and the days to a season's usual first day (sweep
185: "how long until spring?"). None for anything else, so the model or another
route answers. Pure logic but for today's date.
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


def _day(when: date) -> str:
    """A day as he'd say it: "Tuesday, December 22"."""
    return f"{when:%A}, {when:%B} {when.day}"


def answer(words: str, today: Optional[date] = None) -> Optional[str]:
    """The date a weekday names, the weekday a date falls on, the days to the weekend, or to a season ("how long until
    spring?", `_SEASON`, sweep 185), worked out from today; None
    when the words aren't one of those (or the date doesn't exist, "February 30")."""
    said = str(words or "")
    today = today or date.today()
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
