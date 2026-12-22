"""
core.calendar_move
====================

"Actually, make it Sunday" (Jarvis brainstorm, round 12; smooth conversation): move a calendar event to another day
or time. Before, the calendar could add and delete but not move, so "make it Sunday" after "remind me to change the
truck oil next Saturday" added a second task (live check through the whole turn, 2026-11-24).

**Which event** (`which`): the one whose title his words name ("move the dentist to Friday"); with no title said,
the one added most recently (core/calendar_manager.py all_events keeps the order added): "it" and "that" are what was
just said. A title that names none of them is said as not on the calendar, never another event moved in its place.
**The day** (`day_of`): a date as YYYY-MM-DD, else a day in his words ("Sunday", "tomorrow", "the day after",
core/weather.days_meant), the next one from today, else a day of the month ("December 30", "Dec 30" through
`full_months`, "the 30th": sweep 229). **The time**: HH:MM when he gives one, else one in his words ("to 2pm",
`_said_time`, sweep 229); else it keeps its own.
Undoable like any calendar change (core/calendar_manager.update_event writes through atomic_write).
**What's on it** (`listing`, for list_calendar_events): the days his words name, repeats counted, else what's coming
up from today, never what's past (live sweep, 2026-11-25: "tomorrow" had listed every event).
**Cancelling** (`cancel_said`, `cancel`, sweep 194): "cancel my dentist appointment", "take the oil change off my
calendar", "I don't need the haircut appointment anymore": the one upcoming event named, on the day said, deleted
through delete_calendar_event with its day; more than one asks which, none says so.
**Renaming** (`_rename_tool`, rename_calendar_event, sweep 230): "rename the haircut to barber": the event named gets
the new title through `event.rename` (core/calendar_actions), its day and time kept.
**Said in words** (`added_said`, `day_said`, `clock_said`, sweep 261; `alarm_set_said`, sweep 266): an event added is "Added "Call the vet" to
your calendar for tomorrow (Monday, Dec 21) at 9 AM.", never "2026-12-21 at 09:00".
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Optional


def which(events: list, title: str):
    """Pure logic. The event a title names (every word of it in the event's); the newest only when no title is said
    ("make it Sunday"); None without any, or when the title names none of them (the nineteenth live sweep: "move the
    oil change to Saturday" had moved the Doctor Appointment, the newest). One event sharing a word is that one, but
    never by a word any event could have (`_GENERIC`: sweep 254, "move my dentist appointment" had moved the Doctor
    Appointment)."""
    words = _title_words(title)
    if words:
        named = [e for e in events if all(w in e.title.lower() for w in words)]
        if named:
            return named[-1]
        some = [e for e in events if any(len(w) > 2 and w not in _GENERIC and w in e.title.lower() for w in words)]
        return some[0] if len(some) == 1 else None  # one event shares a word ("doctor on friday"): that one
    return events[-1] if events else None


# words any event's title could hold: sharing one never names an event
_GENERIC = {"appointment", "appointments", "appt", "meeting", "call", "visit", "checkup", "check", "up", "lesson",
            "class", "party", "dinner", "lunch", "breakfast", "date", "session", "practice", "game", "trip", "day",
            "time", "with", "and"}
_FILLER = {"the", "my", "a", "an", "it", "that", "this", "thing", "event", "on", "at", "for", "to", "in", "next",
           "reminder", "one", "our", "today", "tomorrow", "morning", "afternoon", "evening", "night", "am", "pm",
           "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"}


def _title_words(title: str) -> list:
    """Pure logic. The words of a title that name an event: possessives as their noun ("doctor's" is doctor), and
    never a day, a time or a filler word ("the doctor appointment on friday at 3pm" is doctor, appointment)."""
    out = []
    for w in re.findall(r"[a-z0-9']+", str(title or "").lower()):
        w = re.sub(r"'s$|'$", "", w)
        if w in _FILLER or re.fullmatch(r"\d{1,2}(?::\d{2})?(?:am|pm)?", w):
            continue
        out.append(w)
    return out


_SHORT = {"jan": "january", "feb": "february", "mar": "march", "apr": "april", "jun": "june", "jul": "july",
          "aug": "august", "sep": "september", "sept": "september", "oct": "october", "nov": "november", "dec": "december"}


def full_months(said: str) -> str:
    """Pure logic. A short month before a day spelled out, lower case ("Dec 30" is "december 30", sweep 229)."""
    return re.sub(r"\b(jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec)\.?(?=\s+(?:the\s+)?\d)",
                  lambda m: _SHORT[m.group(1).lower()], str(said or ""), flags=re.I)


def day_of(text: str, today: Optional[date] = None) -> Optional[str]:
    """Pure logic. A day his words give, as YYYY-MM-DD: a weekday, "tomorrow", "the day after" first (the model passed
    "Monday" as 2024-01-01: live check, 2026-11-24), else an ISO date that exists, else a day of the month ("December
    30", "Dec 30", "the 30th": core/plan_mentions, this year's or the next one coming; sweep 229)."""
    from core.weather import days_meant

    days = days_meant(str(text or ""), today or date.today())
    if days:
        return days[0].isoformat()
    found = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", str(text or ""))
    if found:
        return found.group(1) if _real(found.group(1)) else None  # never 2026-02-30 (the Fable review)
    dated = _MONTH_DAY.search(full_months(text))
    if dated:
        from core import plan_mentions

        return plan_mentions._day(dated.group("day").lower(), today or date.today())
    return None


def _real(iso: str) -> bool:
    """Pure logic. Whether a YYYY-MM-DD date is a day that exists."""
    try:
        date.fromisoformat(iso)
        return True
    except ValueError:
        return False


def _line(event, day: Optional[date] = None, today: Optional[date] = None) -> str:
    """Pure logic. One event as a line: its title, the day (the one asked about, for a repeating event), its time,
    in words ("- 'Lunch with Mike' tomorrow (Wednesday, Dec 23) at noon", sweep 305: it had been "on 2026-12-23 at
    12:00"), counted from `today`; a date that can't be read is said as kept."""
    try:
        when = day_said(day or date.fromisoformat(str(event.date)[:10]), today)
    except ValueError:
        when = f"on {event.date}"
    else:
        when = when if when.startswith(("today", "tomorrow", "yesterday")) else f"on {when}"
    return (f"- '{event.title}' {when}" + (f" at {clock_said(event.time)}" if event.time else "")
            + (f" (repeats {event.recurrence})" if event.recurrence else ""))


# "what time is my dentist appointment?", "how many days until my vacation?": one event by its words (sweep 191);
# "when is my haircut?" too (sweep 227); "what time is lunch with Mike" with no "my" (sweep 305)
def _said_line(event, day: date, today: date) -> str:
    """Pure logic. One event said in words (sweep 280: "'Dentist' on 2026-12-24 at 14:00" had been said back): "'Dentist'
    is Thursday, Dec 24 at 2 PM", "'Vet' is today (Wednesday, Dec 2) at 9 AM", with its repeat."""
    return (f"'{event.title}' is {day_said(day, today)}" + (f" at {clock_said(event.time)}" if event.time else "")
            + (f" (repeats {event.recurrence})" if event.recurrence else ""))


_ASKED_FOR = re.compile(r"\b(?:what time is|when(?:'s| is)|how (?:many days|long) (?:is it )?(?:until|till|to|before)) (?:(?:my|our|the) )?"
                        r"(?P<what>[a-z][a-z' ]{2,40}?)\s*[?.!]*\s*$", re.I)


_MONTH_DAY = re.compile(r"\b(?P<day>(?:(?:january|february|march|april|may|june|july|august|september|october|"
                        r"november|december) (?:the )?\d{1,2}(?:st|nd|rd|th)?|the \d{1,2}(?:st|nd|rd|th)))\b", re.I)


def _month_day(words: str, today: date) -> Optional[list]:
    """Pure logic. The one day of the month his words name ("the 30th", "December 30", "January 5th"), today or
    after (core/plan_mentions._day: this month's or the next one that has it), as a one-day list; None for none (sweep
    214: "what's on the 30th?" had gone to the model)."""
    from core.plan_mentions import _day

    found = _MONTH_DAY.search(str(words or ""))
    day = _day(found.group("day").lower(), today) if found else None
    return [date.fromisoformat(day)] if day else None


def listing(events: list, words: str = "", today: Optional[date] = None, now=None) -> str:
    """Pure logic, given his events (the next one, and the next appointment of a kind, with its day in words, sweep
    273). "What's on my calendar tomorrow?" (live sweep, 2026-11-25: every event was
    listed, one from August among them): on the days his words name (core/weather.days_meant: "today", "tomorrow",
    "Friday", "this week", and a day of the month, `_month_day`: "the 30th"), the events on them, repeats counted (core/calendar_manager.occurs_on), or that there's
    nothing then (the span named as he said it, "this week", or its dates: sweep 225) and the next one coming up; with
    no day named, what's coming up from today (never what's past), the
    soonest first.
    "This week", "next week", the weekends and "next Friday" are their own days (`_range`); "when's my next
    appointment?" the soonest one alone, still ahead of `now` (his clock unless given) and never a daily repeat; "when's
    my next dentist appointment?" the soonest whose title names it (sweep 167); a short month is spelled out first
    ("on Dec 30", `full_months`, sweep 229); "what time is my dentist
    appointment?", "when is my haircut?" (sweep 227) or "how many days until my vacation?" the soonest whose title has
    his words, with the days to it (`_ASKED_FOR`, sweep 191). The asked-for one and the next one are said in words,
    "'Dentist' is Thursday, Dec 24 at 2 PM, in 3 days." (`_said_line`, sweep 280); "my" or "the" not needed ("what
    time is lunch with Mike", sweep 305), and each listed event's day and time in words too (`_line`, sweep 305)."""
    from core.calendar_manager import occurs_on
    from core.weather import days_meant

    today = today or date.today()
    if not events:
        return "You have no calendar events."
    words = full_months(words)  # "what's on my calendar on Dec 30" (sweep 229)
    days = _range(str(words or "").lower(), today) or days_meant(str(words or ""), today) or _month_day(words, today)
    if days:
        found = [(d, e) for d in days for e in events if occurs_on(e, d)]
        if found:
            return "On your calendar:\n" + "\n".join(_line(e, d, today) for d, e in found)
        span = re.search(r"\b(?:this|next) (?:week|weekend)\b", str(words or ""), re.I)
        # "this week" said back as the span asked ("Nothing on your calendar for then": sweep 225), else its dates
        named = (days[0].strftime("%A, %B ") + str(days[0].day) if len(days) == 1 else span.group(0).lower() if span
                 else f"{days[0]:%B} {days[0].day} to {days[-1]:%B} {days[-1].day}")
        ahead = _coming(events, days[-1] + timedelta(days=1))
        return f"Nothing on your calendar for {named}." + (f" Next: {ahead[0][1].title}, {day_said(ahead[0][0], today)}."
                                                            if ahead else "")  # the day in words (sweep 273)
    ahead = _coming(events, today)
    kind = re.search(r"\bnext (?P<kind>[a-z]{3,20}) (?:appointment|visit|checkup|check-up)\b", str(words or ""), re.I)
    if kind and kind.group("kind").lower() not in ("big", "real", "one", "important"):
        # "when's my next dentist appointment?" (sweep 167, 2026-12-09): the soonest event whose title says it, never
        # the next of anything
        word = kind.group("kind").lower()
        stem = word[:-1] if word.endswith("s") else word
        named = [(d, e) for d, e in ahead if re.search(rf"\b{re.escape(stem)}", str(e.title or ""), re.I)]
        if not named:
            return f"No {word} appointment on your calendar."
        first_day, first = named[0]
        # "Doctor appointment, Tuesday, Jan 5, 2027 at 10 AM" (sweep 273: it had been "'...' on 2027-01-05 at 10:00")
        at = f" at {clock_said(first.time)}" if getattr(first, "time", "") else ""
        return f"Your next {word} appointment: {first.title}, {day_said(first_day, today)}{at}."
    asked = _ASKED_FOR.search(str(words or ""))
    if asked and not re.search(r"\bnext\b", str(words or ""), re.I):
        # "what time is my dentist appointment?", "how many days until my vacation?" (sweep 191: the whole list came
        # back): the soonest event whose title has his words, with the days to it
        wanted = _title_words(asked.group("what"))
        wanted = [w for w in wanted if w not in ("appointment", "appointments", "meeting", "event")] or wanted
        named = [(d, e) for d, e in ahead if wanted and all(
            re.search(rf"\b{re.escape(w[:-1] if w.endswith('s') and len(w) > 3 else w)}", str(e.title or ""), re.I)
            for w in wanted)]
        if not named:
            return f"I don't see your {asked.group('what').strip()} on your calendar."
        first_day, first = named[0]
        gap = (first_day - today).days
        return _said_line(first, first_day, today) + (f", in {gap} days" if gap > 1 else "") + "."
    if not ahead:
        return "Nothing coming up on your calendar."
    if re.search(r"\bnext (?:appointment|event|meeting|thing)\b", str(words or ""), re.I):
        # "when's my next appointment?" (a life sweep, 2026-12-01): the soonest one alone, never one earlier today
        # or a daily repeat like a wake-up alarm (the review)
        from datetime import datetime

        clock = (now or datetime.now()).strftime("%H:%M")
        real = [(d, e) for d, e in ahead if getattr(e, "recurrence", None) != "daily"
                and not (d == today and getattr(e, "time", "") and str(e.time)[:5] < clock)]
        if not real:
            return "Nothing coming up on your calendar."
        first_day, first = real[0]
        return f"Your next one: {_said_line(first, first_day, today)}."
    return "Coming up on your calendar:\n" + "\n".join(_line(e, d, today) for d, e in ahead[:10])


def clock_said(hhmm: str) -> str:
    """Pure logic. "09:00" as "9 AM", "14:30" as "2:30 PM", "12:00" as "noon"; anything else as given (sweep 261)."""
    found = re.fullmatch(r"(\d{1,2}):(\d{2})(?::\d{2})?", str(hhmm or "").strip())
    if not found:
        return str(hhmm or "")
    hour, minute = int(found.group(1)), int(found.group(2))
    if hour == 12 and minute == 0:
        return "noon"
    if hour == 0 and minute == 0:
        return "midnight"
    half = "AM" if hour < 12 else "PM"
    hour = hour % 12 or 12
    return f"{hour}:{minute:02d} {half}" if minute else f"{hour} {half}"


def alarm_set_said(label: str, hhmm: str) -> str:
    """The reply when an alarm or timer is set (sweep 266: it had been "Alarm 'Timer' set for 23:41" and "Alarm
    'Alarm' set for 06:00"): "Timer set: it goes off at 11:41 PM.", "Alarm set for 6 AM.", or "Alarm “Feed the
    chickens” set for 6 PM."."""
    name = str(label or "").strip()
    at = clock_said(hhmm)
    if name.lower() == "timer":
        return f"Timer set: it goes off at {at}."
    if name.lower() in ("", "alarm"):
        return f"Alarm set for {at}."
    return f"Alarm “{name}” set for {at}."


def day_said(day: date, today: Optional[date] = None) -> str:
    """Pure logic. A day in words: "today (Sunday, Dec 20)", "tomorrow (Monday, Dec 21)", "yesterday (Saturday, Dec
    19)" (sweep 269), "Friday, Dec 25", with the year when it isn't this one (sweep 261)."""
    today = today or date.today()
    named = f"{day:%A, %b} {day.day}" + (f", {day.year}" if day.year != today.year else "")
    gap = (day - today).days
    if gap == -1:
        return f"yesterday ({named})"
    return f"today ({named})" if gap == 0 else f"tomorrow ({named})" if gap == 1 else named


def added_said(event, today: Optional[date] = None) -> str:
    """The reply when an event is put on his calendar (sweep 261: it had been "Calendar event 'Call the vet' added for
    2026-12-21 at 09:00"): "Added "Call the vet" to your calendar for tomorrow (Monday, Dec 21) at 9 AM.", with how
    it repeats. A date that isn't a real day is said as given."""
    try:
        when = day_said(date.fromisoformat(str(event.date)[:10]), today)
    except ValueError:
        when = str(event.date)
    out = f"Added \"{event.title}\" to your calendar for {when}"
    if getattr(event, "time", None):
        out += f" at {clock_said(event.time)}"
    if getattr(event, "recurrence", None):
        out += f", repeating {event.recurrence}"
    return out + "."


def _range(said: str, today: date) -> Optional[list]:
    """Pure logic. The days "this week" (today to Sunday), "next week" (next Monday to Sunday), "this weekend" or
    "next weekend" and "next <weekday>" (the one after the coming one) mean, else None (the seventh review: "next
    week" had meant the 7 days from today, and "next Friday" this Friday)."""
    monday = today - timedelta(days=today.weekday())
    if re.search(r"\bnext week\b", said):
        return [monday + timedelta(days=7 + n) for n in range(7)]
    if re.search(r"\bthis week\b|\bgoing on this week\b", said):
        return [today + timedelta(days=n) for n in range((6 - today.weekday()) + 1)]
    if re.search(r"\bnext weekend\b", said):
        return [monday + timedelta(days=12), monday + timedelta(days=13)]
    found = re.search(r"\bnext (monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", said)
    if found:
        names = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
        return [today + timedelta(days=(names.index(found.group(1)) - today.weekday()) % 7 + 7)]
    return None


def _coming(events: list, start: date, days: int = 366) -> list:
    """Pure logic. (day, event) for each event's next day from `start`, within a year, the soonest first."""
    from core.calendar_manager import occurs_on

    out = []
    for event in events:
        for n in range(days):
            day = start + timedelta(days=n)
            if occurs_on(event, day):
                out.append((day, event))
                break
    return sorted(out, key=lambda x: (x[0], x[1].time or ""))


def event_day(date_str: str) -> Optional[str]:
    """Pure logic. A calendar event's day as YYYY-MM-DD: an ISO date as it is, else the day words give ("Friday at
    2pm", passed as the date: live check, 2026-11-24), else None. For both add_calendar_event handlers. A date that
    doesn't exist (2026-02-30) is None."""
    said = str(date_str or "").strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", said):
        return said if _real(said) else None  # 2026-02-30 is asked again, never stored (the Fable review)
    return day_of(said)


# a week later, said as a span ("next week", "push it back a week"): the event's own day plus seven
_A_WEEK = re.compile(r"\b(?:to |until |till )?next week\b|\b(?:a|one) week (?:later|out)\b|\b(?:back|out|forward|over) "
                     r"(?:by )?(?:a|one) week\b|\bby a week\b", re.I)


def move(context, title: str = "", when: str = "", time: str = "", today: Optional[date] = None) -> str:
    """Moves the event (see the module's opening) and says where it is now; a span of days ("next week") moves it a
    week from its own day when the words say a week (`_A_WEEK`), else asks which day, never its first day; a
    repeating one says its whole series moved, and one stored with a day that doesn't exist asks for a day (the Fable review); a title not on the calendar
    is said as that (`_not_on_it`), nothing moved. A weekday said on that same weekday is next week's, unless it's
    "this Friday" or "today" (sweep 191, as reminders already do). "Back an hour", "up 30 minutes" (`_SHIFT`, sweep
    280) shift its time on the same day; one with no time, or pushed past midnight, asks instead. The new time is
    said in words ("at 3 PM", sweep 291)."""
    calendar = getattr(context, "calendar", None)
    events = calendar.all_events() if calendar is not None else []
    event = which(events, title)
    if event is None and events and _title_words(title):
        return _not_on_it(context, events, str(title).strip(), day_of(when, today))
    if event is None:
        return "There's nothing on your calendar to move yet."
    shift = _SHIFT.search(str(when or ""))
    if shift:  # "push the meeting back an hour" (sweep 280): the same day, its time shifted
        if not re.fullmatch(r"\d{1,2}:\d{2}", str(event.time or "")):
            return f"'{event.title}' has no time to move. Say one, like \"move it to 3pm\"."
        n = shift.group("n").lower()
        amount = 0.5 if n == "half an" else 1 if n in ("a", "an", "one") else {"two": 2, "three": 3}.get(n) or int(n)
        minutes = round(amount * (60 if shift.group("unit").lower().startswith("h") else 1))
        minutes = -minutes if shift.group("dir").lower() in ("forward", "up", "earlier") else minutes
        hour, minute = (int(x) for x in str(event.time).split(":"))
        total = hour * 60 + minute + minutes
        if not 0 <= total < 24 * 60:
            return f"That would move '{event.title}' to another day. Say the day and time, like \"move it to Friday at 9am\"."
        new_time = f"{total // 60:02d}:{total % 60:02d}"
        calendar.update_event(event.event_id, time=new_time)
        return f"Moved '{event.title}' to {clock_said(new_time)}, the same day."
    from core.weather import days_meant

    if len(days_meant(str(when or ""), today or date.today()) or []) > 1:  # a span ("next week"), never its first day
        # (a hundred-and-seventy-ninth mixed sweep, 2026-12-18: "move the farrier to next week" moved it to today)
        if _A_WEEK.search(str(when or "")) and _real(str(event.date)):
            later = date.fromisoformat(str(event.date)) + timedelta(days=7)
            calendar.update_event(event.event_id, date=later.isoformat())
            return f"Moved '{event.title}' a week later, to {later:%A, %B} {later.day}."
        return f"Which day? Say one for '{event.title}', like \"move it to Tuesday\"."
    new_day = day_of(when, today)
    base = today or date.today()
    if new_day == base.isoformat() and re.search(r"\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",
                                                 str(when or ""), re.I) \
            and not re.search(r"\b(?:today|tonight|this (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday))\b",
                              str(when or ""), re.I):
        new_day = (base + timedelta(days=7)).isoformat()  # "move it to Friday" said on a Friday: next Friday (sweep 191)
    new_time = time.strip() if re.fullmatch(r"\d{1,2}:\d{2}", str(time or "").strip()) else None
    if new_day is None and new_time is None:
        return f"To when? Say a day for '{event.title}', like \"move it to Sunday\"."
    fields = {"date": new_day} if new_day else {}
    if new_time:
        fields["time"] = new_time
    if "date" not in fields and not _real(str(event.date)):
        return f"'{event.title}' has no real day yet. Say one, like \"move it to Sunday\"."
    calendar.update_event(event.event_id, **fields)
    moved = date.fromisoformat(fields.get("date", event.date))
    series = (f" It repeats {event.recurrence}, so the whole series now starts then."
              if new_day and getattr(event, "recurrence", "") else "")  # said, never a series moved unsaid
    return (f"Moved '{event.title}' to {moved:%A, %B} {moved.day}" + (f" at {clock_said(new_time)}" if new_time else "") + "."
            + series)  # "at 3 PM", never "at 15:00" (sweep 291)


def _not_on_it(context, events: list, title: str, day: Optional[str] = None) -> str:
    """What he named isn't on his calendar: said, never another event moved in its place; one of his upkeep tasks
    said as that, with how to put it on the calendar on the day he said; else what is on it."""
    try:
        from core.maintenance_said import task_named

        task, asset = task_named(context, title)
    except Exception:  # noqa: BLE001 - said as not on the calendar
        task, asset = None, None
    if task is not None:
        on = f"{date.fromisoformat(day):%A}" if day else "Saturday"
        return (f"The {asset.name}'s {task.title.lower()} is upkeep, not on your calendar, so nothing was moved. Say "
                f"\"remind me to do the {task.title.lower()} {on}\" and I'll put it on your calendar.")
    some = ", ".join(f"'{e.title}'" for e in events[-4:])
    return f"I don't see '{title}' on your calendar, so nothing was moved. On it: {some}."


# the event his words name: "move the farrier to next week", "push my dentist back a week", "move dinner with the
# Smiths to Sunday" (no "the" before it: sweep 206)
_NAMED = re.compile(r"^\s*(?:hey mia,? )?(?:please )?(?:move|push|reschedule|bump) (?:the |my |our )?(?P<title>[a-z][\w' ]{1,30}?)"
                    r"(?:(?: (?:back|out|forward))? (?:to|till|until|by)\b| (?:back|later|forward|up|earlier) (?:by )?"
                    r"(?:an?|one|two|three|\d{1,3}|half an) (?:hours?|minutes?|mins?|week)\b)", re.I)
# "back an hour", "up 30 minutes", "half an hour later" (sweep 280): its time shifted, its day kept
_SHIFT = re.compile(r"\b(?P<dir>back|later|forward|up|earlier) (?:by )?(?P<n>an?|one|two|three|\d{1,3}|half an) "
                    r"(?P<unit>hours?|minutes?|mins?)\b", re.I)


def _tool(context, arguments: dict) -> str:
    """Tool move_calendar_event: `move` with what the model passed and his words; with no title passed, the one his
    words name (`_NAMED`), so a named event not on the calendar is said as that, never the newest moved; a time he
    said with no time passed is read from his words (`_said_time`, sweep 229)."""
    # his words first, so a day he named wins over a date the model made up; the event his words name when no title
    # was passed (a hundred-and-seventy-ninth mixed sweep, 2026-12-18: "move the farrier to next week", routed in code
    # with no title, had moved the newest event, the electric bill)
    title = str(arguments.get("title", "") or "")
    if not title:
        named = _NAMED.match(str(arguments.get("question") or ""))
        title = named.group("title") if named else ""
    return move(context, title,
                " ".join(str(arguments.get(k) or "") for k in ("question", "date")),
                str(arguments.get("time", "") or "") or _said_time(str(arguments.get("question") or "")))


def _said_time(words: str) -> str:
    """Pure logic. The clock time his words move it to, HH:MM ("to 2pm", "at 3:30", "to 10 am"; sweep 229: a time
    alone had gone to the model), or "" for none; an hour with no am or pm from 1 to 6 is the afternoon's."""
    found = re.search(r"\b(?:to|at)\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.)?(?=\s*[?.!]*\s*$|\s+(?:on|instead)\b)",
                      str(words or ""), re.I)
    if not found or (not found.group(2) and not found.group(3) and not re.search(r"\bat\s+\d", words, re.I)):
        return ""  # "move it to 30" isn't a time
    hour, minute = int(found.group(1)), int(found.group(2) or 0)
    half = (found.group(3) or "").lower().replace(".", "")
    if half == "pm" and hour < 12:
        hour += 12
    elif half == "am" and hour == 12:
        hour = 0
    elif not half and 1 <= hour <= 6:
        hour += 12
    return f"{hour:02d}:{minute:02d}" if hour < 24 and minute < 60 else ""


def _rename_tool(context, arguments: dict) -> str:
    """Tool rename_calendar_event: the event his words name (`which`, every word of the title passed) gets the new
    title through `event.rename` (sweep 230); one not on the calendar is said as that, nothing renamed."""
    from core.actions import ACTION_TYPES, ActionError

    calendar = getattr(context, "calendar", None)
    events = calendar.all_events() if calendar is not None else []
    title = str(arguments.get("title") or "").strip()
    event = which(events, title) if title and _title_words(title) else None
    if event is None:
        return f"I don't see '{title}' on your calendar, so nothing was renamed."
    params = {"event_id": event.event_id, "title": str(arguments.get("new_title") or "")}
    try:
        ACTION_TYPES["event.rename"].describe(context, params)
        return ACTION_TYPES["event.rename"].execute(context, params)
    except ActionError as problem:
        return str(problem)


def register_calendar_move_actions(registry) -> None:
    """Registers move_calendar_event and rename_calendar_event."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="move_calendar_event", domain="calendar",
        description="Move an event already on his calendar to another day or time (\"move it to Sunday\", "
                    "\"actually make it Sunday\", \"reschedule the dentist to Friday\"); with no title, the one just "
                    "added. A new event is add_calendar_event.",
        parameters={"type": "object", "properties": {
            "title": {"type": "string", "description": "the event's title, only if he named it"},
            "date": {"type": "string", "description": "the new day, YYYY-MM-DD or as he said it"},
            "time": {"type": "string", "description": "a new time, HH:MM, only if he said one"},
            "question": {"type": "string", "description": "his words"}},
            "required": []},
        handler=_tool,
        trigger_phrases=("move it to", "move that to", "move the", "reschedule", "push it to", "push that to",
                         "actually make it", "make it sunday", "make it saturday", "make it monday",
                         "make it tuesday", "make it wednesday", "make it thursday", "make it friday",
                         "make it tomorrow", "change it to", "change that to"),
    ))
    registry.register(AssistantAction(
        name="rename_calendar_event", domain="calendar",
        description="Rename an event already on his calendar, keeping its day and time (\"rename the haircut to "
                    "barber\").",
        parameters={"type": "object", "properties": {
            "title": {"type": "string", "description": "the event's title now, as he said it"},
            "new_title": {"type": "string", "description": "the new name"}},
            "required": ["title", "new_title"]},
        handler=_rename_tool,
        trigger_phrases=("rename the", "rename my", "change the name of"),
    ))


# "cancel my dentist appointment", "take the oil change off my calendar", "I don't need the haircut appointment
# anymore" (sweep 194: all went to the model)
_CANCEL = re.compile(
    r"^\s*(?:(?:hey\s+)?mia[,:]?\s+)?(?:please\s+)?(?:"
    r"(?:cancel|delete|remove)\s+(?:the\s+|my\s+|our\s+)?(?P<a>[\w' ]+?\b(?:appointment|appt|meeting|event)s?"
    r"(?:\s+with\s+[\w' ]+?)?"
    # a meal, coffee or call with someone (sweep 242: "cancel lunch with Sarah" went to the model)
    r"|(?:breakfast|lunch|dinner|supper|coffee|drinks|call|date)\s+with\s+[\w' ]+?)(?:\s+(?:on|for)\s+(?P<ad>[\w ,-]+?)|\s+(?P<ad2>today|tomorrow))?"
    r"|take\s+(?:the\s+|my\s+|our\s+)(?P<b>[\w' ]+?)\s+off\s+(?:my|the|our)\s+calendar(?:\s+(?:on|for)\s+(?P<bd>[\w ,-]+?))?"
    r"|i\s+(?:don't|do not)\s+need\s+(?:the|my|that|our)\s+(?P<c>[\w' ]+?\b(?:appointment|appt|meeting))"
    r"\s+any\s?more)\s*[.!]?\s*$", re.I)
_GENERIC = {"appointment", "appointments", "appt", "meeting", "meetings", "event", "events", "calendar", "with"}


def cancel_said(said: str, events: list, today: Optional[date] = None):
    """Pure logic. What "cancel my dentist appointment" (or "take the oil change off my calendar", "I don't need the
    haircut appointment anymore") names: None when it isn't one of those, or names nothing but "the appointment"
    with no day; else (what was said, the upcoming events it names). Every naming word ("appointment", "meeting"
    and "with" aside) has to be in the event's title ("cancel lunch with Sarah" names a meal, coffee or call with
    someone, sweep 242), and a day said ("on Friday", "tomorrow's") has to be the
    event's day; past events are never named."""
    from core.calendar_manager import occurs_on

    found = _CANCEL.match(str(said or "").replace("’", "'"))
    if not found:
        return None
    what = (found.group("a") or found.group("b") or found.group("c") or "").strip()
    day_words = " ".join(filter(None, (found.group("ad"), found.group("ad2"), found.group("bd"), what)))
    today = today or date.today()
    day = day_of(day_words, today)
    words = [w for w in _title_words(what) if w not in _GENERIC]
    if not words and not day:
        return None
    named = []
    for event in events:
        try:
            first = date.fromisoformat(event.date)
        except (TypeError, ValueError):
            continue
        if day:
            if not occurs_on(event, date.fromisoformat(day)):
                continue
        elif first < today and not event.recurrence:
            continue
        if all(w in event.title.lower() for w in words):
            named.append(event)
    return what, named, day


def cancel(context, said: str, today: Optional[date] = None):
    """"Cancel my dentist appointment" in code: the one upcoming event it names is deleted through
    delete_calendar_event (undoable), with its day so a same-named one on another day stays; more than one asks
    which; none says so, with the day when one was said ("tomorrow's appointment" is "nothing on your calendar on
    Saturday, December 19"). None when the words aren't a cancel (`cancel_said`)."""
    calendar = getattr(context, "calendar", None)
    if calendar is None:
        return None
    read = cancel_said(said, calendar.all_events(), today)
    if read is None:
        return None
    what, named, day = read
    if not named:
        when = (f" on {date.fromisoformat(day).strftime('%A, %B %d').replace(' 0', ' ')}" if day else "")
        what = re.sub(r"\b(?:today|tomorrow|\w+day)'s\s+", "", what, flags=re.I)
        if not [w for w in _title_words(what) if w not in _GENERIC]:
            return f"There's nothing on your calendar{when}, so there's nothing to cancel."
        return f"I don't see your {what} on your calendar{when}, so there's nothing to cancel."
    if len(named) > 1:
        return ("More than one thing on your calendar fits that: "
                + ", ".join(f"'{e.title}' on {date.fromisoformat(day or e.date).strftime('%A, %B %d').replace(' 0', ' ')}" for e in named[:5])
                + ". Say which one to cancel.")
    event = named[0]
    return context.assistant_actions.execute(context, "delete_calendar_event",
                                             {"title": event.title, "date": day or event.date})
