"""
core.assistant_life_actions
=============================

Assistant actions for the personal side of MIA (2026-09-27, following
docs/ASSISTANT_AUDIT.md): workouts, people and pets, household
routines, and Classroom learning. Same contract as
core/assistant_domain_actions.py: handlers are pure functions of
(context, arguments), find records from the user's own words via
core.assistant_lookup, never delete, and return one sentence to speak.
A spoken workout ("I did 30 pushups and a 2 mile run") is logged from his words in code (`spoken_workout`), and
cardio with a distance or a time is a note, never sets (`_CARDIO`). "How many pushups did I do this week?" is that
exercise's reps over the period (`exercise_total`; "how many workouts" is the week's count instead), and "when did I
last go for a run?" his newest session whose notes say it (`last_activity`, sweep 167). A workout said with its
time ("I worked out for 45 minutes", "I walked for half an hour") is logged with its minutes (`timed_workout`, sweep
235), and his workouts counted over a month or a year, how far he walked or ran, and his longest walk are read from
the log (`workout_question`). "What did I do at the gym last time?" is the last workout's exercises and sets
(`last_workout`, sweep 260).
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Optional

from core.email_drafts import addresses_in
from core.app_context import AppContext
from core.assistant_actions import AssistantAction, AssistantActionRegistry
from core.assistant_domain_actions import _as_list, _list, _n, _num, _obj, _s
from core.assistant_lookup import resolve_by_name

_NO_PARAMS = {"type": "object", "properties": {}, "required": []}
_MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august",
     "september", "october", "november", "december"], start=1)}
# Birthdays are used by month/day only (reminders, "days until"); a
# spoken birthday usually has no year, so a leap year stands in and is
# never read back.
_NO_YEAR = 2000


# ---------------------------------------------------------------------------
# Pure helpers
# ---------------------------------------------------------------------------


def parse_birthday(text: str) -> Optional[str]:
    """Pure logic. "1990-03-03", "March 3", "march 3rd 1990", "3/3",
    "3/3/1990" -> ISO date (year 2000 when none given); None if unparseable."""
    t = str(text or "").strip().lower().replace(",", " ")
    if not t:
        return None
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", t)
    if m:
        y, mo, d = map(int, m.groups())
    else:
        m = re.fullmatch(r"(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?", t)
        if m:
            mo, d = int(m.group(1)), int(m.group(2))
            y = int(m.group(3)) if m.group(3) else _NO_YEAR
            if y < 100:
                y += 1900 if y > 30 else 2000
        else:
            m = re.fullmatch(r"([a-z]+)\s+(\d{1,2})(?:st|nd|rd|th)?(?:\s+(\d{4}))?", t)
            if not m or m.group(1) not in _MONTHS:
                return None
            mo, d = _MONTHS[m.group(1)], int(m.group(2))
            y = int(m.group(3)) if m.group(3) else _NO_YEAR
    try:
        return date(y, mo, d).isoformat()
    except ValueError:
        return None


def speak_birthday(iso: str) -> str:
    """A stored birthday said aloud ("March 3", with the year when one is known)."""
    try:
        d = date.fromisoformat(iso)
    except ValueError:
        return iso
    return f"{d.strftime('%B')} {d.day}" + ("" if d.year == _NO_YEAR else f", {d.year}")


def days_until(iso: str, today: date) -> Optional[int]:
    """Days until a birthday next comes round (0 today; Feb 29 counts as Mar 1 in other years), or None when it
    can't be read.
    """
    try:
        b = date.fromisoformat(iso)
    except ValueError:
        return None
    for year in (today.year, today.year + 1):
        try:
            nxt = b.replace(year=year)
        except ValueError:  # Feb 29 in a non-leap year
            nxt = date(year, 3, 1)
        if nxt >= today:
            return (nxt - today).days
    return None


_SETS_REPS = re.compile(r"(\d+)\s*(?:x|sets? of)\s*(\d+)(?:\s*reps?)?", re.I)
_WEIGHT = re.compile(r"(?:at|@|with)\s*(\d+(?:\.\d+)?)\s*(lbs?|pounds?|kg|kgs)?", re.I)
_REPS_ONLY = re.compile(r"^(\d+)\s+(?!x\b)", re.I)


_CARDIO = re.compile(r"\b(miles?|mi|km|kilomet\w+|k run|minutes?|mins?|hours?|laps?)\b|\b(ran|run|running|jog\w*|"
                     r"walk\w*|hik\w*|bik\w*|cycl\w*|swim\w*)\b", re.I)
# "I did 30 pushups and a 2 mile run": logged from his own words, in code (`spoken_workout`)
# a count of chores or work done is never an exercise: "I did 3 loads of laundry" had been logged as 1x3 "Loads Of
# Laundry", a new exercise (sweep 204)
_NOT_EXERCISE = re.compile(r"\b(?:loads?|laundry|dish(?:es)?|rooms?|trips?|errands?|calls?|emails?|pages?|chapters?|"
                           r"things?|chores?|batch(?:es)?|jars?|quarts?|pints?|loaves|beds?|rows?|bales?|cords?|"
                           r"orders?|invoices?|deliveries|hours of (?:work|overtime)|shifts?|jobs?|repairs?|"
                           r"lessons?|tasks?|projects?|homework|dozen)\b", re.I)
_SPOKEN = re.compile(r"^\s*(?:i|just)\s+(?:just\s+)?(?:did|finished|got in|knocked out|did my)\s+(.+?)[.!]?\s*$", re.I)


_NUMBER_WORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
                 "nine": 9, "ten": 10, "half a": 0.5, "half an": 0.5}
# "I worked out for 45 minutes" (sweep 235: it was told "No training is planned today"), "I walked for half an hour"
_TIMED = re.compile(r"^\s*(?:i |we )?(?:just )?(?P<did>worked out|exercised|lifted|trained|did yoga|stretched|walked|ran|"
                    r"jogged|biked|hiked|swam|rode my bike|went for a (?:walk|run|jog|hike|bike ride|swim)) (?:for )?"
                    r"(?:about |around |almost |over )?(?P<n>\d+(?:\.\d+)?|an?|one|two|three|half an) (?P<unit>minutes?|"
                    r"mins?|hours?|hrs?)(?:\s+(?P<day>today|yesterday|this morning|this afternoon|tonight|last night))?"
                    r"\s*[.!]?\s*$", re.I)
_TIMED_NOUN = {"worked out": "workout", "exercised": "workout", "trained": "workout", "lifted": "lifting", "did yoga": "yoga",
               "stretched": "stretching", "walked": "walk", "ran": "run", "jogged": "jog", "biked": "bike ride",
               "rode my bike": "bike ride", "hiked": "hike", "swam": "swim"}


def timed_workout(context, text: str) -> Optional[str]:
    """"I worked out for 45 minutes", "I walked for half an hour yesterday": logs a session of those minutes, its line
    "45 minute workout" (a note, so "how far"/"when did I last walk" still read it). None when the words aren't one,
    there's no workout log, or the time is none or over a day (the model's to ask)."""
    found = _TIMED.match(text or "")
    if not found or getattr(context, "workout", None) is None:
        return None
    n = found.group("n").lower()
    amount = float(n) if n[0].isdigit() else _NUMBER_WORDS.get(n, 1)
    minutes = amount * (60 if found.group("unit").lower().startswith("h") else 1)
    if not 0 < minutes <= 24 * 60:
        return None
    did = found.group("did").lower()
    noun = did.rsplit(" ", 1)[-1] if did.startswith("went for") else _TIMED_NOUN[did]
    noun = "bike ride" if did.endswith("bike ride") else noun
    args = {"exercises": [f"{minutes:g} minute {noun}"], "duration_minutes": minutes}
    if (found.group("day") or "").lower() in ("yesterday", "last night"):
        args["date"] = (date.today() - timedelta(days=1)).isoformat()
    return _action_log_workout(context, args)


_WHEN = r"(?: (?P<when>today|yesterday|this week|last week|this month|last month|this year))?"
_WORKOUT_COUNT = re.compile(r"\bhow many (?:workouts|times (?:did|have) (?:i|we) work(?:ed)? out)(?: (?:did|have) (?:i|we) "
                            r"(?:do|done|did|get in|had))?" + _WHEN + r"\s*[?.!]*\s*$", re.I)
_DISTANCE_ASK = re.compile(r"\bhow (?:far|many miles) (?:have|did) (?:i|we) (?P<what>walk|walked|run|ran|jog|jogged|hike|"
                           r"hiked|bike|biked|ride|ridden|swim|swum)" + _WHEN + r"\s*[?.!]*\s*$", re.I)
_LONGEST = re.compile(r"\b(?:what(?:'s| is| was) )?my (?:longest|farthest|furthest) (?P<what>walk|run|jog|hike|bike ride|"
                      r"ride|swim)\b", re.I)
_DISTANCE_IN = re.compile(r"(?P<n>\d+(?:\.\d+)?|a|one|two|three|four|five|six|seven|eight|nine|ten|half a)[- ]"
                          r"(?P<unit>miles?|mi|km|kilometers?|k)\b", re.I)
_ASK_KIND = {"walk": "walk", "walked": "walk", "run": "run", "ran": "run", "jog": "jog", "jogged": "jog", "hike": "hike",
             "hiked": "hike", "bike": "ride", "biked": "ride", "ride": "ride", "ridden": "ride", "bike ride": "ride",
             "swim": "swim", "swum": "swim"}


def _period(when: str, today: date) -> tuple:
    """The first and last day his words' period means ("this week" from Monday, "last month", "this year")."""
    monday = today - timedelta(days=today.weekday())
    first = today.replace(day=1)
    last_month_end = first - timedelta(days=1)
    return {"today": (today, today), "yesterday": (today - timedelta(days=1),) * 2, "this week": (monday, today),
            "last week": (monday - timedelta(days=7), monday - timedelta(days=1)), "this month": (first, today),
            "last month": (last_month_end.replace(day=1), last_month_end),
            "this year": (today.replace(month=1, day=1), today)}[when]


