"""
core.plan_mentions
====================

A plan said in passing, offered for the calendar (a hundred-and-sixty-seventh mixed sweep, 2026-12-18: all 30 of 30
sentences like "I have a dentist appointment Thursday at 2", "I need to call the plumber tomorrow" and "the library
books are due Friday" went to the model, and nothing was kept unless the model thought to).

What it does: after MIA's reply to a first-person statement that names a day ("tomorrow", "Thursday", "on the 20th",
"December 24", and "at 2" when there's a time), she asks once: "Want me to put “Dentist appointment” on your calendar
for Thursday, December 24 at 2:00 PM? Say “add it”." Only "add it" (or "put it on the calendar") adds it, through the
`event.add` action as the person, so "undo that" takes it back; anything else lets it go, and an offer older than 30
minutes is gone. Propose, you confirm, like core/passing_mentions.py and core/did_it.py.

How: `noticed(text, today)` reads the statement by a few shapes in code (`_SHAPES`: "I have a ... <day>", "I need to
... <day>", "my ... is <day>", "the ... are due <day>", "I'm meeting Sam for coffee at 10", "I'm hosting ... on
<day>", "my mom is coming to visit <day>") and returns the event's title, day and time, or None. Never a question, a
negative, a day it can't read ("next weekend", "next month"), or work and bedtime. `offer_after` asks (never in a
private turn, never when another offer was made this turn, never when the calendar already has it that day);
`answer_offer` runs before the next turn.
"""

from __future__ import annotations

import re
import time
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

OFFER_LIFETIME_SECONDS = 30 * 60

_WEEKDAY = r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
_MONTH = r"(?:january|february|march|april|may|june|july|august|september|october|november|december)"
_DAY = (r"(?P<day>today|tonight|tomorrow|(?:this |next |on )?" + _WEEKDAY + r"|(?:on )?the \d{1,2}(?:st|nd|rd|th)|"
        r"(?:on )?" + _MONTH + r" \d{1,2}(?:st|nd|rd|th)?)")
_TIME = r"(?: (?:at )?(?P<time>\d{1,2}(?::\d{2})?\s*(?:am|pm|a\.m\.|p\.m\.)?|noon))?"
_END = r"\s*[.!]*\s*$"
_WHAT = r"(?P<what>[a-z][a-z' ]{1,40}?)"

# (shape, how its title is made); checked in order, on the words with curly quotes straightened
_SHAPES = (
    (re.compile(r"^i (?:need to|have to|gotta|got to|'ve got to|must) " + _WHAT + r" " + _DAY + _TIME + _END, re.I),
     "{What}"),
    (re.compile(r"^i (?:have|'ve got|have got|got) (?!to )(?:a |an |my |the )?" + _WHAT + r" (?:on )?" + _DAY + _TIME
                + _END, re.I), "{What}"),
    (re.compile(r"^(?:my|the|our) " + _WHAT + r" (?:is|are) due (?:on )?" + _DAY + _END, re.I), "{What} due"),
    (re.compile(r"^(?:my|the|our) " + _WHAT + r" (?:is|are) (?:on )?" + _DAY + _TIME + _END, re.I), "{What}"),
    (re.compile(r"^i'?m meeting (?P<who>[a-z]+|my [a-z]+) for (?P<what>[a-z]+(?: (?!at\b)[a-z]+)?)(?: " + _DAY + r")?"
                + _TIME + _END, re.I), "{What} with {Who}"),
    (re.compile(r"^(?:the|our) " + _WHAT + r" (?:is|are) coming (?:out |over |by )?(?:on )?" + _DAY + _TIME + _END,
                re.I), "{What} coming"),
    (re.compile(r"^i'?m hosting " + _WHAT + r" (?:on )?" + _DAY + _TIME + _END, re.I), "Host {what}"),
    (re.compile(r"^my (?P<who>[a-z]+(?: [a-z]+)?) (?:is|are) coming (?:to visit|over|to stay|home)? ?(?:on )?" + _DAY
                + _END, re.I), "{Who} visiting"),
)
# never these: work, bedtime and the like are every day, not an event to keep
_NOT_EVENT = re.compile(r"^(?:go to |get up for )?(?:work|bed|sleep|school)\b|^(?:to do|nothing|off|time|a lot|so much|"
                        r"too much|things|stuff|it|that|this|lot)\b|\bto do\b|\b(?:don'?t|didn'?t|can'?t|won'?t|never)\b", re.I)
_ADD = re.compile(r"^\s*(?:(?:yes|yeah|yep|sure|ok(?:ay)?|please)[,.!]?\s*)?(?:please\s+)?(?:add it|put it (?:on|in)"
                  r"(?: the| my)? calendar|add it to (?:the|my) calendar)(?:,? please)?[.!\s]*$", re.I)


def _clock(said: Optional[str]) -> Optional[str]:
    """Pure logic. A time as said ("2", "2pm", "10:30", "noon") as 24-hour "HH:MM", or None. An hour said without am
    or pm is the one in waking hours: 1 to 6 is afternoon, 7 to 11 morning, 12 noon."""
    if not said:
        return None
    said = said.lower().replace(".", "").strip()
    if said == "noon":
        return "12:00"
    found = re.fullmatch(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)?", said)
    if not found:
        return None
    hour, minute, half = int(found.group(1)), int(found.group(2) or 0), found.group(3)
    if hour > 12 or minute > 59 or hour == 0 and not half:
        return None
    if half:
        hour = hour % 12 + (12 if half == "pm" else 0)
    elif 1 <= hour <= 6:
        hour += 12
    return f"{hour:02d}:{minute:02d}"


_MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
           "november", "december")


def _day(words: str, today: date) -> Optional[str]:
    """Pure logic. The day the words name, today or after, as YYYY-MM-DD: "today", "tomorrow" and a weekday through
    core/calendar_move.day_of, "next Friday" a week on when today is Friday, "the 22nd" this month or next, "December
    28" this year or next; None for one that doesn't exist."""
    from datetime import timedelta

    from core.calendar_move import day_of

    nth = re.fullmatch(r"(?:(" + "|".join(_MONTHS) + r") )?(?:the )?(\d{1,2})(?:st|nd|rd|th)?", words)
    if nth:
        number = int(nth.group(2))
        for ahead in range(0, 14):  # this month or the next that has the day (or this year's month, or next year's)
            month = (nth.group(1) and _MONTHS.index(nth.group(1)) + 1) or (today.month - 1 + ahead) % 12 + 1
            year = today.year + ((today.month - 1 + ahead) // 12 if not nth.group(1) else ahead)
            try:
                day = date(year, month, number)
            except ValueError:
                continue
            if day >= today:
                return day.isoformat()
        return None
    found = day_of(words.replace("next ", ""), today)
    if found and words.startswith("next ") and found == today.isoformat():
        found = (today + timedelta(days=7)).isoformat()  # "next Friday" on a Friday is a week on
    return found


def _title(pattern: str, found: re.Match) -> str:
    """Pure logic. The event's title from its shape's pattern and what was said, the first letter capitalized."""
    parts = {k: (v or "").strip() for k, v in found.groupdict().items()}
    who = re.sub(r"^my ", "", parts.get("who", ""), flags=re.I)
    what = re.sub(r"^my ", "", parts.get("what", ""), flags=re.I)
    title = pattern.format(What=what, what=what, Who=who[:1].upper() + who[1:])
    return title[:1].upper() + title[1:]


def noticed(text: str, today: Optional[date] = None) -> Optional[dict]:
    """Pure logic. The calendar event a statement names: {title, date (YYYY-MM-DD), time ("HH:MM" or None), day (the
    words said)}, or None (a question, a negative, no day it can read, or every-day things like work)."""
    said = " ".join(str(text or "").replace("’", "'").split())
    if not said or "?" in said:
        return None
    for shape, pattern in _SHAPES:
        found = shape.match(said)
        if not found:
            continue
        what = (found.groupdict().get("what") or "").strip()
        if not what or _NOT_EVENT.search(what) or _NOT_EVENT.search(said):
            return None
        words = (found.groupdict().get("day") or "today").lower()
        words = re.sub(r"^(?:on|this) ", "", words).replace("tonight", "today")
        day = _day(words, today or date.today())
        if not day:
            return None
        return {"title": _title(pattern, found), "date": day, "time": _clock(found.groupdict().get("time")),
                "day": words}
    return None


def _when(found: dict) -> str:
    """Pure logic. The day and time in words for the offer ("Thursday, December 24 at 2:00 PM")."""
    day = date.fromisoformat(found["date"])
    words = f"{day:%A}, {day:%B} {day.day}"
    if found.get("time"):
        hour, minute = (int(x) for x in found["time"].split(":"))
        words += f" at {hour % 12 or 12}:{minute:02d} {'PM' if hour >= 12 else 'AM'}"
    return words


def _on_calendar(context, found: dict) -> bool:
    """Whether the calendar already has an event that day sharing a word of its title (the model may have added it)."""
    calendar = getattr(context, "calendar", None)
    if calendar is None or not hasattr(calendar, "all_events"):
        return False
    wanted = {w for w in re.findall(r"[a-z]{3,}", found["title"].lower())} - {"the", "and", "with", "due"}
    for event in calendar.all_events():
        if str(getattr(event, "date", "")) == found["date"] and wanted & set(re.findall(r"[a-z]{3,}",
                                                                                         str(event.title).lower())):
            return True
    return False


def offer_after(context, conversation, prompt: str) -> Optional[str]:
    """After MIA's reply: one offer to put the plan the words name on the calendar, kept on the conversation for
    "add it". None when it's private, another offer was made this turn, it names no plan, or it's already there."""
    if conversation is None:
        return None
    from core.life_notes import _private

    if _private(conversation) or getattr(conversation, "pending_note", None) \
            or getattr(conversation, "pending_track", None) \
            or getattr(getattr(conversation, "pending_offer", None), "shown", False):
        return None  # one question at a time
    found = noticed(prompt)
    if found is None or _on_calendar(context, found):
        return None
    conversation.pending_plan = {"params": {"title": found["title"], "date": found["date"],
                                            **({"time": found["time"]} if found["time"] else {})},
                                 "at": time.time()}
    return f"Want me to put “{found['title']}” on your calendar for {_when(found)}? Say “add it”."


def answer_offer(context, conversation, prompt: str) -> Optional[str]:
    """Before a turn: "add it" to MIA's calendar offer adds the event (as the person, undoable); anything else, or an
    offer older than 30 minutes, lets it go (None)."""
    pending = getattr(conversation, "pending_plan", None) if conversation is not None else None
    if not pending:
        return None
    conversation.pending_plan = None
    if time.time() - float(pending.get("at") or 0) > OFFER_LIFETIME_SECONDS or not _ADD.match(prompt or ""):
        return None
    from core.did_it import _run

    return f"{_run(context, 'event.add', dict(pending['params']))} (Say “undo that” to take it back.)"
