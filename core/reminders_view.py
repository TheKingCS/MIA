"""
core.reminders_view
=====================

His reminders and the small everyday turns around them, in code (the live sweep, 2026-11-26):

- `listing`: "what reminders do I have?" (it had named only the wake-up alarm): the calendar's reminders still to
  come, the repeating ones with how often, and his alarms;
- `cancel`: "cancel the oil reminder" (it had said "it's not a reminder for the truck's oil change"): the one whose
  title holds every word he said, by its id, through the action contract (event.delete / alarm.delete: recorded and
  undoable); two that fit are asked about with their days; none, and the model has it;
  "turn off all reminders" lists them and asks which, never deleting them all on one sentence; one titled exactly
  his words wins over others that hold them too;
- `cancel_event`: "cancel the dentist appointment": careful, because it deletes: outright only when he named its kind
  or its whole title, it doesn't repeat and a day said is its day; else a question first;
- `greeting`: "good morning" (it had said "I didn't get an answer together for that one"): back in kind, with the
  morning briefing's day when it's morning (core/morning_briefing.briefing);
- `yesterday`: "what did I do yesterday?" (it had said nothing's kept): yesterday's wins in a few words
  (core/life_events.WINS, as the evening wrap counts them), never something taken back since; `week` the same for
  "what did I get done this week?" or "last week" (sweep 165), `today` for "what did I get done today?" (sweep 167),
  `past_weekday` for "what did I do last Saturday?" (sweep 229);
- `last_done` ("when did I last change the oil?", from his maintenance record) and `in_a_while` ("remind me in 2
  hours to ...", the clock worked out in code), from the full sweep of 2026-11-26; and `at_time` ("remind me to feed
  the chickens at 6pm", a time with no day: an alarm at the next time that hour comes, a sweep of 2026-12-03); a
  timer's time left and cancelling it (`timer_left`, `cancel_timer`: his alarms named "Timer" or for a thing, still to
  go off today);
- the automation asks she mustn't claim (the automation sweep, 2026-11-26): `stop_reminding` stops only one that's
  there, `TRACK_SPENDING` and `MORNING_ROUTINE` say what she does, `when_paid` his next payday (she can't see pay
  arrive), and `bill_reminder` rent or a bill as a bill.
"""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

AHEAD_DAYS = 60
SHOWN = 8


def _events(context, today: date) -> list:
    """The calendar's reminders still to come: repeating ones, and one-offs from today on (within AHEAD_DAYS)."""
    calendar = getattr(context, "calendar", None)
    if calendar is None:
        return []
    end = (today + timedelta(days=AHEAD_DAYS)).isoformat()
    return [e for e in calendar.all_events() if e.recurrence or today.isoformat() <= (e.date or "") <= end]


def _alarms(context) -> list:
    """His alarms that are on."""
    alarms = getattr(context, "alarms", None)
    try:
        return [a for a in alarms.all_alarms() if a.enabled] if alarms is not None else []
    except Exception:  # noqa: BLE001
        return []


def _when(event, today: date) -> str:
    """Pure logic. "every week", "every two weeks", "tomorrow at 9 AM", "on Dec 3". Times in words ("at 3:52 PM", "at noon": calendar_move.clock_said, sweep 291)."""
    if event.recurrence:
        return {"daily": "every day", "weekly": "every week", "biweekly": "every two weeks", "monthly": "every month",
                "yearly": "every year"}.get(event.recurrence, f"every {event.recurrence}")
    day = date.fromisoformat(event.date[:10])
    said = "today" if day == today else "tomorrow" if day == today + timedelta(days=1) else f"on {day:%b} {day.day}"
    from core.calendar_move import clock_said

    return said + (f" at {clock_said(event.time)}" if event.time else "")  # "at noon", never "at 12:00" (sweep 291)


def listing(context, today: Optional[date] = None) -> str:
    """For "what reminders do I have?": his calendar reminders, then his alarms on (one with no name of its own said
    as "an alarm at 5:30 AM", one already ending in "alarm" never said twice, a timer as "the timer for 11:41 PM";
    times in words, sweep 266)."""
    today = today or date.today()
    events = sorted(_events(context, today), key=lambda e: (not e.recurrence, e.date or ""))
    alarms = _alarms(context)
    if not events and not alarms:
        return "You don't have any reminders. Say one, like \"remind me every Friday to check the oil\"."
    parts = [f"{e.title} ({_when(e, today)})" for e in events[:SHOWN]]
    # an alarm called "Alarm" (or nothing) is "an alarm at 05:30", never "the Alarm alarm" (sweep 225)
    from core.calendar_move import clock_said

    parts += [f"an alarm at {clock_said(a.time)}" if str(a.label or "").strip().lower() in ("", "alarm") else
              f"the timer for {clock_said(a.time)}" if str(a.label).strip().lower() == "timer" else
              f"the {a.label} at {clock_said(a.time)}" if str(a.label).lower().endswith("alarm") else
              f"the {a.label} alarm at {clock_said(a.time)}" for a in alarms[:SHOWN]]
    more = len(events) + len(alarms) - len(parts)
    return "Your reminders: " + "; ".join(parts) + (f"; and {more} more" if more > 0 else "") + "."


