"""
core.day_line
=============

Your day in one sentence (Zac, 2026-12-30, from the video he shared as MIA's look and feel): "call Mike at 6:30, gym
at 8, send proposal" typed on Home becomes three things, each shown as it's typed and kept with one yes and one undo.

- `read(text, now, flip)`: pure. The things in the line, each {title, date, time, guessed, repeats, minutes, kind,
  chips}. A time said with no am or pm is a guess (`guessed`), marked with a "?" on its chip; `flip` holds the numbers
  of the ones he tapped to change.
- `day.add` (the action) keeps them: something with a day, a time or a repeat goes on the calendar; a loose job is a
  mission (DEC-0300). One action, so one undo takes the whole line back.
- `event.done` checks an event off for a day (or puts it back), kept on the event itself (`done_on`).
- `board(context, now)`: Home's Today card, habits (events that repeat daily, with their run of days), water and the
  days ahead, read from their own stores every time.

The model is never asked: the reading is the same rules as he types and when it's kept, so what he saw is what he gets.
"""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from typing import Iterable, Optional

from core.actions import ACTION_TYPES, ActionError, ActionType, _need
from core.logger import get_logger

log = get_logger(__name__)

MAX_THINGS = 12
MAX_LENGTH = 600
WATER_GOAL_OZ = 64  # eight glasses, a common rule of thumb; not advice about him
RIBBON_DAYS = 14

_WEEKDAY = r"(?:mon|tues|wednes|thurs|fri|satur|sun)day"
_MONTH = (r"(?:january|february|march|april|may|june|july|august|september|october|november|december|"
          r"jan|feb|mar|apr|jun|jul|aug|sept|sep|oct|nov|dec)")
_SHORT_MONTHS = {"jan": "january", "feb": "february", "mar": "march", "apr": "april", "jun": "june", "jul": "july",
                 "aug": "august", "sept": "september", "sep": "september", "oct": "october", "nov": "november",
                 "dec": "december"}
_TIME = re.compile(r"(?:\b(?:at|by|around)\s+|@\s*)(?P<h>\d{1,2})(?::(?P<m>[0-5]\d))?\s*(?P<ap>[ap]\.?m\b\.?)?(?![\d:/])"
                   r"|\b(?P<h2>\d{1,2})(?::(?P<m2>[0-5]\d))?\s*(?P<ap2>[ap]\.?m\b\.?)"
                   r"|\b(?P<h3>\d{1,2}):(?P<m3>[0-5]\d)\b"
                   r"|\b(?:at\s+)?(?P<word>noon|midnight)\b", re.I)
_DAY = re.compile(
    rf"\b(?:on\s+)?(?P<day>today|tonight|tomorrow|(?:next\s+|this\s+)?{_WEEKDAY}|"
    rf"{_MONTH}\.?\s+\d{{1,2}}(?:st|nd|rd|th)?\b|in\s+(?:\d+|a|two|three)\s+(?:days?|weeks?)|next week)\b", re.I)
_PART = re.compile(r"\b(?:this\s+|in the\s+)(?P<part>morning|afternoon|evening)\b", re.I)
_DAILY = re.compile(r"\b(?:every ?day|daily|each day|every (?P<part>morning|afternoon|evening|night))\b", re.I)
_WEEKLY = re.compile(rf"\b(?:every|each)\s+(?P<day>{_WEEKDAY})\b", re.I)
_LENGTH = re.compile(r"\bfor\s+(?P<n>\d{1,3})\s*(?P<unit>minutes?|mins?|hours?|hrs?)\b", re.I)
_AHEAD = re.compile(rf"^\s*(?P<day>today|tonight|tomorrow|(?:next\s+|this\s+)?{_WEEKDAY})\s*:\s*", re.I)


def split(text: str) -> list[str]:
    """Pure logic. The line's separate things: at commas, semicolons, new lines and "then"; at "and" only after
    something that already has its time or day ("call Mike at 6 and gym at 8"), so "buy milk and eggs" stays one."""
    out: list[str] = []
    for part in re.split(r"[,;\n]+|\b(?:and\s+)?then\b", text or "", flags=re.I):
        pieces = re.split(r"\s+and\s+", part, flags=re.I)
        held = pieces[0]
        for piece in pieces[1:]:
            if (_TIME.search(held) or _DAY.search(held)) and re.search(r"[a-z]", piece, re.I):
                out.append(held)
                held = piece
            else:
                held = f"{held} and {piece}"
        out.append(held)
    return [re.sub(r"^\s*and\s+", "", p, flags=re.I).strip(" .") for p in out if p.strip(" .")][:MAX_THINGS]


