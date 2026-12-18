"""
core.people_said
================

What it is: the people he knows, said and asked about, answered in code (a hundred-and-ninetieth mixed day,
2026-12-18: of thirty sentences about people, twenty-eight went to the model). What it does, only for someone in
his People by name (first name or whole name, case aside):

- **A birthday** ("when is Sarah's birthday?"), with the days until it and the age turning when the year is known
  ("how old is Sarah turning?"); a birthday kept with no year says so rather than guess.
- **Whose birthday is coming up**, through list_upcoming_birthdays.
- **Caught up** ("I called Sarah today", "I talked to Sarah", "had lunch with Sarah") through caught_up_with, so the
  last contact is today; and **when he last talked to someone**, from that day.
- **Who he hasn't talked to in a while**: the three longest since a contact (never contacted first).
- **What someone likes**, kept ("Sarah likes gardening and coffee", through update_person's favorite_thing) and asked
  ("what does Sarah like?"), and **news** ("Sarah got a new job", a dated note through update_person), with "what's
  new with Sarah?" read from the newest notes.
- **Who owes him money** ("does anyone owe me money?"), through list_ious (his IOUs, DEC-0301).

How: `answer(context, words)` tries each in that order and returns None for anything else (a name not in his
People, a question that isn't one of these), so the turn goes on. Changes go through the tools, so "undo that"
works; reads are read only.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_NAME = r"(?P<name>[A-Z][a-zA-Z'-]+(?: [A-Z][a-zA-Z'-]+)?)"
_LEAD = r"^\s*(?:hey mia,? )?"
_END = r"\s*[?.!]*\s*$"
_BIRTHDAY = re.compile(_LEAD + r"(?:when(?:'s| is)|what(?:'s| is)(?: the date of)?) " + _NAME + r"'s? birthday" + _END, re.I)
_TURNING = re.compile(_LEAD + r"how old (?:is|will) " + _NAME + r" (?:turning|going to be|be|turn)(?: this year| on "
                      r"(?:his|her|their) birthday)?" + _END, re.I)
_UPCOMING = re.compile(_LEAD + r"(?:(?:whose|who(?:'s| has a| has)) birthdays? (?:is |are )?(?:coming up|next|soon)|"
                       r"(?:any|are there any) birthdays (?:coming up|soon|this month))" + _END, re.I)
_CAUGHT = re.compile(_LEAD + r"i (?:just )?(?:called|phoned|texted|talked to|talked with|spoke (?:to|with)|saw|visited|"
                     r"caught up with|had (?:lunch|dinner|breakfast|coffee|a beer|drinks) with|went (?:out )?to "
                     r"(?:lunch|dinner) with) " + _NAME + r"(?: (?:today|this (?:morning|afternoon|evening)|tonight|"
                     r"just now|earlier))?" + _END, re.I)
_LAST = re.compile(_LEAD + r"when (?:did|was the last time) i (?:last )?(?:talk(?:ed)? to|talk(?:ed)? with|call(?:ed)?|"
                   r"see|saw|speak to|spoke to|catch up with|caught up with|hear from|heard from) " + _NAME +
                   r"(?: last)?" + _END, re.I)
_STALE = re.compile(_LEAD + r"(?:who (?:haven't|havent) i (?:talked to|called|seen|caught up with|heard from) in "
                    r"(?:a while|a long time|ages|forever)|who should i (?:call|catch up with|reach out to))" + _END,
                    re.I)
_LIKES = re.compile(_LEAD + _NAME + r" (?:likes|loves|really likes|is into|enjoys) (?P<what>[a-z][a-z ,'&-]{2,60})" +
                    _END, re.I)
_LIKES_ASK = re.compile(_LEAD + r"what (?:does|do) " + _NAME + r" (?:like|love|enjoy|like to do|collect|want)" + _END, re.I)
_NEWS = re.compile(_LEAD + _NAME + r" (?:just )?(?P<what>(?:got|is getting|has) (?:a new job|a new (?:car|house|truck|"
                   r"puppy|dog|cat)|married|engaged|divorced|a promotion|promoted|pregnant|a baby)|is (?:pregnant|"
                   r"engaged|retiring|moving|in the hospital|sick)|had (?:a baby|surgery)|retired|moved(?: to [A-Z]"
                   r"[a-zA-Z ]{1,30})?|graduated)" + _END, re.I)
_OWED = re.compile(_LEAD + r"(?:does anyone|do any of them|who|who all|does anybody) (?:still )?owes? me(?: any)?(?: money| "
                   r"anything)?" + _END, re.I)
_NEWS_ASK = re.compile(_LEAD + r"what(?:'s| is) (?:new|going on|happening) with " + _NAME + _END, re.I)


def _person(context, name: str):
    """The one person of his the name means (whole name, or a first name only one of them has; the said name's first
    word when two were caught, "Sarah really"), or None."""
    rel = getattr(context, "relationships", None)
    if rel is None or not name:
        return None
    try:
        people = list(rel.all_people())
    except Exception:  # noqa: BLE001  no people then
        return None
    wanted = name.strip().lower()
    exact = [p for p in people if p.name.lower() == wanted]
    if len(exact) == 1:
        return exact[0]
    for said in (wanted, wanted.split()[0]):  # "Sarah really likes...": the name is the first word
        first = [p for p in people if p.name.lower() == said or p.name.lower().split()[0] == said]
        if len(first) == 1:
            return first[0]
    return None


def _run(context, tool: str, arguments: dict) -> Optional[str]:
    """A tool run on his words' behalf, or None when it can't be."""
    actions = getattr(context, "assistant_actions", None)
    if actions is None:
        return None
    try:
        return actions.execute(context, tool, arguments)
    except Exception:
        log.exception("Couldn't run %s", tool)
        return None


def _birthday(person, today: date, age: bool = False) -> str:
    """A person's birthday said: the day, the days until it and the age turning when the year is known; asked the
    age (`age`) with no year kept, that the year isn't known and how to give it."""
    from core.assistant_life_actions import _NO_YEAR, days_until, speak_birthday

    if not person.birthday:
        return (f"I don't have {person.name}'s birthday. Say \"{person.name}'s birthday is March 3\" and I'll keep "
                "it.")
    days = days_until(person.birthday, today)
    when = "" if days is None else (" That's today!" if days == 0 else f" That's in {days} day{'s' if days != 1 else ''}.")
    out = f"{person.name}'s birthday is {speak_birthday(person.birthday).split(',')[0]}.{when}"
    try:
        born = date.fromisoformat(person.birthday)
    except ValueError:
        return out
    if born.year != _NO_YEAR and days is not None:
        turning = (today.year + (1 if (today.month, today.day) > (born.month, born.day) else 0)) - born.year
        out += f" {person.name} turns {turning}."
    elif age:
        day = speak_birthday(person.birthday).split(",")[0]
        out += (f" I don't have the year {person.name} was born: say \"{person.name}'s birthday is {day}\" with the year "
                "and I'll know the age.")
    return out


