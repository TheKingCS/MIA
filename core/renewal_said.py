"""
core.renewal_said
===================

A renewal's due date said and asked in his words (the two-hundred-and-twentieth mixed sweep, 2026-12-19: "the truck
registration is due March 15" and "when is the truck registration due?" both went to the model, which keeps
nothing and knows no date of his):

- **Said** (`_SAID`): "the truck registration is due March 15", "my car insurance renews on the 3rd", "the
  inspection expires June 1": an event "Truck registration due" on that day, through the tool add_calendar_event
  (undoable like any change of hers). The day is read by core/plan_mentions (this month's or the next one coming;
  a month and day this year or the next).
- **Asked** (`_ASK`): "when is the truck registration due?", "when does my insurance expire?": the next calendar
  event naming that renewal (and its thing, when said), else where to tell her it.

`answer` gives None for anything else. Only add_calendar_event changes anything.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_KIND = (r"registration|tags?|plates?|insurance|inspection|emissions(?: test)?|license|licence|permit|"
         r"lease|warranty|passport|subscription|membership|domain|policy")
_DAY = (r"(?:the\s+)?\d{1,2}(?:st|nd|rd|th)|(?:january|february|march|april|may|june|july|august|september|"
        r"october|november|december)\s+(?:the\s+)?\d{1,2}(?:st|nd|rd|th)?")
_SAID = re.compile(r"^\s*(?:hey mia,? )?(?:the |my |our )(?P<thing>[a-z][a-z' -]{1,25}? )?(?P<kind>" + _KIND + r")"
                   r" (?:is|are) (?:due|up)(?: for renewal)?(?: on)? (?P<day>" + _DAY + r")"
                   r"|^\s*(?:hey mia,? )?(?:the |my |our )(?P<thing2>[a-z][a-z' -]{1,25}? )?(?P<kind2>" + _KIND + r")"
                   r" (?:expires?|runs out|renews|ends) (?:on )?(?P<day2>" + _DAY + r")\s*[.!]?\s*$", re.I)
_ASK = re.compile(r"^\s*(?:hey mia,? )?when (?:is|are|'s|does|do) (?:the |my |our )(?P<thing>[a-z][a-z' -]{1,25}? )?"
                  r"(?P<kind>" + _KIND + r") (?:due|up|expire|run out|renew|end)(?: for renewal)?\s*[?.!]*\s*$", re.I)


def _title(thing: str, kind: str) -> str:
    """Pure logic. The event's name: "Truck registration due" (the thing first, when said)."""
    words = f"{thing.strip()} {kind.strip().lower()}".strip()
    return words[:1].upper() + words[1:] + " due"


def answer(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """For a renewal's due date said or asked (see the module's opening): the event added, or the day it's on; None
    when his words aren't one of those, the day isn't one there is, or the tools aren't there."""
    said = str(words or "").replace("’", "'").strip()
    today = today or date.today()
    found = _SAID.match(said)
    if found and not said.rstrip().endswith("?"):
        from core import plan_mentions

        thing = (found.group("thing") or found.group("thing2") or "")
        kind = found.group("kind") or found.group("kind2")
        day = plan_mentions._day((found.group("day") or found.group("day2")).lower(), today)
        actions = getattr(context, "assistant_actions", None)
        if day is None or actions is None:
            return None
        try:
            return actions.execute(context, "add_calendar_event", {"title": _title(thing, kind), "date": day})
        except Exception:
            log.exception("Couldn't put the renewal on the calendar")
            return None
    found = _ASK.match(said)
    if found:
        calendar = getattr(context, "calendar", None)
        if calendar is None:
            return None
        kind = found.group("kind").lower().rstrip("s")
        thing = [w for w in re.findall(r"[a-z]+", (found.group("thing") or "").lower()) if len(w) > 2]
        try:
            events = list(calendar.all_events())
        except Exception:  # noqa: BLE001  no calendar then
            return None
        named = sorted((e for e in events if kind in str(e.title).lower()
                        and all(w in str(e.title).lower() for w in thing)
                        and str(getattr(e, "date", "")) >= today.isoformat()), key=lambda e: str(e.date))
        what = f"{(found.group('thing') or '').strip()} {found.group('kind').lower()}".strip()  # in his own words
        if not named:
            return (f"I don't have the {what} on your calendar. Tell me (\"the {what} is due March 15\") and I'll "
                    "put it there.")
        event = named[0]
        day = date.fromisoformat(str(event.date)[:10])
        left = (day - today).days
        return (f"{event.title}: {day:%B} {day.day}, {day.year}"
                + (" (today)." if left == 0 else f" ({left} day{'s' if left != 1 else ''} away)."))
    return None