def _miles(line: str) -> float:
    """The distance one logged line says, in miles (km turned to miles); 0 when it says none."""
    found = _DISTANCE_IN.search(line)
    if not found:
        return 0.0
    n = found.group("n").lower()
    amount = float(n) if n[0].isdigit() else _NUMBER_WORDS.get(n, 1)
    return amount * (0.621371 if found.group("unit").lower().startswith("k") else 1)


def workout_question(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """Sweep 235 (each went to the model): "how many workouts this month?" counts his sessions over the period said;
    "how far have I walked this month?" adds up the distances of the sessions whose notes say that activity; "what's
    my longest walk?" is the farthest one logged, and its day. None when his words ask none of these."""
    said = str(words or "")
    workout = getattr(context, "workout", None)
    if workout is None:
        return None
    today = today or date.today()
    counted = _WORKOUT_COUNT.search(said)
    if counted and (counted.group("when") or "this week") != "this week":
        when = counted.group("when").lower()
        start, end = _period(when, today)
        n = sum(1 for s in workout.all_sessions() if start <= date.fromisoformat(s.date[:10]) <= end)
        return f"{n} workout{'s' if n != 1 else ''} {when}." if n else f"No workouts logged {when}."
    asked, longest = _DISTANCE_ASK.search(said), _LONGEST.search(said)
    if not (asked or longest):
        return None
    kind = _ASK_KIND[(asked or longest).group("what").lower()]
    pattern = _ACTIVITY_WORDS.get(kind, _ACTIVITY_WORDS["ride"] if kind == "ride" else r"$^")
    trips = []  # (day, miles, line)
    for session in workout.all_sessions():
        for line in (session.notes or "").splitlines():
            if re.search(pattern, line, re.I) and _miles(line):
                trips.append((date.fromisoformat(session.date[:10]), _miles(line), line.strip()))
    if longest:
        if not trips:
            return f"No {kind} with a distance logged yet. Tell me one (\"I walked 3 miles\") and I'll keep it."
        day, miles, line = max(trips, key=lambda t: (t[1], t[0]))
        return f"Your longest {kind} is {round(miles, 1):g} miles, on {day:%A, %b} {day.day}: {line}."
    when = (asked.group("when") or "this week").lower()
    start, end = _period(when, today)
    inside = [t for t in trips if start <= t[0] <= end]
    if not inside:
        return f"No {kind} with a distance logged {when}."
    total = round(sum(t[1] for t in inside), 1)
    return f"{total:g} miles {when}, in {len(inside)} {kind}{'s' if len(inside) != 1 else ''}."


def spoken_workout(context, text: str) -> Optional[str]:
    """"I did 30 pushups and a 2 mile run" logged in code from his words (each part an exercise or cardio), never the
    model's lines: it passed "30x10 Push-Ups at 120" (live check through the whole turn, 2026-11-25). None when the
    words aren't all exercise, or any part is chores or work counted (`_NOT_EXERCISE`: "3 loads of laundry", sweep 204)."""
    found = _SPOKEN.match(text or "")
    if not found or getattr(context, "workout", None) is None:
        return None
    parts = [p.strip(" ,.") for p in re.split(r",|\band\b|\bthen\b|\bplus\b", found.group(1)) if p.strip(" ,.")]
    parts = [re.sub(r"^(?:a|an|some)\s+", "", p, flags=re.I) for p in parts]
    if not parts or not all(_CARDIO.search(p) or parse_exercise_line(p)["sets"] for p in parts) \
            or any(_NOT_EXERCISE.search(p) for p in parts):
        return None
    return _action_log_workout(context, {"exercises": parts})


def parse_exercise_line(line: str) -> dict:
    """Pure logic. "3x10 squats at 185" / "squats 3 sets of 10 @ 185 lbs"
    -> {"name": "squats", "sets": 3, "reps": 10, "weight": 185.0};
    "20 push-ups" -> 1 set of 20; anything without sets or reps, or cardio
    with a distance or a time ("ran 3 miles", "2 mile run", `_CARDIO`) ->
    {"name": line, "sets": 0, ...}, kept as a note."""
    text = str(line).strip()
    sets = reps = 0
    weight = 0.0
    if _CARDIO.search(text):  # "2 mile run", "a 30 minute bike": a distance or a time, never sets (live check)
        return {"name": text, "sets": 0, "reps": 0, "weight": 0.0}
    m = _SETS_REPS.search(text)
    if m:
        sets, reps = int(m.group(1)), int(m.group(2))
        text = (text[: m.start()] + " " + text[m.end():]).strip()
    w = _WEIGHT.search(text)
    if w:
        weight = float(w.group(1))
        text = (text[: w.start()] + " " + text[w.end():]).strip()
    if not sets:
        r = _REPS_ONLY.match(text)
        if r:
            sets, reps = 1, int(r.group(1))
            text = text[r.end():].strip()
    name = re.sub(r"\s+", " ", text).strip(" ,.-")
    return {"name": name or str(line).strip(), "sets": sets, "reps": reps, "weight": weight}


def _append_line(existing: str, text: str, dated: bool = False) -> str:
    """Adds a line to the end of notes (or starts them)."""
    line = f"{date.today().isoformat()}: {text}" if dated else text
    return f"{existing.rstrip()}\n{line}" if existing.strip() else line


# ---------------------------------------------------------------------------
# Workout
# ---------------------------------------------------------------------------


def _find_or_create_exercise(context: AppContext, name: str):
    """The exercise a name means, or a new one made for it; with whether it was made."""
    exercises = context.workout.all_exercises()
    exercise, _ = resolve_by_name(exercises, name, lambda e: e.name, "exercise")
    if exercise is not None:
        return exercise, False
    return context.workout.add_exercise(name=name.strip().title()), True


def _action_log_workout(context: AppContext, arguments: dict) -> str:
    """Assistant tool `log_workout`: logs a workout from what was said ("3 sets of 10 squats at 185"), adding exercises it hasn't seen,
    with the minutes and notes. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes.
    """
    lines = _as_list(arguments.get("exercises"))
    duration = _num(arguments.get("duration_minutes"), 0.0) or 0.0
    notes = [str(arguments.get("notes", "") or "").strip()]
    if not lines and not duration and not notes[0]:
        return "What did you do? Tell me the exercises, like '3 sets of 10 squats at 185'."
    sets_logged, created, done = [], [], []
    for line in lines:
        parsed = parse_exercise_line(line)
        if not parsed["sets"]:
            notes.append(line)
            done.append(line)
            continue
        exercise, is_new = _find_or_create_exercise(context, parsed["name"])
        if is_new:
            created.append(exercise.name)
        for number in range(1, parsed["sets"] + 1):
            sets_logged.append({
                "exercise_id": exercise.exercise_id, "set_number": number,
                "reps": parsed["reps"], "weight": parsed["weight"],
            })
        weight = f" at {parsed['weight']:g}" if parsed["weight"] else ""
        done.append(f"{parsed['sets']}x{parsed['reps']} {exercise.name}{weight}")
    context.workout.add_session(
        duration_minutes=duration, notes="\n".join(n for n in notes if n), sets_logged=sets_logged,
        date_str=str(arguments.get("date", "") or "").strip() or None,
    )
    reply = "Logged your workout" + (f": {'; '.join(done)}" if done else "") + "."
    if created:
        reply += f" (New exercise{'s' if len(created) > 1 else ''}: {', '.join(created)}.)"
    return reply


_REPS_ASK = re.compile(r"\bhow many (?P<what>[a-z][a-z -]{2,25}?) (?:did|have) (?:i|we) (?:do|done|did|get in)\b"
                       r"(?: (?P<when>today|yesterday|this week|last week|this month))?", re.I)


def exercise_total(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """"How many pushups did I do this week?" (a whole-turn sweep, 2026-12-03: it went to the model): that exercise's
    reps and sets over the period his words say (this week unless said), from his logged sessions, or that none is
    logged; a word of an exercise's name finds it ("curls" is Bicep Curls) and "reps" counts every exercise; None
    when his words ask no count, or count workouts or times (sweep 167: the week's summary answers those)."""
    found = _REPS_ASK.search(str(words or ""))
    workout = getattr(context, "workout", None)
    if not found or workout is None or found.group("what").lower().rstrip("s") in ("workout", "session", "time"):
        return None  # "how many workouts did I do?" is the week's count (sweep 167), never an exercise named "workouts"
    said = found.group("what").lower()
    wanted = said.replace("-", "").replace(" ", "").rstrip("s")

    def named(e) -> bool:
        """The exercise his word names: the whole name ("pushups", "push ups") or one of its words ("curls" is Bicep
        Curls, "squats" Back Squat)."""
        whole = e.name.lower().replace("-", "").replace(" ", "").rstrip("s")
        words = {w.rstrip("s") for w in re.split(r"[\s-]+", e.name.lower()) if w}
        return whole == wanted or wanted in words

    every = said in ("rep", "reps")  # every exercise's reps (the review)
    chosen = list(workout.all_exercises()) if every else [e for e in workout.all_exercises() if named(e)]
    today = today or date.today()
    when = (found.group("when") or "this week").lower()
    if not chosen:  # an exercise he's never logged: none, never the week's summary in its place
        return f"No {said} logged {when}."
    ids = {e.exercise_id for e in chosen}
    label = "reps" if every else (chosen[0].name if len(chosen) == 1 else said)
    monday = today - timedelta(days=today.weekday())
    start, end = {"today": (today, today), "yesterday": (today - timedelta(days=1), today - timedelta(days=1)),
                  "this week": (monday, today), "last week": (monday - timedelta(days=7), monday - timedelta(days=1)),
                  "this month": (today.replace(day=1), today)}[when]
    reps = sets = 0
    for session in workout.all_sessions():
        if start <= date.fromisoformat(session.date[:10]) <= end:
            for logged in session.sets_logged:
                if logged.get("exercise_id") in ids:
                    sets += 1
                    reps += int(logged.get("reps") or 0)
    if not sets:
        return f"No {label} logged {when}."
    if every:
        return f"{reps:,} reps {when}, in {sets} set{'s' if sets != 1 else ''} across your exercises."
    return f"{reps:,} {label} {when}, in {sets} set{'s' if sets != 1 else ''}."


# "when did I last go for a run?" (sweep 167, 2026-12-09: it was told "that isn't one of your upkeep tasks"): a
# workout, the gym or lifting is his last session; a run, walk, hike, ride or swim the last session whose notes say it
_LAST_ACTIVITY = re.compile(r"\bwhen (?:did|have) (?:i|we) last (?:go (?:for )?(?:a |on a )?|went (?:for )?(?:a |on a )?|do "
                            r"(?:a |my )?|have (?:a |my )?)?(?P<what>run|ran|jog|walk|hike|bike ride|ride|bike|swim|"
                            r"workout|work out|worked out|gym|lift|lifted|to the gym)\b", re.I)
_ACTIVITY_WORDS = {"run": r"\b(?:ran|run|running|jog|jogged|jogging)\b", "jog": r"\b(?:ran|run|running|jog|jogged|jogging)\b",
                   "walk": r"\bwalk(?:ed|ing)?\b", "hike": r"\bhik(?:e|ed|ing)\b",
                   "ride": r"\b(?:rode|ride|biked|bike|cycled|cycling)\b", "swim": r"\bsw(?:am|im|imming)\b"}


def last_activity(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """"When did I last go for a run?" from his workout log: for a run, walk, hike, ride or swim, the newest session
    whose notes say it (cardio is kept as a note, "ran 3 miles"); for a workout, the gym or lifting, his newest
    session. Its day and how long ago, with the note; none logged is said with how to log one. None when his words
    ask neither (the caller then says what it says of upkeep)."""
    found = _LAST_ACTIVITY.search(str(words or ""))
    workout = getattr(context, "workout", None)
    if not found or workout is None:
        return None
    what = found.group("what").lower()
    kind = {"ran": "run", "bike ride": "ride", "bike": "ride"}.get(what, what)
    sessions = sorted(workout.all_sessions(), key=lambda s: s.date, reverse=True)
    if kind in _ACTIVITY_WORDS:
        sessions = [s for s in sessions if re.search(_ACTIVITY_WORDS[kind], s.notes or "", re.I)]
        label = kind
    else:
        label = "workout"
    if not sessions:
        return f"No {label} logged yet. Tell me when you do one (\"I ran 3 miles\") and I'll keep it."
    last = sessions[0]
    day = date.fromisoformat(last.date[:10])
    ago = ((today or date.today()) - day).days
    when = "today" if ago == 0 else "yesterday" if ago == 1 else f"{ago} days ago"
    note = next((line for line in (last.notes or "").splitlines()
                 if kind not in _ACTIVITY_WORDS or re.search(_ACTIVITY_WORDS[kind], line, re.I)), "")
    return f"Your last {label} was {day:%A, %b} {day.day} ({when})" + (f": {note.strip()}." if note.strip() else ".")


def _action_get_workout_summary(context: AppContext, arguments: dict) -> str:
    """Assistant tool `get_workout_summary`: how many workouts this week ("1 workout", never "workout(s)", sweep 260)
    and what the last one was; asked how many of
    one exercise ("how many pushups did I do this week?"), its reps over the period (`exercise_total`); his workouts over
    another period, how far he walked or ran, or his longest walk (`workout_question`). Returns the
    sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    counted = exercise_total(context, str(arguments.get("question") or "")) or \
        workout_question(context, str(arguments.get("question") or ""))
    if counted:
        return counted
    today = date.today()
    week_start = (today.toordinal() - today.weekday())
    sessions = context.workout.all_sessions()
    if not sessions:
        return "No workouts logged yet. Tell me what you did and I'll start tracking."
    this_week = [s for s in sessions if date.fromisoformat(s.date).toordinal() >= week_start]
    last = sessions[0]
    names = {e.exercise_id: e.name for e in context.workout.all_exercises()}
    last_exercises = sorted({names.get(x.get("exercise_id"), "exercise") for x in last.sets_logged})
    days_ago = (today - date.fromisoformat(last.date)).days
    when = "today" if days_ago == 0 else ("yesterday" if days_ago == 1 else f"{days_ago} days ago")
    what = f" ({', '.join(last_exercises)})" if last_exercises else ""
    n = len(this_week)
    return f"{n} workout{'s' if n != 1 else ''} this week. Your last one was {when}{what}."


def last_workout(context, today: Optional[date] = None) -> str:
    """For "what did I do at the gym last time?" (sweep 260): the last workout's day, length, each exercise with its
    sets ("Pushups 3 sets of 10") and its notes, from his log. Says so when none is logged."""
    today = today or date.today()
    sessions = sorted(context.workout.all_sessions(), key=lambda s: s.date, reverse=True)
    if not sessions:
        return "No workouts logged yet. Tell me what you did and I'll keep it."
    last = sessions[0]
    day = date.fromisoformat(last.date)
    gap = (today - day).days
    when = "today" if gap == 0 else "yesterday" if gap == 1 else f"on {day:%A, %b} {day.day}"
    names = {e.exercise_id: e.name for e in context.workout.all_exercises()}
    parts = {}
    for entry in last.sets_logged:
        parts.setdefault(names.get(entry.get("exercise_id"), "exercise"), []).append(entry)
    said = []
    for name, sets in parts.items():
        reps = {s.get("reps") for s in sets}
        line = name
        if len(reps) == 1 and next(iter(reps)):
            line += f" {len(sets)} set{'s' if len(sets) != 1 else ''} of {next(iter(reps))}"
        elif any(s.get("reps") for s in sets):
            line += " " + ", ".join(str(s.get("reps") or 0) for s in sets)
        weights = {s.get("weight") for s in sets if s.get("weight")}
        if len(weights) == 1:
            line += f" at {next(iter(weights)):g}"
        said.append(line)
    out = f"Your last workout was {when}"
    if last.duration_minutes:
        out += f", {last.duration_minutes:g} minutes"
    out += (": " + "; ".join(said) + ".") if said else "."
    if last.notes:
        out += f" Notes: {last.notes.strip().rstrip('.')}."
    return out


def _action_get_personal_record(context: AppContext, arguments: dict) -> str:
    """Assistant tool `get_personal_record`: an exercise's best set (heaviest, then most reps) and when. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    exercise, error = resolve_by_name(context.workout.all_exercises(), str(arguments.get("exercise", "")), lambda e: e.name, "exercise")
    if error:
        return error
    pr = context.workout.personal_record_for(exercise.exercise_id)
    if pr is None:
        return f"You haven't logged any sets of {exercise.name} yet."
    weight = f"{pr['weight']:g} for " if pr["weight"] else ""
    return f"Your {exercise.name} record is {weight}{pr['reps']} reps, on {pr['date']}."


# ---------------------------------------------------------------------------
# People & pets
# ---------------------------------------------------------------------------


def _find_person(context: AppContext, name: str):
    """The person a name means, or the question to ask."""
    return resolve_by_name(context.relationships.all_people(), name, lambda p: p.name, "person")


def _find_pet(context: AppContext, name: str):
    """The pet a name means, or the question to ask."""
    return resolve_by_name(context.relationships.all_pets(), name, lambda p: p.name, "pet")


def _action_add_person(context: AppContext, arguments: dict) -> str:
    """Assistant tool `add_person`: adds someone to People (relationship, birthday, a note, an email); someone already there is said so. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    name = str(arguments.get("name", "") or "").strip()
    if not name:
        return "Who should I add?"
    if any(p.name.lower() == name.lower() for p in context.relationships.all_people()):
        return f"{name} is already in People. Tell me what to add about them."
    birthday = parse_birthday(arguments.get("birthday", "")) or ""
    person = context.relationships.add_person(
        name=name, relationship=str(arguments.get("relationship", "") or "").strip(), birthday=birthday,
        notes=str(arguments.get("note", "") or "").strip(),
        email=(addresses_in(str(arguments.get("email", "") or "")) or [""])[0],
    )
    extra = f", birthday {speak_birthday(birthday)}" if birthday else ""
    rel = f" ({person.relationship})" if person.relationship else ""
    return f"Added {person.name}{rel} to People{extra}."


def _action_update_person(context: AppContext, arguments: dict) -> str:
    """Assistant tool `update_person`: saves what was said about someone (relationship, birthday, email, phone number
    (sweep 257: only one with 7 or more digits), notes and the like); a birthday it
    can't read is asked about. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes.
    """
    person, error = _find_person(context, str(arguments.get("name", "")))
    if error:
        return error
    fields, said = {}, []
    relationship = str(arguments.get("relationship", "") or "").strip()
    if relationship:
        fields["relationship"] = relationship
        said.append(f"relationship {relationship}")
    if arguments.get("birthday"):
        birthday = parse_birthday(arguments["birthday"])
        if birthday is None:
            return f"I couldn't read '{arguments['birthday']}' as a date. Try something like 'March 3'."
        fields["birthday"] = birthday
        said.append(f"birthday {speak_birthday(birthday)}")
    email = addresses_in(str(arguments.get("email", "") or ""))
    if email:
        fields["email"] = email[0]
        said.append(f"email {email[0]}")
    phone = " ".join(str(arguments.get("phone", "") or "").split())
    if phone and len(re.sub(r"\D", "", phone)) >= 7:  # a number, never "her cell" (sweep 257)
        fields["phone"] = phone
        said.append(f"phone {phone}")
    for key, field, label, dated in (
        ("favorite_thing", "favorite_things", "likes", False),
        ("gift_idea", "gift_ideas", "gift idea", False),
        ("note", "notes", "note", True),
    ):
        text = str(arguments.get(key, "") or "").strip()
        if text:
            fields[field] = _append_line(getattr(person, field), text, dated=dated)
            said.append(f"{label}: {text}")
    if not fields:
        return f"What should I remember about {person.name}?"
    context.relationships.update_person(person.person_id, **fields)
    return f"Got it, {person.name}: {'; '.join(said)}."


def _action_get_person(context: AppContext, arguments: dict) -> str:
    """Assistant tool `get_person`: what MIA knows about someone. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    person, error = _find_person(context, str(arguments.get("name", "")))
    if error:
        return error
    parts = [person.name + (f", your {person.relationship.lower()}" if person.relationship else "")]
    if person.birthday:
        days = days_until(person.birthday, date.today())
        soon = "" if days is None else (" (today!)" if days == 0 else f" ({days} days away)")
        parts.append(f"birthday {speak_birthday(person.birthday)}{soon}")
    if person.email:
        parts.append(f"email {person.email}")
    reply = ", ".join(parts) + "."
    if person.favorite_things.strip():
        reply += f" Likes: {'; '.join(person.favorite_things.strip().splitlines())}."
    if person.gift_ideas.strip():
        reply += f" Gift ideas: {'; '.join(person.gift_ideas.strip().splitlines())}."
    if person.notes.strip():
        reply += f" Notes: {' / '.join(person.notes.strip().splitlines()[-3:])}"
    return reply


def _action_caught_up_with(context: AppContext, arguments: dict) -> str:
    """Assistant tool `caught_up_with`: he called, saw or talked to someone of his (sweep 190), so their last contact
    is today, kept in the life-event history like the screen's "Caught up" (core/more_actions `person.caught_up`).
    Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    from core import life_events

    person, error = _find_person(context, str(arguments.get("name", "")))
    if error:
        return error
    context.relationships.update_person(person.person_id, last_contact=date.today().isoformat())
    life_events.record(context.relationships, "caught_up", f"Caught up with {person.name}",
                       [f"person:{person.person_id}"], {"name": person.name})
    return f"Noted: you caught up with {person.name} today."


def _action_list_upcoming_birthdays(context: AppContext, arguments: dict) -> str:
    """Assistant tool `list_upcoming_birthdays`: the birthdays in the next N days (60 by default), soonest first. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    today = date.today()
    within = int(_num(arguments.get("within_days"), 60) or 60)
    upcoming = sorted(
        (days_until(p.birthday, today), p) for p in context.relationships.all_people() if p.birthday
    )
    upcoming = [(d, p) for d, p in upcoming if d is not None and d <= within]
    if not upcoming:
        return f"No birthdays in the next {within} days."
    return "Coming up: " + "; ".join(
        f"{p.name} {'today' if d == 0 else f'in {d} days'} ({speak_birthday(p.birthday)})" for d, p in upcoming
    ) + "."


def _action_add_pet(context: AppContext, arguments: dict) -> str:
    """Assistant tool `add_pet`: adds a pet (species, birthday). Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    name = str(arguments.get("name", "") or "").strip()
    if not name:
        return "What's your pet's name?"
    birthday = parse_birthday(arguments.get("birthday", "")) or ""
    pet = context.relationships.add_pet(name=name, species=str(arguments.get("species", "") or "").strip(), birthday=birthday)
    kind = f" the {pet.species.lower()}" if pet.species else ""
    return f"Added {pet.name}{kind} to Pets."


def _action_update_pet(context: AppContext, arguments: dict) -> str:
    """Assistant tool `update_pet`: saves what was said about a pet (species, birthday, a medical note, a note). Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    pet, error = _find_pet(context, str(arguments.get("name", "")))
    if error:
        return error
    fields, said = {}, []
    species = str(arguments.get("species", "") or "").strip()
    if species:
        fields["species"] = species
        said.append(species)
    if arguments.get("birthday"):
        birthday = parse_birthday(arguments["birthday"])
        if birthday:
            fields["birthday"] = birthday
            said.append(f"birthday {speak_birthday(birthday)}")
    medical = str(arguments.get("medical_note", "") or "").strip()
    if medical:
        fields["medical_notes"] = _append_line(pet.medical_notes, medical, dated=True)
        said.append(f"medical: {medical}")
    note = str(arguments.get("note", "") or "").strip()
    if note:
        fields["notes"] = _append_line(pet.notes, note, dated=True)
        said.append(f"note: {note}")
    if not fields:
        return f"What should I record for {pet.name}?"
    context.relationships.update_pet(pet.pet_id, **fields)
    return f"Updated {pet.name}: {'; '.join(said)}."


def _action_get_pet(context: AppContext, arguments: dict) -> str:
    """Assistant tool `get_pet`: what MIA knows about a pet. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    pet, error = _find_pet(context, str(arguments.get("name", "")))
    if error:
        return error
    reply = pet.name + (f" ({pet.species})" if pet.species else "")
    if pet.birthday:
        reply += f", birthday {speak_birthday(pet.birthday)}"
    reply += "."
    if pet.medical_notes.strip():
        reply += f" Medical: {' / '.join(pet.medical_notes.strip().splitlines()[-3:])}."
    if pet.notes.strip():
        reply += f" Notes: {' / '.join(pet.notes.strip().splitlines()[-3:])}"
    return reply


# ---------------------------------------------------------------------------
# Household routines (recurring missions in the "Household" category)
# ---------------------------------------------------------------------------


def _household_templates(context: AppContext) -> list:
    """The active household routines (recurring-mission templates in the Household category)."""
    if context.recurring_missions is None:
        return []
    return [t for t in context.recurring_missions.all_templates() if t.category == "Household" and t.active]


def _action_list_household_routines(context: AppContext, arguments: dict) -> str:
    """Assistant tool `list_household_routines`: the active household routines with this period's progress and streaks, and how many are done. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    templates = _household_templates(context)
    if not templates:
        return "You don't have any household routines yet. Want me to set one up, like laundry twice a week?"
    today = date.today()
    lines, done = [], 0
    for t in templates:
        mission, _ = context.recurring_missions.ensure_current_missions(t, today)
        streak = context.recurring_missions.current_streak_for_template(t.template_id, today)
        period = "this week" if t.recurrence == "weekly" else "today"
        if mission.objectives:
            o = mission.objectives[0]
            complete = o.progress >= o.target
            done += complete
            status = "done" if complete else f"{o.progress:g} of {o.target:g}"
        else:
            status = "no goal"
        streak_text = f", {streak}-{'week' if t.recurrence == 'weekly' else 'day'} streak" if streak else ""
        lines.append(f"{t.name} {period}: {status}{streak_text}")
    return f"{done} of {len(templates)} routines done. " + "; ".join(lines) + "."


def _action_log_household_routine(context: AppContext, arguments: dict) -> str:
    """Assistant tool `log_household_routine`: counts a household routine ("did the laundry") toward this period's mission and says when it's done
    for the day or week. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes.
    """
    template, error = resolve_by_name(_household_templates(context), str(arguments.get("routine", "")), lambda t: t.name, "household routine")
    if error:
        return error
    amount = _num(arguments.get("amount"), 1.0) or 1.0
    mission, _ = context.recurring_missions.ensure_current_missions(template, date.today())
    if not mission.objectives:
        return f"{template.name} doesn't have a goal to count toward."
    context.missions.increment_tally(mission.mission_id, 0, delta=amount)
    objective = context.missions.get_mission(mission.mission_id).objectives[0]
    if objective.progress >= objective.target:
        return f"{template.name}: {objective.progress:g} of {objective.target:g}. That's done for {'the week' if template.recurrence == 'weekly' else 'today'}!"
    return f"{template.name}: {objective.progress:g} of {objective.target:g}."


def _action_add_household_routine(context: AppContext, arguments: dict) -> str:
    """Assistant tool `add_household_routine`: sets up a household routine, so many times a day or a week, with a streak (core/household_routines.add_routine, the same as the Household screen's Add). Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    from core.household_routines import add_routine

    recurrence = "weekly" if str(arguments.get("recurrence", "")).strip().lower().startswith("week") else "daily"
    target = max(1.0, _num(arguments.get("times"), 1.0) or 1.0)
    try:
        name = add_routine(context, arguments.get("name", ""), target, "week" if recurrence == "weekly" else "day").name
    except ValueError as problem:
        return str(problem)
    per = "a week" if recurrence == "weekly" else "a day"
    return f"Added {name}: {target:g} time{'s' if target != 1 else ''} {per}. I'll track your streak."


# ---------------------------------------------------------------------------
# Classroom
# ---------------------------------------------------------------------------


def _all_courses(context: AppContext) -> list:
    """Every Classroom course, across subjects."""
    return [c for s in context.classroom.all_subjects() for c in context.classroom.courses_for_subject(s.subject_id)]


def _all_lessons(context: AppContext) -> list:
    """Every Classroom lesson, across courses."""
    return [l for c in _all_courses(context) for l in context.classroom.lessons_for_course(c.course_id)]


def _action_add_course(context: AppContext, arguments: dict) -> str:
    """Assistant tool `add_course`: adds a Classroom course under a subject (making the subject when it's new), with its lessons. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    subject_name = str(arguments.get("subject", "") or "").strip()
    course_name = str(arguments.get("course", "") or "").strip()
    if not subject_name or not course_name:
        return "What subject is it under, and what's the course called?"
    subject = next((s for s in context.classroom.all_subjects() if s.name.lower() == subject_name.lower()), None)
    new_subject = subject is None
    if new_subject:
        subject = context.classroom.add_subject(subject_name)
    course = context.classroom.add_course(subject.subject_id, course_name, description=str(arguments.get("description", "") or ""))
    lessons = _as_list(arguments.get("lessons"))
    for lesson in lessons:
        context.classroom.add_lesson(course.course_id, lesson)
    tail = f" with {len(lessons)} lessons" if lessons else ""
    return f"Added the course {course.name}{tail} under {'new subject ' if new_subject else ''}{subject.name}."


def _action_add_lesson(context: AppContext, arguments: dict) -> str:
    """Assistant tool `add_lesson`: adds lessons to a course. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    course, error = resolve_by_name(_all_courses(context), str(arguments.get("course", "")), lambda c: c.name, "course")
    if error:
        return error
    names = _as_list(arguments.get("lessons")) or _as_list(arguments.get("lesson"))
    if not names:
        return f"What lesson should I add to {course.name}?"
    for name in names:
        context.classroom.add_lesson(course.course_id, name, notes=str(arguments.get("notes", "") or ""))
    return f"Added {', '.join(names)} to {course.name}."


def _action_complete_lesson(context: AppContext, arguments: dict) -> str:
    """Assistant tool `complete_lesson`: marks an unfinished lesson done (its skill XP is granted once) and says the course's progress. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    lessons = [l for l in _all_lessons(context) if not l.completed]
    lesson, error = resolve_by_name(lessons, str(arguments.get("lesson", "")), lambda l: l.name, "unfinished lesson")
    if error:
        return error
    context.classroom.update_lesson(lesson.lesson_id, completed=True)
    done, total = context.classroom.course_completion(lesson.course_id)
    course = context.classroom.get_course(lesson.course_id)
    return f"Nice, {lesson.name} is done. {course.name}: {done} of {total} lessons complete."


def _action_add_lesson_notes(context: AppContext, arguments: dict) -> str:
    """Assistant tool `add_lesson_notes`: adds a line to a lesson's notes. Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    lesson, error = resolve_by_name(_all_lessons(context), str(arguments.get("lesson", "")), lambda l: l.name, "lesson")
    if error:
        return error
    text = str(arguments.get("notes", "") or "").strip()
    if not text:
        return f"What should I add to your notes for {lesson.name}?"
    context.classroom.update_lesson(lesson.lesson_id, notes=_append_line(lesson.notes, text))
    return f"Added to your {lesson.name} notes."


def _action_set_lesson_skill(context: AppContext, arguments: dict) -> str:
    """Assistant tool `set_lesson_skill`: the skill a lesson trains and its XP, through the Classroom screen's
    `lesson.skill` action ("bead on plate trains welding, 20 XP"). Returns the sentence to say back; an unclear name
    is asked about, nothing changes."""
    from core.actions import ACTION_TYPES, ActionError

    lesson, error = resolve_by_name(_all_lessons(context), str(arguments.get("lesson", "")), lambda l: l.name, "lesson")
    if error:
        return error
    skills = getattr(context, "skills", None)
    words = str(arguments.get("skill", "") or "").strip()
    skill_id = ""
    if words and words.lower() not in ("none", "nothing", "no skill"):
        if skills is None:
            return "Skills aren't on this MIA."
        skill, error = resolve_by_name(skills.all_skills(), words, lambda k: k.name, "skill")
        if error:
            return error
        skill_id = skill.skill_id
    params = {"lesson_id": lesson.lesson_id, "skill_id": skill_id, "xp": arguments.get("xp") or 10}
    try:
        ACTION_TYPES["lesson.skill"].describe(context, params)
        return ACTION_TYPES["lesson.skill"].execute(context, params)
    except ActionError as problem:
        return str(problem)


def _action_get_lesson_notes(context: AppContext, arguments: dict) -> str:
    """Assistant tool `get_lesson_notes`: reads back a lesson's notes (what the Classroom screen shows under it).
    Returns the sentence to say back; an unclear or ambiguous name is asked about."""
    lesson, error = resolve_by_name(_all_lessons(context), str(arguments.get("lesson", "")), lambda l: l.name, "lesson")
    if error:
        return error
    lines = [line.strip() for line in lesson.notes.splitlines() if line.strip()]
    if not lines:
        return f"There are no notes on {lesson.name} yet."
    return f"Your notes for {lesson.name}: " + " / ".join(lines)


def _action_get_learning_progress(context: AppContext, arguments: dict) -> str:
    """Assistant tool `get_learning_progress`: each subject's lessons done and the next one to do (or one subject's). Returns the sentence to say back; an unclear or ambiguous name is asked about, nothing changes."""
    subjects = context.classroom.all_subjects()
    if not subjects:
        return "You haven't set up any subjects yet. Tell me what you want to learn and I'll add a course."
    query = str(arguments.get("subject", "") or "").strip()
    if query:
        subject, error = resolve_by_name(subjects, query, lambda s: s.name, "subject")
        if error:
            return error
        subjects = [subject]
    parts = []
    for s in subjects:
        done, total = context.classroom.subject_completion(s.subject_id)
        courses = context.classroom.courses_for_subject(s.subject_id)
        nxt = next((l.name for c in courses for l in context.classroom.lessons_for_course(c.course_id) if not l.completed), None)
        parts.append(f"{s.name}: {done} of {total} lessons" + (f", next up {nxt}" if nxt else ""))
    return "; ".join(parts) + "."


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------


def register_life_actions(registry: AssistantActionRegistry) -> None:
    # -- workout -------------------------------------------------------------
    """Registers every tool above with the Assistant's registry, with descriptions, parameters and trigger
    phrases (update_person takes a phone number, sweep 257), plus each domain's everyday words (a workout's include cardio and lifts said plainly: "I ran 3 miles",
    "I benched 185"; never bare "miles" or "cycling", the truck's mileage and the fish tank's cycle; a personal record
    by a lift, a time or a distance, never a bare "my best", which is in "my best customers") and the names of the person's own records (exercises, people, pets, routines, courses and
    lessons).
    Where the live model picked a neighbouring tool (2026-11-24), a description names the one to use instead
    (list_inventory and list_materials, list_trips and get_trip_route...). A catch-up with someone ("I called Sarah")
    is caught_up_with (sweep 190), the screen's "Caught up" as a tool.
    add_course is reached by "add a course" and "i want to learn", no longer "learn about", which builds a course
    from her offline library (learn_about, core/library_course.py).
    get_workout_summary is reached by "how's my training going?" too, its subjects the training words.
    """
    registry.register(AssistantAction(
        name="log_workout", domain="workout",
        description="Log a workout the user did. Each exercise as a line like '3x10 squats at 185' or '20 push-ups'; cardio like 'ran 3 miles' is kept as a note.",
        parameters=_obj({
            "exercises": _list("Exercise lines, e.g. ['3x10 squats at 185', '3x8 bench at 155']."),
            "duration_minutes": _n("Total minutes, if mentioned."), "notes": _s("Anything else they said about it."),
            "date": _s("YYYY-MM-DD if not today."),
        }, ["exercises"]),
        handler=_action_log_workout,
        trigger_phrases=("log my workout", "log a workout", "i worked out", "just worked out", "did my workout", "i lifted",
                         # "ran" with a distance, never "I ran out of milk"
                         *(f"ran {n}" for n in range(1, 10)), "ran a mile", "ran a 5k", "i jogged", "i biked",
                         *(f"walked {n}" for n in range(1, 10)), "walked a mile"),
    ))
    registry.register(AssistantAction(
        name="get_workout_summary", domain="workout",
        description="How many workouts this week and what the last one was.",
        parameters=_NO_PARAMS, handler=_action_get_workout_summary,
        # and the everyday ways (live check through the whole turn, 2026-11-25: "how's my training going this
        # week?" reached nothing and the model said the question back)
        trigger_phrases=("my workouts", "workouts this week", "when did i last work out", "last workout",
                         "my training", "training going", "training this week", "workouts going",
                         "how much have i worked out", "have i worked out"),
        subjects=("training", "workout", "worked out", "exercise"),  # what the question is about, for named_action
    ))
    registry.register(AssistantAction(
        name="get_personal_record", domain="workout",
        description="The user's personal record (heaviest set) for one exercise.",
        parameters=_obj({"exercise": _s("The exercise, e.g. 'squat'.")}, ["exercise"]),
        handler=_action_get_personal_record,
        # "my best" alone was in "my best customers" and "my best friend": only a lift, a time or a distance
        trigger_phrases=("personal record", "my pr ", "my pr?", "my pr.", "max on", "my best lift", "my best time",
                         "my best mile", "my best run", "my best squat", "my best bench", "my best deadlift",
                         "my best press", "my best set", "my best pull", "my best push", "my best 5k",
                         "my best workout", "my best weight", "my best distance", "my best pace", "my best on"),
    ))
    registry.register_domain_keywords("workout", (
        "workout", "workouts", "worked out", "reps", "squats", "squat", "bench press", "deadlift", "deadlifts",
        "push-ups", "pushups", "pull-ups", "pullups", "curls", "gym",
        # cardio and lifts said the everyday way ("I ran 3 miles", "did 45 minutes on the bike", "I benched 185")
        "jogged", "biked", "on the bike", "went cycling", "went running", "went for a run", "rowing", "laps",
        "benched", "bench pressed",
    ))
    registry.register_entity_names("workout", lambda ctx: [e.name for e in ctx.workout.all_exercises()] if ctx.workout else [])

    # -- people & pets -------------------------------------------------------
    registry.register(AssistantAction(
        name="add_person", domain="relationships",
        description="Add someone the user knows to People (family, friends, coworkers).",
        parameters=_obj({
            "name": _s("Their name."), "relationship": _s("e.g. Sister, Best friend, Coworker."),
            "birthday": _s("e.g. 'March 3' or YYYY-MM-DD."), "note": _s("Anything else the user said about them."),
            "email": _s("Their email address, if given."),
        }, ["name"]),
        handler=_action_add_person,
        trigger_phrases=("add a person", "add someone", "add my sister", "add my brother", "add my friend", "add my mom", "add my dad"),
    ))
    registry.register(AssistantAction(
        name="update_person", domain="relationships",
        description=("Remember something about a person (not a pet): their birthday, relationship, email address, "
                     "something they like, a gift idea ('Sarah would love a cast iron skillet'), or a dated note "
                     "(e.g. 'Sarah got a new job')."),
        parameters=_obj({
            "name": _s("The person."), "relationship": _s("Relationship, if stated."), "birthday": _s("Birthday, if stated."),
            "favorite_thing": _s("Something they like."), "gift_idea": _s("A gift idea for them."), "note": _s("Any other news or memory."),
            "email": _s("Their email address, if given."), "phone": _s("Their phone number, if given."),
        }, ["name"]),
        handler=_action_update_person,
        trigger_phrases=("'s birthday is", "birthday is on", "gift idea", "would love", "email address is",
                         "'s email is", "email is", "'s number is", "'s phone number is"),
    ))
    registry.register(AssistantAction(
        name="get_person", domain="relationships",
        description="Everything MIA knows about a person: relationship, birthday, likes, gift ideas, notes.",
        parameters=_obj({"name": _s("The person.")}, ["name"]),
        handler=_action_get_person,
        trigger_phrases=("gift ideas for", "what does she like", "what does he like"),
    ))
    registry.register(AssistantAction(
        name="caught_up_with", domain="relationships",
        description="He called, saw, texted or talked to someone he knows: their last contact becomes today.",
        parameters=_obj({"name": _s("The person.")}, ["name"]),
        handler=_action_caught_up_with,
        trigger_phrases=("caught up with", "talked to", "i called"),
    ))
    registry.register(AssistantAction(
        name="list_upcoming_birthdays", domain="relationships",
        description="Birthdays coming up soon among the people the user knows.",
        parameters=_obj({"within_days": _n("How far ahead to look (default 60).")}, []),
        handler=_action_list_upcoming_birthdays,
        trigger_phrases=("upcoming birthdays", "birthdays coming up", "whose birthday", "any birthdays"),
    ))
    registry.register(AssistantAction(
        name="add_pet", domain="relationships", description="Add a pet.",
        parameters=_obj({"name": _s("Pet's name."), "species": _s("Dog, cat, etc."), "birthday": _s("Birthday or adoption date.")}, ["name"]),
        handler=_action_add_pet,
        trigger_phrases=("add a pet", "new pet", "we got a puppy", "we got a kitten", "adopted a"),
    ))
    registry.register(AssistantAction(
        name="update_pet", domain="relationships",
        description="Record something about a pet: a vet visit or medical note (dated), species, birthday, or another note.",
        parameters=_obj({
            "name": _s("The pet."), "medical_note": _s("Vet visit, medication, vaccine, symptom."),
            "note": _s("Other news."), "species": _s("Species."), "birthday": _s("Birthday."),
        }, ["name"]),
        handler=_action_update_pet,
        trigger_phrases=("to the vet", "vet visit", "vaccin", "medication"),
    ))
    registry.register(AssistantAction(
        name="get_pet", domain="relationships", description=("Everything MIA knows about one of the user's pets (an "
                                                             "animal), including medical history. Not for people."),
        parameters=_obj({"name": _s("The pet.")}, ["name"]), handler=_action_get_pet,
        trigger_phrases=("last vet", "medical history",),
    ))
    # Not "dog"/"cat"/"pet": "what's a good name for a dog?" is small talk. Pets are matched by name.
    registry.register_domain_keywords("relationships", ("birthday", "birthdays", "vet", "pets"))
    registry.register_entity_names("relationships", lambda ctx: (
        [p.name for p in ctx.relationships.all_people()] + [p.name for p in ctx.relationships.all_pets()]
    ) if ctx.relationships else [])

    # -- household routines --------------------------------------------------
    registry.register(AssistantAction(
        name="list_household_routines", domain="household",
        description="Today's/this week's household routines (laundry, dishes, chores): progress and streaks.",
        parameters=_NO_PARAMS, handler=_action_list_household_routines,
        trigger_phrases=("my chores", "household routines", "chores today", "what chores", "routines today"),
        subjects=("chore",),
    ))
    registry.register(AssistantAction(
        name="log_household_routine", domain="household",
        description="Count progress on a household routine the user did (e.g. did a load of laundry, did the dishes).",
        parameters=_obj({"routine": _s("The routine, in the user's words, e.g. 'laundry'."), "amount": _n("How many times (default 1).")}, ["routine"]),
        handler=_action_log_household_routine,
        trigger_phrases=("did the dishes", "did a load", "did laundry", "did the laundry", "finished the chores", "did my chores"),
    ))
    registry.register(AssistantAction(
        name="add_household_routine", domain="household",
        description="Set up a new recurring household routine with a daily or weekly goal and a streak (e.g. laundry twice a week).",
        parameters=_obj({
            "name": _s("Routine name, e.g. 'Laundry'."), "times": _n("How many times per period."),
            "recurrence": _s("daily or weekly."),
        }, ["name"]),
        handler=_action_add_household_routine,
        trigger_phrases=("add a chore", "add a routine", "new routine", "new chore", "track my chores"),
    ))
    registry.register_domain_keywords("household", ("chore", "chores", "laundry", "dishes", "vacuum", "vacuumed"))
    registry.register_entity_names("household", lambda ctx: [t.name for t in _household_templates(ctx)])

    # -- classroom -----------------------------------------------------------
    registry.register(AssistantAction(
        name="add_course", domain="classroom",
        description="Add a course to Classroom under a subject (creating the subject if new), optionally with its lessons.",
        parameters=_obj({
            "subject": _s("e.g. 'Electrical'."), "course": _s("e.g. 'Residential Wiring Basics'."),
            "description": _s("Optional."), "lessons": _list("Optional lesson names in order."),
        }, ["subject", "course"]),
        handler=_action_add_course,
        # "learn about X" builds a course from her library (learn_about); this one adds his own course by name
        trigger_phrases=("add a course", "new course", "start a course", "i want to learn"),
    ))
    registry.register(AssistantAction(
        name="add_lesson", domain="classroom", description="Add lesson(s) to an existing Classroom course.",
        parameters=_obj({"course": _s("The course."), "lessons": _list("Lesson names."), "notes": _s("Optional notes.")}, ["course", "lessons"]),
        handler=_action_add_lesson,
        trigger_phrases=("add a lesson", "new lesson"),
    ))
    registry.register(AssistantAction(
        name="complete_lesson", domain="classroom", description="Mark a Classroom lesson finished.",
        parameters=_obj({"lesson": _s("The lesson, in the user's words.")}, ["lesson"]),
        handler=_action_complete_lesson,
        trigger_phrases=("finished the lesson", "finished lesson", "done with the lesson", "completed the lesson", "finished my lesson"),
    ))
    registry.register(AssistantAction(
        name="add_lesson_notes", domain="classroom", description="Add what the user learned to a lesson's notes.",
        parameters=_obj({"lesson": _s("The lesson."), "notes": _s("What to add.")}, ["lesson", "notes"]),
        handler=_action_add_lesson_notes,
        trigger_phrases=("add to my notes for", "lesson notes", "i learned that"),
    ))
    registry.register(AssistantAction(
        name="set_lesson_skill", domain="classroom",
        description="Set the skill a Classroom lesson trains and the XP it gives when done (or no skill).",
        parameters=_obj({"lesson": _s("The lesson."), "skill": _s("The skill, or 'none'."),
                         "xp": {"type": "integer", "description": "XP when it's done, 1 to 100 (10 if not said)."}},
                        ["lesson", "skill"]),
        handler=_action_set_lesson_skill,
        trigger_phrases=("lesson trains", "trains my", "xp for the lesson", "lesson gives"),
    ))
    registry.register(AssistantAction(
        name="get_lesson_notes", domain="classroom", description="Read back the notes on a Classroom lesson.",
        parameters=_obj({"lesson": _s("The lesson, in the user's words.")}, ["lesson"]),
        handler=_action_get_lesson_notes,
        trigger_phrases=("my notes for", "my notes on", "read my lesson notes", "what did i learn in"),
    ))
    registry.register(AssistantAction(
        name="get_learning_progress", domain="classroom", description="Progress through Classroom subjects and what's next.",
        parameters=_obj({"subject": _s("Optional subject.")}, []),
        handler=_action_get_learning_progress,
        trigger_phrases=("learning progress", "what am i learning", "my courses", "next lesson", "how far am i in"),
    ))
    # Not "course": "of course" is everywhere.
    registry.register_domain_keywords("classroom", ("classroom", "courses", "lesson", "lessons", "studying"))
    registry.register_entity_names("classroom", lambda ctx: (
        [s.name for s in ctx.classroom.all_subjects()] + [c.name for c in _all_courses(ctx)] + [l.name for l in _all_lessons(ctx)]
    ) if ctx.classroom else [])