def _since(iso: str, today: date) -> Optional[int]:
    """Days since an ISO date, or None when there's none."""
    try:
        return (today - date.fromisoformat(iso)).days
    except (TypeError, ValueError):
        return None


def answer(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """Who owes him money, a birthday, the age turning, birthdays coming up, a contact kept or asked about, who he hasn't talked to, what
    someone likes (kept or asked) and their news (kept or asked), for someone in his People (see the module); None
    otherwise."""
    said = str(words or "").replace("’", "'").strip()
    today = today or date.today()
    if _OWED.match(said):  # "does anyone owe me money?": his IOUs (DEC-0301)
        return _run(context, "list_ious", {})
    if _UPCOMING.match(said):
        return _run(context, "list_upcoming_birthdays", {})
    if _STALE.match(said):
        rel = getattr(context, "relationships", None)
        people = list(rel.all_people()) if rel is not None else []
        if not people:
            return None
        ranked = sorted(people, key=lambda p: (p.last_contact or "0000-00-00", p.name))[:3]
        parts = []
        for p in ranked:
            days = _since(p.last_contact, today)
            parts.append(f"{p.name} (" + ("no catch-up logged" if days is None else "today" if days == 0 else
                                          "yesterday" if days == 1 else f"{days} days ago") + ")")
        return "Longest since you caught up: " + ", ".join(parts) + "."
    for pattern in (_BIRTHDAY, _TURNING, _CAUGHT, _LAST, _LIKES, _LIKES_ASK, _NEWS, _NEWS_ASK):
        found = pattern.match(said)
        if not found:
            continue
        person = _person(context, found.group("name"))
        if person is None:
            return None  # someone not in his People: the model's (it can add them)
        if pattern in (_BIRTHDAY, _TURNING):
            return _birthday(person, today, age=pattern is _TURNING)
        if pattern is _CAUGHT:
            return _run(context, "caught_up_with", {"name": person.name})
        if pattern is _LAST:
            days = _since(person.last_contact, today)
            if days is None:
                return (f"I don't have a catch-up with {person.name} logged. Say \"I called {person.name}\" when you "
                        "do, and I'll keep the day.")
            return f"You last caught up with {person.name} " + ("today." if days == 0 else
                                                                 "yesterday." if days == 1 else f"{days} days ago.")
        if pattern is _LIKES:
            return _run(context, "update_person", {"name": person.name, "favorite_thing": found.group("what").strip()})
        if pattern is _LIKES_ASK:
            likes = [ln for ln in person.favorite_things.strip().splitlines() if ln.strip()]
            ideas = [ln for ln in person.gift_ideas.strip().splitlines() if ln.strip()]
            if not likes and not ideas:
                return (f"I don't have anything {person.name} likes yet. Say \"{person.name} likes gardening\" and "
                        "I'll keep it.")
            out = f"{person.name} likes: {'; '.join(likes)}." if likes else ""
            return (out + (f" Gift ideas: {'; '.join(ideas)}." if ideas else "")).strip()
        if pattern is _NEWS:
            return _run(context, "update_person", {"name": person.name, "note": found.group("what").strip()})
        notes = [ln for ln in person.notes.strip().splitlines() if ln.strip()]
        if not notes:
            return f"I don't have any news about {person.name} yet."
        return f"The latest on {person.name}: " + " / ".join(notes[-3:]) + "."
    return None