def _day_meant(words: str, today: date) -> Optional[date]:
    """Pure logic. The day a found phrase means, by the clock's own reader (core/clock.parse_day)."""
    from core.clock import parse_day

    phrase = " ".join(words.lower().replace(".", "").split())
    first, _, rest = phrase.partition(" ")
    phrase = f"{_SHORT_MONTHS.get(first, first)} {rest}".strip()
    phrase = re.sub(r"^in a ", "in 1 ", phrase)
    return parse_day(phrase, today)


def _clock(found, part: str) -> tuple[Optional[int], int, bool]:
    """Pure logic. (hour, minute, guessed) from a time match; hour None when it isn't a time. With no am or pm, the
    part of the day settles it, else 1 to 6 is the afternoon, 7 to 11 the morning, 12 noon, and it's a guess."""
    if found.group("word"):
        return (12 if found.group("word").lower() == "noon" else 0), 0, False
    hour = int(found.group("h") or found.group("h2") or found.group("h3"))
    minute = int(found.group("m") or found.group("m2") or found.group("m3") or 0)
    half = (found.group("ap") or found.group("ap2") or "").lower()
    if half:
        if not 1 <= hour <= 12:
            return None, 0, False
        return hour % 12 + (12 if half.startswith("p") else 0), minute, False
    if hour > 23:
        return None, 0, False
    if hour > 12 or hour == 0:
        return hour, minute, False  # 24-hour, as written
    if part in ("afternoon", "evening", "night"):
        return hour % 12 + 12, minute, False
    if part == "morning":
        return hour % 12, minute, False
    return (hour + 12 if hour <= 6 else hour), minute, True


def clock_text(hhmm: str) -> str:
    """Pure logic. "18:30" as "6:30 PM"."""
    hour, minute = (int(x) for x in hhmm.split(":"))
    return f"{hour % 12 or 12}:{minute:02d} {'PM' if hour >= 12 else 'AM'}"


def _read_one(words: str, now: datetime, flipped: bool, lead: Optional[date]) -> Optional[dict]:
    """Pure logic. One thing: its day, time, repeat and length taken out of the words, and what's left as its title.
    None when nothing is left to call it."""
    today, rest, repeats, day, part = now.date(), words, "", lead, ""

    def take(match) -> None:
        """Takes a matched phrase out of the title."""
        nonlocal rest
        rest = f"{rest[:match.start()]} {rest[match.end():]}"

    found = _WEEKLY.search(rest)
    if found:
        repeats, day = "weekly", _day_meant(found.group("day"), today - timedelta(days=1))  # today's own weekday counts
        take(found)
    found = None if repeats else _DAILY.search(rest)
    if found:
        repeats, day, part = "daily", today, (found.group("part") or "").lower()
        take(found)
    found = _PART.search(rest)
    if found:
        part = found.group("part").lower()
        day = day or today
        take(found)
    minutes = 0
    found = _LENGTH.search(rest)
    if found:
        minutes = int(found.group("n")) * (60 if found.group("unit").lower().startswith("h") else 1)
        take(found)
    found = None if repeats else _DAY.search(rest)
    if found:
        meant = _day_meant("today" if found.group("day").lower() == "tonight" else found.group("day"), today)
        if meant is not None:
            day = meant
            part = "night" if found.group("day").lower() == "tonight" else part
            take(found)
    time, guessed = "", False
    found = _TIME.search(rest)
    if found:
        hour, minute, guessed = _clock(found, part)
        if hour is not None:
            take(found)
            if guessed and day in (None, today) and hour < 12 and (hour, minute) <= (now.hour, now.minute):
                hour += 12  # "gym at 8", said in the evening: 8 AM has gone by
            if guessed and flipped:
                hour = (hour + 12) % 24
            time = f"{hour:02d}:{minute:02d}"
            if day is None:  # no day said: the next time the clock says it
                day = today if (hour, minute) > (now.hour, now.minute) else today + timedelta(days=1)
    title = " ".join(rest.split()).strip(" -:.")
    title = re.sub(r"^(?:i (?:need|have|want) to|remind me to|remember to)\s+", "", title, flags=re.I)
    title = re.sub(r"\s+(?:at|on|by|for|around)$", "", title, flags=re.I).strip()
    if not re.search(r"[^\W_]", title):
        return None
    title = title[:1].upper() + title[1:]
    kind = "event" if day is not None else "mission"
    from core.calendar_view import day_label

    chips = [{"daily": "Every Day", "weekly": f"Every {day:%A}" if day else ""}.get(repeats)
             or (day_label(day, today) if day else "Mission")]
    if time:
        chips.append(clock_text(time) + ("?" if guessed else ""))
    if minutes:
        chips.append(f"{minutes} min")
    return {"title": title[:120], "date": day.isoformat() if day else "", "time": time, "guessed": guessed,
            "repeats": repeats, "minutes": minutes, "kind": kind, "chips": chips}