def _words(text: str) -> set:
    """Pure logic. A title's or a request's words, small ones left out."""
    return {w for w in re.findall(r"[a-z]+", (text or "").lower()) if len(w) > 2} - {
        "the", "my", "reminder", "reminders", "alarm", "cancel", "delete", "remove", "stop", "turn", "off", "that",
        "about", "for", "to", "please", "mia"}


_WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def _says_back(title: str) -> bool:
    """Pure logic. Whether "cancel the <title>" said back would reach this title whole: plain words only, no
    weekday or kind word at its end, nothing her routes keep for other things."""
    return bool(re.fullmatch(r"[A-Za-z0-9' -]{2,40}", title or "")) and not re.search(
        r"\b(?:appointment|appt|event|meeting|visit|today|tomorrow|" + "|".join(_WEEKDAYS) + r")\s*$", title, re.I) and \
        not re.search(r"\b(?:reminders?|alarms?|subscriptions?|orders?|plans?|projects?|reports?|all|every|everything)\b",
                      title, re.I)


def cancel_event(context, words: str, kind_said: bool, day: str = "", today: Optional[date] = None,
                 kind: str = "") -> Optional[str]:
    """For "cancel the dentist appointment" (the calendar conversation check, 2026-11-26), careful because it deletes:
    the calendar events whose titles hold every word (the one titled exactly that first); none, None (the model's);
    several, which one. One event is cancelled outright, by its id, only when his words are its whole title (with the
    kind word he said, `kind`: "the dentist appointment" for "Dentist appointment", or "Dentist"; or with only kind
    words left over, `_KIND_WORDS`: "the dentist" for "Dentist appointment", sweep 305), it doesn't
    repeat, and a day he said is the day it falls on (the
    Fable review: "remove the oil change" or "cancel the gym on Friday" had deleted an event or a whole series);
    otherwise she asks, saying the words that do it."""
    today = today or date.today()
    want = _words(words)
    if not want or re.search(r"\b(?:all|every|everything)\b", words or "", re.I):
        return None
    hits = [e for e in _events(context, today) if want <= _words(e.title)]
    exact = [e for e in hits if _words(e.title) == want]
    hits = exact if len(exact) == 1 else hits
    if not hits:
        return None
    if len(hits) > 1:
        return "Which one? " + "; ".join(f"{e.title} ({_when(e, today)})" for e in hits[:6]) + "."
    event = hits[0]
    when = _when(event, today)
    if event.recurrence:
        return (f"{event.title} repeats ({when}): cancelling it would remove the whole series. Remove it on the "
                "Calendar page if that's what you want.")
    if day:
        on = date.fromisoformat(event.date[:10])
        said_day = day.lower()
        fits = (said_day == "today" and on == today) or (said_day == "tomorrow" and on == today + timedelta(days=1)) \
            or (said_day in _WEEKDAYS and on.weekday() == _WEEKDAYS.index(said_day))
        if not fits:
            return f"I don't have {event.title} on {day}: it's {when}. Say which, and I'll cancel the right one."
    title_words = _words(event.title)
    exact = title_words == want or (kind_said and title_words == want | _words(kind)) \
        or (want < title_words and title_words - want <= _KIND_WORDS)  # "cancel the dentist" is the Dentist
    # appointment (sweep 305: only kind words are left over, never "Team lunch" for "team meeting")
    if not exact:  # "cancel the team meeting" is never "Team lunch" (the Fable review): asked first
        if _says_back(event.title):
            return f"Cancel {event.title} ({when})? Say \"cancel the {event.title.lower()}\" and I'll do it."
        return f"Is it {event.title} ({when})? Remove it on the Calendar page, so the right one goes."
    return _delete(context, "event.delete", {"event_id": event.event_id}, event.title, when)


# words that only say what kind of thing an event is: left over after his words, the one event is still his
_KIND_WORDS = frozenset({"appointment", "appt", "meeting", "visit", "event", "reminder", "call", "checkup", "check"})


def cancel(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """For "cancel the oil reminder": the one reminder or alarm whose title holds every word he said, cancelled by
    its id through the action contract (undoable); the choice when several fit; for "all", the list and a question.
    None when no words are left to match or none fits (the model's then); with no actions engine here, where to
    remove it. The one titled exactly his words wins over others that hold them, unless something of the other kind
    (an alarm beside an event) fits too; it's deleted by its id (`_delete`). An alarm said by its time ("cancel my 6
    am alarm", `_alarms_at`, sweep 291) is the one at that time."""
    today = today or date.today()
    if re.search(r"\b(?:all|every|everything)\b", words or "", re.I):
        found = listing(context, today)
        return found + " Which should I cancel? Say \"cancel the ... reminder\" for each, so none goes by accident."
    want = _words(words)
    by_time = _alarms_at(context, words)
    if by_time is not None:  # "cancel my 6 am alarm" (sweep 291: no words of a name, so it went unmatched)
        if len(by_time) == 1:
            from core.calendar_move import clock_said

            alarm = by_time[0]
            name = "the alarm" if str(alarm.label or "").strip().lower() in ("", "alarm") else f"the {alarm.label} alarm"
            return _delete(context, "alarm.delete", {"alarm_id": alarm.alarm_id}, f"{name} at {clock_said(alarm.time)}",
                           alarm.time)
        if by_time:
            from core.calendar_move import clock_said

            return "Which one? " + "; ".join(f"the {a.label or 'alarm'} at {clock_said(a.time)}" for a in by_time) + "."
    if not want:
        return None
    # every word he said is in its title (never one shared word: "the oil change reminder" isn't "Change the filter")
    events = [e for e in _events(context, today) if want <= _words(e.title)]
    alarms = [a for a in _alarms(context) if want <= _words(a.label)]
    exact_events = [e for e in events if _words(e.title) == want]
    exact_alarms = [a for a in alarms if _words(a.label) == want]
    # "cancel dinner" with "Dinner" and "Dinner with Sarah": the one titled exactly that, only when nothing of the
    # other kind fits too (an alarm "Dentist appointment reminder" beside the event "Dentist" is still asked about)
    if len(exact_events) == 1 and not alarms:
        events = exact_events
    elif len(exact_alarms) == 1 and not events:
        alarms = exact_alarms
    hits = [("event.delete", {"event_id": e.event_id}, e.title, _when(e, today)) for e in events] + \
        [("alarm.delete", {"alarm_id": a.alarm_id}, f"the {a.label} alarm", a.time) for a in alarms]
    if not hits:
        return None  # nothing it can name for sure: the model's (a maintenance task, a watch, a far-off reminder)
    if len(hits) > 1:
        return "Which one? " + "; ".join(f"{name} ({when})" for _k, _p, name, when in hits) + "."
    return _delete(context, *hits[0])


_ALARM_TIME = re.compile(r"\b(?P<h>\d{1,2})(?::(?P<m>\d{2}))?\s*(?P<ap>[ap])\.?\s?m\b\.?|\b(?P<h2>\d{1,2}):(?P<m2>\d{2})\b|"
                         r"\b(?P<h3>\d{1,2})(?= (?:o'?clock )?alarm\b)", re.I)


def _alarms_at(context, words: str):
    """His alarms at the time his words give ("my 6 am alarm", "the 6:30 alarm", "my 6 alarm": 6 AM or 6 PM), for
    an alarm said by its time; None when his words name no alarm by a time (sweep 291)."""
    if not re.search(r"\balarm\b", words or "", re.I):
        return None
    found = _ALARM_TIME.search(words or "")
    if not found:
        return None
    hour = int(found.group("h") or found.group("h2") or found.group("h3"))
    minute = int(found.group("m") or found.group("m2") or 0)
    if hour > 23 or minute > 59:
        return None
    ap = (found.group("ap") or "").lower()
    if ap:
        hours = {hour % 12 + (12 if ap == "p" else 0)}
    elif found.group("h2") is not None and hour > 12:
        hours = {hour}
    else:
        hours = {hour % 12, hour % 12 + 12}
    wanted = {f"{h:02d}:{minute:02d}" for h in hours}
    return [a for a in _alarms(context) if str(a.time or "")[:5] in wanted]


def _delete(context, kind: str, params: dict, name: str, when: str) -> str:
    """One event or alarm deleted by its id through the action contract (recorded; "undo that" brings it back)."""
    actions = getattr(context, "actions", None)
    if actions is None:
        return f"I found {name}, but I can't cancel it from here: remove it on the Calendar page."
    from core.actions import ActionError

    try:  # his own request, through the action contract: recorded, and "undo that" brings it back
        done = actions.approve(context, actions.propose(context, kind, params).proposal_id)
    except ActionError as problem:
        return str(problem)
    repeats = " It was a repeating one; the whole series is gone." if "every" in when else ""
    return f"Cancelled {name}.{repeats} Say \"undo that\" to bring it back." if done.status == "executed" else \
        (done.result or "I couldn't cancel it.")


def greeting(context, words: str, now: Optional[datetime] = None) -> str:
    """Back in kind; in the morning with the briefing's day (weather and what's first) when there is one."""
    now = now or datetime.now()
    said = (words or "").lower()
    if "morning" in said and now.hour < 12:
        try:
            from core.morning_briefing import briefing

            day = briefing(context, now)
            if day:
                return day
        except Exception:  # noqa: BLE001
            log.exception("Greeting: the briefing couldn't be read")
        return "Good morning. Nothing on today's list yet. What's first?"
    part = "morning" if now.hour < 12 else "afternoon" if now.hour < 17 else "evening"
    if re.search(r"\bgood (?:morning|afternoon|evening)\b", said):
        return f"Good {part}. What can I do for you?"
    return "Hey. What can I do for you?"


def yesterday(context, today: Optional[date] = None) -> str:
    """For "what did I do yesterday?": yesterday's wins counted by kind (core/life_events.WINS), never one taken
    back since, counted by `done_between` as the week's are."""
    day = (today or date.today()) - timedelta(days=1)
    return done_between(context, day, day, f"yesterday ({day:%A})", "Yesterday")


def past_weekday(context, words: str, today: Optional[date] = None) -> str:
    """For "what did I do last Saturday?" or "on Tuesday?" (sweep 229: they went to the model): that weekday's wins,
    the latest one before today ("last Saturday" said on a Saturday is a week ago), counted as `yesterday` counts a
    day."""
    today = today or date.today()
    names = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
    wanted = next((i for i, n in enumerate(names) if n in str(words).lower()), None)
    if wanted is None:
        return yesterday(context, today)
    back = (today.weekday() - wanted) % 7 or 7
    day = today - timedelta(days=back)
    named = f"{day:%A}, {day:%B} {day.day}"
    return done_between(context, day, day, named, named)


def today(context, today: Optional[date] = None) -> str:
    """For "what did I get done today?": today's wins counted by kind, as `yesterday` counts a day (sweep 167,
    2026-12-09: it went to the model)."""
    day = today or date.today()
    return done_between(context, day, day, "today", "Today")


def week(context, last: bool = False, today: Optional[date] = None) -> str:
    """For "what did I get done this week?" (Monday to today) or "last week" (its Monday to Sunday): the week's wins
    counted by kind, as `yesterday` counts a day (sweep 165, 2026-12-07: both went to the model)."""
    today = today or date.today()
    monday = today - timedelta(days=today.weekday())
    if last:
        first, end = monday - timedelta(days=7), monday - timedelta(days=1)
        return done_between(context, first, end, f"last week ({first:%b} {first.day} to {end:%b} {end.day})",
                            f"Last week ({first:%b} {first.day} to {end:%b} {end.day})")
    return done_between(context, monday, today, "this week", f"This week (since Monday, {monday:%b} {monday.day})")


def done_between(context, first: date, last: date, none_label: str, label: str) -> str:
    """The wins logged from `first` to `last` (core/life_events.WINS) counted by kind, the six biggest, never one
    taken back since; with none, that's said under `none_label` with how to keep them."""
    from core import life_events

    try:
        events = [e for e in life_events.events_for(context, since=first.isoformat(), until=last.isoformat())
                  if e.type not in life_events.AUDIT_ONLY]
    except Exception:  # noqa: BLE001
        log.exception("The days couldn't be read")
        events = []
    try:  # what's been taken back since, today included, doesn't count
        later = life_events.events_for(context, since=first.isoformat())
    except Exception:  # noqa: BLE001
        later = events
    taken_back = life_events.reversed_ids(later)
    kept = [e for e in events if e.event_id not in taken_back and e.type in life_events.WINS]
    if not kept:
        return f"Nothing's logged for {none_label}. Tell me what you do as you go, and I'll keep the day."
    from core.evening_wrap import _count

    totals = life_events.counts(kept)
    said = ", ".join(_count(n, life_events.TYPES.get(t, t)) for t, n in sorted(totals.items(), key=lambda kv: -kv[1])[:6])
    return f"{label}: {said}."


TRACK_SPENDING = ("Not from your bank yet: bank linking stays off until MIA's further along, so nothing comes in on its "
                  "own. What I do keep: what you tell me (\"I spent $30 on groceries\"), receipts in your Inbox (an "
                  "emailed one I file, one you drop in I read and put to you to file), and your bills as they come due. Ask \"how much did I spend "
                  "last month?\" any time, or say \"every month tell me how much I spent\" and I'll send it on the 1st.")
MORNING_ROUTINE = ("Two ways. Say \"every morning tell me the weather and my day\" and I'll send that each morning. And "
                   "for something you do each morning, say \"add a routine: morning chores, once a day\" and I'll keep "
                   "it and count the mornings you do it.")


def _bill_named(context, words: str):
    """A bill of his whose name holds every word he said, or None."""
    want = _words(words)
    budget = getattr(context, "budget", None)
    try:
        bills = budget.all_bills() if budget is not None and want else []
    except Exception:  # noqa: BLE001
        bills = []
    hits = [b for b in bills if want <= _words(b.name) | {"bill", "pay"}]
    return hits[0] if len(hits) == 1 else None


def stop_reminding(context, words: str, today: Optional[date] = None) -> str:
    """For "stop reminding me to take out the trash": the reminder his words name cancelled (`cancel`); a bill of his
    named, that its reminders come with the bill; or that there's none about it, never a claim that one stopped
    (the automation sweep, 2026-11-26: "I'll stop reminding you" with nothing set)."""
    found = cancel(context, words, today)
    if found:
        return found
    bill = _bill_named(context, words)
    if bill is not None:  # a bill's reminders come with the bill
        return (f"That's your {bill.name} bill: its reminders come with it. Mark it paid when you pay, or say "
                f"\"delete the {bill.name} bill\" if you don't have it any more.")
    want = re.sub(r"^(?:the|my|a)\s+", "", (words or "").strip(" .?!"), flags=re.I) if _words(words) else ""
    listed = listing(context, today)
    return (f"I don't have a reminder about {want or 'that'}, so there's nothing to stop. " + listed) if want else listed


def bill_reminder(what: str, day: str = "") -> str:
    """For "remind me on the 1st of every month to pay rent": a bill reminds him itself, so he's told how to add it,
    due on the day he said (the automation sweep, 2026-11-26: it had become an alarm at midnight)."""
    thing = re.sub(r"^\s*pay (?:the |my )?", "", what or "", flags=re.I).strip(" .") or "it"
    due = {"first": "1st"}.get((day or "").lower(), day or "1st")
    return (f"Add {thing} as a bill and I'll remind you before it's due each month, and count it when you pay: say "
            f"\"add a bill: {thing}, $amount, due the {due}, monthly\" with its amount.")


def when_paid(context, what: str) -> str:
    """For "when I get paid, remind me to put 10% in savings": she can't see pay arrive (no bank link), so his next
    payday from his own pay (Salary income, never rent or egg sales), and the words to put it on his calendar that
    day."""
    budget = getattr(context, "budget", None)
    sources = []
    try:
        sources = [s for s in budget.all_income_sources() if not getattr(s, "entity_id", "")
                   and str(getattr(s, "category", "Salary") or "Salary") == "Salary"] if budget else []  # his pay only
    except Exception:  # noqa: BLE001
        sources = []
    from core import money_ahead

    ahead = [m for m in money_ahead.flows([], sources, [], date.today(), 9) if m["amount"] > 0 and m["note"] != "late"]
    names = {s.name: s for s in sources}
    dated = [(m["day"], names[m["what"]]) for m in ahead if m["what"] in names]  # the next one from today, never past
    task = what.strip(" .") or "that"
    if not dated:
        return (f"I can't see your pay arrive (no bank is linked), and you don't have a payday in Money yet. Add your "
                f"pay as income with how often it comes, and I'll tell you its next day.")
    day, source = dated[0]
    how = getattr(source, "recurrence", "") or "once"
    return (f"I can't see your pay arrive (no bank is linked), but your {source.name} pay is next due {day:%A, %B} "
            f"{day.day} ({how}). Say \"add {task} to my calendar on {day:%B} {day.day}\" and I'll put it there.")


_BARE_VERBS = frozenset({"run", "work", "go", "eat", "call", "see", "do", "make", "check", "clean", "fix", "use"})


def _stem(word: str) -> str:
    """Pure logic. A word's stem, the same for each tense ("changed", "changing", "change" are all "chang")."""
    for end in ("ing", "ed", "es", "s", "e"):
        if word.endswith(end) and len(word) - len(end) >= 3:
            return word[:-len(end)]
    return word


def _stems(text: str) -> set:
    """Pure logic. A phrase's word stems, small and asking ones out ("changed the oil" and "Oil change" agree)."""
    words = set(re.findall(r"[a-z]+", (text or "").lower())) - {
        "the", "my", "a", "an", "in", "on", "of", "for", "did", "i", "we", "last", "time", "our", "do", "get", "got",
        "have", "had", "it", "was", "were"}
    return {_stem(w) for w in words}


def last_done(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """For "when did I last change the oil?" (the full sweep, 2026-11-26: "about 3 months ago", made up): his
    maintenance tasks whose title (with its asset's name) holds every word he said, any tense ("changed the oil" is
    "Oil change"), and when each was last done, from the record; None when none fits or he said one bare verb ("when
    did I last run?"), so the model has it."""
    today = today or date.today()
    maintenance = getattr(context, "maintenance", None)
    want = _stems(words)
    if maintenance is None or not want:
        return None
    if len(want) == 1 and next(iter(want)) in {_stem(v) for v in _BARE_VERBS}:
        return None  # "when did I last run?" is never "Run generator"
    hits = []
    for task in maintenance.all_tasks():
        asset = maintenance.get_asset(task.asset_id) if hasattr(maintenance, "get_asset") else None
        has = _stems(task.title) | _stems(getattr(asset, "name", "") if asset else "")
        if want <= has:
            hits.append((task, asset))
    if not hits:
        return None
    parts = []
    for task, asset in hits[:3]:
        name = task.title + (f" ({asset.name})" if asset is not None else "")
        if not task.last_completed:
            parts.append(f"{name}: never logged as done. Tell me when you do it (\"I did the {task.title.lower()}\").")
            continue
        when = date.fromisoformat(str(task.last_completed)[:10])
        ago = (today - when).days
        since = "" if ago < 0 else ", today" if ago == 0 else ", yesterday" if ago == 1 else f", {ago} days ago"
        parts.append(f"{name}: last done {when:%B} {when.day}, {when.year}{since}.")
    return " ".join(parts)


_SPOKEN = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "ten": 10, "fifteen": 15,
           "twenty": 20, "thirty": 30, "forty": 40, "forty-five": 45, "ninety": 90}


def minutes_in(spec: str) -> Optional[float]:
    """Pure logic. The minutes in "2 hours", "an hour and a half", "a half hour", "2 hours and 30 minutes", "ninety
    minutes", "half an hour" (core/clock.WORD_NUMBERS for the words); None when it can't be read."""
    from core.clock import WORD_NUMBERS

    said = " ".join((spec or "").lower().split())
    said = re.sub(r"\b(?:half an hour|a half hour|half hour)\b", "30 minutes", said)
    total, found = 0.0, False
    for amount, unit, half in re.findall(r"(\d+(?:\.\d+)?|[a-z-]+) (hours?|hrs?|minutes?|mins?)( and a half)?", said):
        n = float(amount) if amount[0].isdigit() else WORD_NUMBERS.get(amount)
        if n is None:
            return None
        n += 0.5 if half else 0
        total += n * (60 if unit.startswith("h") else 1)
        found = True
    return total if found else None


def in_a_while(context, amount: str, unit: str, what: str, now: Optional[datetime] = None) -> Optional[str]:
    """For "remind me in 2 hours to check the oven" (the full sweep, 2026-11-26: the model worked the clock out
    itself): an alarm at now plus that (`minutes_in`: "an hour and a half", "2 hours and 30 minutes"), through
    add_alarm (undoable, one-shot); None past 23 hours (a calendar day's, the model's) or without the alarm tool."""
    from datetime import timedelta

    now = now or datetime.now()
    minutes = minutes_in(f"{amount} {unit}")
    if minutes is None:
        return None
    if not 0 < minutes <= 23 * 60:
        return None
    at = now + timedelta(minutes=minutes)
    actions = getattr(context, "assistant_actions", None)
    if actions is None:
        return None
    label = what.strip(" .!?")[:60]
    said = actions.execute(context, "add_alarm", {"label": label[:1].upper() + label[1:], "time": f"{at:%H:%M}"})
    return said + (" That's tomorrow." if at.date() != now.date() else "")  # the alarm's own reply says its time


def _timers(context, what: str = "", now: Optional[datetime] = None) -> list:
    """His timers still to go off: enabled alarms named "Timer" (or the thing a timer was for, "Bread"), later than
    now (one before 4 asked after 20:00 is past midnight's), soonest first: (alarm, minutes left)."""
    now = now or datetime.now()
    alarms = getattr(context, "alarms", None)
    if alarms is None:
        return []
    name = (what or "timer").strip().lower()
    out = []
    for a in alarms.all_alarms():
        if not getattr(a, "enabled", True) or str(a.label).strip().lower() != name:
            continue
        try:
            hour, minute = (int(x) for x in str(a.time).split(":")[:2])
        except ValueError:
            continue
        at = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if at <= now and now.hour >= 20 and hour < 4:  # past midnight: a timer set late tonight (the review)
            from datetime import timedelta

            at += timedelta(days=1)
        if at > now:
            out.append((a, (at - now).total_seconds() / 60))
    return sorted(out, key=lambda t: t[1])


def timer_left(context, what: str = "", now: Optional[datetime] = None) -> str:
    """For "how much time is left on the timer?" (a whole-turn sweep, 2026-12-03: it went to the model): the soonest
    timer still to go (`_timers`), in minutes, and when it goes off; that there's none running otherwise. Times in words ("at 3:52 PM", "at noon": calendar_move.clock_said, sweep 291)."""
    found = _timers(context, what, now)
    if not found:
        return f"No {what.strip().lower() + ' ' if what.strip() else ''}timer running."
    alarm, minutes = found[0]
    whole = int(minutes) + (1 if minutes % 1 else 0)
    more = f" ({len(found) - 1} more after it)" if len(found) > 1 else ""
    from core.calendar_move import clock_said

    return f"About {whole} minute{'s' if whole != 1 else ''} left: it goes off at {clock_said(alarm.time)}.{more}"


def cancel_timer(context, what: str = "", now: Optional[datetime] = None) -> str:
    """For "cancel the timer": the soonest timer still to go (`_timers`), deleted by its own id (an old timer has the
    same name); that there's none running otherwise. Times in words ("at 3:52 PM", "at noon": calendar_move.clock_said, sweep 291)."""
    found = _timers(context, what, now)
    if not found:
        return f"No {what.strip().lower() + ' ' if what.strip() else ''}timer running."
    alarm = found[0][0]
    try:  # that alarm by its id: an old timer has the same name (the review)
        context.alarms.delete_alarm(alarm.alarm_id)
    except Exception:  # noqa: BLE001  said, never claimed
        log.exception("Couldn't cancel the timer")
        return "I couldn't cancel it; it's on the Alarms page."
    from core.calendar_move import clock_said

    return f"Cancelled the {alarm.label.lower()} for {clock_said(alarm.time)}."


def at_time(context, hour: int, minute: int, half: str, part: str, what: str,
            now: Optional[datetime] = None) -> Optional[str]:
    """For "remind me to feed the chickens at 6pm" (a sweep, 2026-12-03: it went to the model, as the alarms' with no
    day said): a one-shot alarm through add_alarm (undoable) at the next time that hour comes: am or pm as said, the
    evening's or afternoon's for "tonight" or "this evening" (`part`; "12 tonight" none), an hour from 1 to 5 the
    afternoon's, else whichever of the hour's morning and evening comes first from now; tomorrow's when today's has
    passed, said so. None for an hour or minute that can't be, or without the alarm tool."""
    from datetime import timedelta

    now = now or datetime.now()
    if not (0 <= minute < 60 and 0 <= hour <= 23) or (half and not 1 <= hour <= 12):
        return None
    half = (half or "").lower().replace(".", "")
    if half:
        hours = [hour % 12 + (12 if half == "pm" else 0)]
    elif part and re.search(r"tonight|evening|afternoon|night", part, re.I):
        if not 1 <= hour <= 11:
            return None  # "12 tonight": noon or midnight? no alarm rather than a wrong one (the review)
        hours = [hour + 12]
    elif part and re.search(r"morning", part, re.I):
        hours = [hour % 12]
    elif 1 <= hour <= 5:
        hours = [hour + 12]  # "at 3" is the afternoon, as the calendar's reminders read it (the review)
    else:
        hours = [hour] if hour >= 12 or hour == 0 else [hour, hour + 12]
    times = [now.replace(hour=h, minute=minute, second=0, microsecond=0) for h in hours]
    ahead = [t for t in times if t > now]
    at = min(ahead) if ahead else min(times) + timedelta(days=1)
    actions = getattr(context, "assistant_actions", None)
    if actions is None:
        return None
    label = what.strip(" .!?")[:60]
    said = actions.execute(context, "add_alarm", {"label": label[:1].upper() + label[1:], "time": f"{at:%H:%M}"})
    return said + (" That's tomorrow." if at.date() != now.date() else "")


# what "when did I last ..." asks of his history, beyond the maintenance tasks: (his words, the history's kinds)
HISTORY_ASKS = (
    (r"work(?:ed)? out|workout|lift(?:ed)?|train(?:ed)?|exercis(?:e|ed)|(?:go|went) to the gym",
     ("workout_logged", "training_done"), "worked out"),
    (r"(?:collect(?:ed)?|g[eo]t|gather(?:ed)?) (?:the |any )?eggs", ("eggs_collected",), "collected eggs"),
    (r"(?:catch|caught) (?:a |any )?fish|(?:go|went) fishing", ("fish_caught",), "caught a fish"),
    (r"pa(?:y|id) (?:a |any )?bills?$", ("bill_paid",), "paid a bill"),
    (r"harvest(?:ed)?", ("harvest",), "harvested"),
    (r"plant(?:ed)? (?:anything|something|seeds)", ("batch_planted",), "planted"),
    (r"cook(?:ed)?|ma(?:k|d)e dinner", ("meal_logged",), "cooked"),
    (r"finish(?:ed)? a (?:build|project)", ("build_finished", "project_completed"), "finished a build or project"),
)


def last_in_history(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """For "when did I last work out?" / "... collect eggs" / "... catch a fish" / "... pay a bill" (the model had
    guessed): the latest of that kind in his history (core/life_events, never one taken back), on the day it happened
    (a backdated log's own date) and what it was; "pay the electric bill", "pay rent" or "pay the truck" from that bill's or loan's own
    record; that none is
    logged when there's none; None when his words aren't one of HISTORY_ASKS."""
    from core import life_events

    today = today or date.today()
    said = " ".join((words or "").lower().split())
    bill = re.fullmatch(r"pa(?:y|id) (?:the |my |on (?:the |my )?)?(?P<name>[\w' -]+?)(?: bill| payment)?", said)
    if bill:  # "when did I last pay the electric bill?": the bill's own record
        budget = getattr(context, "budget", None)
        want = _stems(bill.group("name"))
        hits = [b for b in (budget.all_bills() if budget is not None else []) if want and want <= _stems(b.name)]
        if len(hits) == 1:
            paid = hits[0].last_paid_date
            if not paid:
                return f"{hits[0].name} isn't marked paid yet."
            when = date.fromisoformat(str(paid)[:10])
            return f"You last paid {hits[0].name} on {when:%A, %B} {when.day}."
        debts = [d for d in (budget.all_debts() if budget is not None and hasattr(budget, "all_debts") else [])
                 if want and want <= _stems(d.name) | _stems(getattr(d, "debt_type", ""))]
        if len(debts) == 1:  # "when did I last pay the truck?": the loan's own record
            paid = debts[0].last_payment_date
            if not paid:
                return f"No payment on {debts[0].name} is logged yet."
            when = date.fromisoformat(str(paid)[:10])
            return f"You last paid on {debts[0].name} on {when:%A, %B} {when.day}."
        if want and re.search(r"\b(?:bill|payment)$", said):
            return None  # a bill or payment he named that isn't one of his: the model's
        # otherwise ("pay a bill", "pay any bills", a name that's none of his): the history's kinds below
    for pattern, types, did in HISTORY_ASKS:
        if not re.fullmatch(rf"(?:{pattern})(?: today| yesterday)?", said):
            continue
        try:
            events = life_events.events_for(context, types=types + ("undone",))
        except Exception:  # noqa: BLE001
            log.exception("Couldn't read the history for %s", did)
            return None
        taken_back = life_events.reversed_ids(events)
        def day(e) -> str:
            """The day it happened (a backdated log's own date), never only when it was written down."""
            return str((e.payload or {}).get("date") or e.at)[:10]

        kept = sorted((e for e in events if e.type in types and e.event_id not in taken_back), key=day)
        if not kept:
            return f"I don't have a time you {did} logged yet. Tell me when you do, and I'll keep it."
        last = kept[-1]
        when = date.fromisoformat(day(last))
        ago = (today - when).days
        since = "" if ago < 0 else " (today)" if ago == 0 else " (yesterday)" if ago == 1 else f" ({ago} days ago)"
        said_it = (last.summary or "").rstrip(".")
        if ":" in said_it:  # "Worked out: Push day, 40 min" is "Push day, 40 min"
            said_it = said_it.split(":", 1)[1].strip()
        elif said_it.lower().split(" ", 1)[0] == did.split()[0]:  # "Caught a bass" is "a bass"
            said_it = said_it.split(" ", 1)[1] if " " in said_it else ""
        empty = not said_it or said_it.lower() in ("a session", "a meal", "logged a meal")
        what = "" if empty else f": {said_it}"
        return f"You last {did} on {when:%A, %B} {when.day}{since}{what}."
    return None