def read(text: str, now: Optional[datetime] = None, flip: Iterable[int] = ()) -> list[dict]:
    """Pure logic. Every thing in the line (see the module's opening), each with its number `n`. A day said ahead of a
    colon ("tomorrow: dentist at 2, gym at 8") is the day for all of them."""
    now = now or datetime.now()
    text = str(text or "")[:MAX_LENGTH].replace("’", "'")
    lead, flipped = None, set(flip)
    ahead = _AHEAD.match(text)
    if ahead:
        lead = _day_meant(ahead.group("day").lower().replace("tonight", "today"), now.date())
        text = text[ahead.end():]
    out = []
    for n, words in enumerate(split(text)):
        one = _read_one(words, now, n in flipped, lead)
        if one:
            out.append({"n": n, **one})
    return out


# ---------------------------------------------------------------- the actions


def _flips(params) -> list[int]:
    """The tapped times' numbers, from a list or "0,2"."""
    raw = params.get("flip")
    return [int(x) for x in (raw if isinstance(raw, list) else re.findall(r"\d+", str(raw or "")))
            if str(x).isdigit()]


def _things(params) -> list[dict]:
    """What the action's line says; ActionError when nothing in it can be kept. The moment he sent it (`said_at`) comes
    from the page's own reading, so a yes a minute later keeps what he saw."""
    try:
        now = datetime.fromisoformat(str(params.get("said_at") or ""))
    except ValueError:
        now = datetime.now()
    found = read(str(params.get("text") or ""), now, _flips(params))
    if not found:
        raise ActionError("What's in your day? Try \"call Mike at 6:30, gym at 8\".")
    return found


def _describe_add(context, params) -> str:
    """The sentence the approval card shows for `day.add` (Propose): each thing with its day and time."""
    said = [t["title"] + " (" + ", ".join(c.rstrip("?") for c in t["chips"]) + ")" for t in _things(params)]
    return "Add " + "; ".join(said)


def _add(context, params) -> str:
    """Does `day.add`: dated things onto the calendar, loose jobs as missions (DEC-0300), and says how many."""
    from core import person_settings

    things = _things(params)
    if any(t["kind"] == "event" for t in things):
        _need(context, "calendar")
    if any(t["kind"] == "mission" for t in things):
        _need(context, "missions")
    who = person_settings.person_id(context)
    for t in things:
        if t["kind"] == "event":
            context.calendar.add_event(t["title"], t["date"], time=t["time"] or None, recurrence=t["repeats"] or None,
                                       minutes=t["minutes"])
        else:
            context.missions.add_mission(t["title"], profile_id=who)
    return f"Added {t['title']}." if len(things) == 1 else f"Added {len(things)} things."


def _done_event(context, params):
    """(the event, the day) that `event.done` names; ActionError when it's gone or doesn't fall on that day."""
    from core.calendar_manager import occurs_on

    event = _need(context, "calendar").get_event(str(params.get("event_id") or ""))
    if event is None:
        raise ActionError("That event isn't on the calendar any more.")
    try:
        day = date.fromisoformat(str(params.get("date") or "") or date.today().isoformat())
    except ValueError:
        raise ActionError("Which day was that?") from None
    if not occurs_on(event, day):
        raise ActionError(f"{event.title} isn't on that day.")
    return event, day


def _undone(params) -> bool:
    """Whether the action puts an event back to not done."""
    return str(params.get("done", "true")).strip().lower() in ("false", "no", "0")


def _describe_done(context, params) -> str:
    """The sentence the approval card shows for `event.done` (Propose)."""
    event, _day = _done_event(context, params)
    return f"{event.title}: " + ("not done yet" if _undone(params) else "done")


def _done(context, params) -> str:
    """Does `event.done`, and says it."""
    event, day = _done_event(context, params)
    context.calendar.mark_done(event.event_id, day.isoformat(), not _undone(params))
    return f"{event.title}: " + ("back on the list." if _undone(params) else "done.")


for _a in (
    ActionType("day.add", "Add To My Day", {"text": "the day in his words: call Mike at 6:30, gym at 8",
                                            "flip": "optional: numbers of the guessed times to swap am and pm",
                                            "said_at": "optional: when it was said"}, _describe_add, _add),
    ActionType("event.done", "Done", {"event_id": "the event", "date": "YYYY-MM-DD, today by default",
                                      "done": "false to put it back"}, _describe_done, _done),
):
    ACTION_TYPES[_a.kind] = _a


# ---------------------------------------------------------------- Home's board


def streak(done_on: Iterable[str], today: date) -> int:
    """Pure logic. The days in a row done, up to today (or yesterday, while today isn't done yet)."""
    done = set(done_on)
    day = today if today.isoformat() in done else today - timedelta(days=1)
    run = 0
    while day.isoformat() in done:
        run, day = run + 1, day - timedelta(days=1)
    return run


def _todays(context, today: date) -> list[dict]:
    """Today's own list: the events on it (the daily ones are habits) and the missions added today, each with its tick
    and whether it's done."""
    from core import person_settings
    from core.calendar_manager import occurs_on

    iso, out = today.isoformat(), []
    calendar = getattr(context, "calendar", None)
    for e in calendar.all_events() if calendar is not None else []:
        if e.recurrence == "daily" or not occurs_on(e, today):
            continue
        done = iso in e.done_on
        out.append({"id": e.event_id, "title": e.title, "time": e.time or "", "done": done, "page": "calendar.html",
                    "clock": clock_text(e.time) if re.fullmatch(r"\d{2}:\d{2}", e.time or "") else "",
                    "action": {"kind": "event.done", "label": "Not Done" if done else "Done",
                               "params": {"event_id": e.event_id, "date": iso, "done": "false" if done else "true"}}})
    missions, who = getattr(context, "missions", None), person_settings.person_id(context)
    for m in missions.all_missions() if missions is not None else []:
        if m.assigned_by != "user" or m.recurring_template_id or m.objectives or m.profile_id != who \
                or not str(m.created_at).startswith(iso) or m.status not in ("active", "completed"):
            continue
        done, plain = m.status == "completed", not (m.reward_xp or m.reward_credits or m.skill_rewards)
        kind = "mission.reopen" if done else "mission.complete"
        out.append({"id": m.mission_id, "title": m.name, "time": "", "clock": "", "done": done, "page": "missions.html",
                    "plain": plain,  # no rewards to show first: one press checks it off
                    "action": {"kind": kind, "label": "Not Done" if done else "Done",
                               "params": {"mission_id": m.mission_id}}})
    return sorted(out, key=lambda i: (i["time"] or "99", i["title"].lower()))


def _habits(context, today: date) -> list[dict]:
    """His habits: calendar events that repeat daily, each with today's tick and its run of days."""
    iso, calendar = today.isoformat(), getattr(context, "calendar", None)
    out = []
    for e in calendar.all_events() if calendar is not None else []:
        if e.recurrence != "daily" or e.date > iso:
            continue
        done, run = iso in e.done_on, streak(e.done_on, today)
        out.append({"id": e.event_id, "title": e.title, "done": done, "days": run,
                    "action": {"kind": "event.done", "label": "Not Done" if done else "Done",
                               "params": {"event_id": e.event_id, "date": iso, "done": "false" if done else "true"}}})
    return out


def _water(context, today: date) -> Optional[dict]:
    """The day's water against WATER_GOAL_OZ, with the amounts to add; None without a health record."""
    health = getattr(context, "health", None)
    if health is None:
        return None
    oz = health.water_on(today.isoformat())
    return {"oz": oz, "goal": WATER_GOAL_OZ, "left": max(0, round(WATER_GOAL_OZ - oz, 1)),
            "adds": [{"label": f"+{n}", "kind": "water.log", "params": {"amount": n, "unit": "oz"}} for n in (8, 16, 24)]}


def _ribbon(context, today: date) -> list[dict]:
    """The days ahead, each with how many things fall on it (every dated thing in MIA: core/calendar_view.py)."""
    from core.calendar_view import calendar_items

    end = today + timedelta(days=RIBBON_DAYS - 1)
    counts: dict[str, int] = {}
    for i in calendar_items(context, today, end, today):
        if i.get("repeats") == "daily":
            continue  # a habit is on every day: counted, no day would look any fuller than another
        counts[i["date"]] = counts.get(i["date"], 0) + 1
    days = [today + timedelta(days=n) for n in range(RIBBON_DAYS)]
    return [{"date": d.isoformat(), "label": "Today" if d == today else f"{d:%a}", "day": d.day,
             "month": f"{d:%b}" if d.day == 1 else "", "count": counts.get(d.isoformat(), 0)} for d in days]


def _focus(context, today: date) -> dict:
    """The focus timer for Home's card (core/focus_timer.focus_page)."""
    from core.focus_timer import focus_page

    return focus_page(context)


def _due_rows(due: list) -> list[dict]:
    """Pure logic. What else needs him today (Home's focus: bills, upkeep, tasks) as board rows; the calendar's own are
    left out (they're on the card already), and so is anything with nothing to tick."""
    return [{"id": d.get("record_id") or d.get("title"), "title": d.get("title", ""), "detail": d.get("detail", ""),
             "time": "", "clock": "", "done": False, "late": d.get("when") == "overdue", "page": d.get("page"),
             "action": d["action"]} for d in due if d.get("action") and d.get("module_id") != "calendar"]


def board(context, now: Optional[datetime] = None, due: Iterable[dict] = ()) -> dict:
    """Home's board: {today, habits, water, days, focus, now}, with what's `due` (Home's focus) on Today after his own; a part that fails is logged and left empty, never the page."""
    now = now or datetime.now()
    today = now.date()
    out: dict = {"now": {"time": f"{now:%H:%M}", "clock": clock_text(f"{now:%H:%M}")}}
    for name, empty, gather in (("today", [], _todays), ("habits", [], _habits), ("water", None, _water),
                                ("days", [], _ribbon), ("focus", None, _focus)):
        try:
            out[name] = gather(context, today)
        except Exception:  # one store failing never empties Home
            log.exception("Home's board: %s failed", name)
            out[name] = empty
    out["today"] += _due_rows(list(due))
    return out


# ---------------------------------------------------------------- by voice


def _tool_add(context, arguments: dict) -> str:
    """Tool add_to_day: the same reading and keeping as Home's line."""
    from core.actions import run_as_tool

    return run_as_tool(context, "day.add", {"text": str(arguments.get("text") or "")})


def _tool_done(context, arguments: dict) -> str:
    """Tool mark_event_done: checks off the event he names, on today's calendar only (never a different one)."""
    from core.actions import run_as_tool
    from core.calendar_manager import occurs_on
    from core.calendar_move import _title_words

    title, today = str(arguments.get("title") or ""), date.today()
    words = _title_words(title)
    calendar = getattr(context, "calendar", None)
    here = [e for e in (calendar.all_events() if calendar is not None else []) if occurs_on(e, today)]
    named = [e for e in here if words and all(w in e.title.lower() for w in words)]
    if len(named) != 1:
        return (f"Which one: {', '.join(e.title for e in named)}?" if named
                else f"I don't see '{title}' on today's calendar, so nothing was checked off.")
    return run_as_tool(context, "event.done", {"event_id": named[0].event_id, "date": today.isoformat()})


def register_day_line_actions(registry) -> None:
    """Registers add_to_day and mark_event_done (DEC-0125: whatever Home's line and ticks do, voice does)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="add_to_day", domain="calendar",
        description="Adds several things to his day at once from one sentence, each with its own day and time (\"add to "
                    "my day: call Mike at 6:30, gym at 8, send proposal\"). One event alone is add_calendar_event.",
        parameters={"type": "object", "properties": {"text": {"type": "string", "description": "his list, in his words"}},
                    "required": ["text"]},
        handler=_tool_add, trigger_phrases=("add to my day", "plan my day", "my day is", "put these on my day")))
    registry.register(AssistantAction(
        name="mark_event_done", domain="calendar",
        description="Checks off something on today's calendar, or a daily habit, as done (\"mark the gym done\").",
        parameters={"type": "object", "properties": {"title": {"type": "string", "description": "what he named"}},
                    "required": ["title"]},
        handler=_tool_done, trigger_phrases=("check off on my calendar", "off my day", "habit done", "on my calendar done")))
