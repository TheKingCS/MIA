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

He writes to her as he'd talk ("Also add that I start my welding class that day"): each sentence is its own thing, "that day"
is the day of the thing before, and the title is what it is ("Start Welding Class"), not the sentence (`name_it`).
Something added "to my habits" (or "make ... a habit") repeats daily without his saying "every day" (`as_habit`).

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


_SAME_DAY = re.compile(r"\b(?:on\s+)?(?:that|(?:the\s+)?same)\s+(?P<part>day|morning|afternoon|evening|night)\b", re.I)
_LISTS = (r"(?:plans?|planner|calendar|schedule|agenda|day|to-?\s?do(?:\s+list)?|task\s+list|tasks?|missions?|list)"
          r"(?![\w'-])")
_ONTO = re.compile(rf"\s*\b(?:to|on|onto|in|into)\s+(?:my|the|our)\s+{_LISTS}(?:\s+(?:for|that)\b)?", re.I)
_DAYS_LIST = re.compile(rf"\b(?:to|on|onto|in|into|for)\s+(?P<day>today|tomorrow|{_WEEKDAY})'s\s+{_LISTS}", re.I)
_SAID_TO_HER = re.compile(
    r"^(?:(?:and|also|plus|oh|ok|okay|hey|mia|please|so|then|after that|(?:can|could|would|will) you)\b[\s,]*)+"
    r"(?=\S|$)", re.I)
_REMIND = re.compile(r"^(?:remind me(?:\s+(?:to|about|that|of))?|remember(?:\s+(?:to|that))?|"
                     r"(?:don't|do not) (?:let me )?forget(?:\s+(?:to|about|that))?|"
                     r"make sure(?:\s+(?:to|that))?)\s+", re.I)
_MUST = re.compile(r"^(?:i|we)(?:'ve|'d|'ll)?\s+(?:(?:need|have|want|got|plan|hope|like)\s+to|have got to|would like to|"
                   r"gotta|should|must|will(?!\s+be\b)|can't forget to|am (?:planning|supposed|hoping|trying) to)\s+|"
                   r"^(?:i'm|we're|we are) (?:planning|supposed|hoping|trying) to\s+|"
                   r"^(?:i|we)'ll\s+(?!be\b)", re.I)
_BEING = r"^(?:i'm|i am|we're|we are|(?:i|we)(?:'ll| will) be)\s+"
_A = r"(?:a|an|the|my|our|some)\b"
_OWN_WORDS = re.compile(r"^(?:i|we)\s+(?!(?:am|are|was|were|can|can't|cannot|don't|do|did|didn't|might|may|think|"
                        r"won't|would|could|had|hope|wish)\b)(?=[a-z])", re.I)
_SMALL = {"a", "an", "the", "and", "or", "but", "nor", "of", "on", "in", "at", "to", "for", "from", "by", "with", "as",
          "x"}
# A period after one of these doesn't end the sentence.
_SHORTENED = re.compile(r"(?:^|[\s(])(?:dr|mr|mrs|ms|st|jr|sr|vs|ft|no|approx|jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|"
                        r"dec|[a-z])$", re.I)
_ONE_HABIT = r"(?:(?:new|daily|everyday)\s+)*habits?"
_HABIT = _ONE_HABIT + r"(?:\s+(?:list|tracker))?"
_MINE = r"(?:my|the|our|an?)"
_KEEP = r"(?:add|put|include|start|track)"
_WHEN = r"(?:\s+(?:for|at|by|around|on|every|each|daily|starting|from|in the|today|tonight|tomorrow|next|this|please)\b.*)?"
_HABIT_ASKS = tuple(re.compile(p, re.I) for p in (
    rf"^{_KEEP}\s+(?P<what>.+?)\s+(?:(?:to|onto|on|in|into|as)\s+{_MINE}|to)\s+{_HABIT}(?P<when>{_WHEN})$",
    rf"^{_KEEP}\s+(?:to|on|onto|in)\s+{_MINE}\s+{_HABIT}\s*[:-]?\s+(?:to\s+)?(?P<what>.+)$",
    rf"^make\s+(?!(?:it|this|that)\b)(?P<what>.+?)\s+(?:into\s+)?an?\s+{_HABIT}(?P<when>{_WHEN})$",
    rf"^(?:{_KEEP}|create|make|set up|begin|build)\s+(?:it\s+)?{_MINE}\s+{_ONE_HABIT}\s*(?::|(?:to|of|for|called|named)\b)"
    r"\s*(?P<what>.+)$",
    rf"^(?:{_MINE}\s+)?{_HABIT}\s*:\s*(?P<what>.+)$",
    r"^(?:a\s+)?new\s+(?:daily\s+)?habit\s+(?:to|of)\s+(?P<what>.+)$"))
_HABITS_AHEAD = re.compile(r"\bhabits\s*:(?P<list>[^.!?;\n]*)", re.I)
_HALF_DAY = re.compile(r"(?:\d|\s)[ap]\.?m$", re.I)


def _sentences(text: str) -> list[str]:
    """Pure logic. The text's sentences. "Dr. Lee" and "Jan. 9" stay whole, and so does "8 a.m. Monday"."""
    out, start = [], 0
    for end in re.finditer(r"\s*[.!?]+(?:\s+|$)", text):
        before, after = text[start:end.start()], text[end.end():]
        if end.group().strip() == ".":
            if _SHORTENED.search(before):
                continue
            if _HALF_DAY.search(before) and (not after[:1].isupper() or _DAY.match(after)):
                continue
        out.append(before)
        start = end.end()
    return out + [text[start:]]


def _starts_another(held: str, piece: str) -> bool:
    """Pure logic. Whether what follows an "and" is its own thing: after something with its time or day, or when a new
    "I ..." or "add ..." follows one ("I have a dentist visit and I need to get feed"). "Sam and I" stays together."""
    if not re.search(r"[a-z]", piece, re.I):
        return False
    speaks = r"^\s*(?:also\b|remind me\b|(?:i|we)(?:'\w+)?\s)"
    if re.match(r"\s*(?:i|we)\b", piece, re.I) and len(_DAY.sub(" ", held).split()) < 2 \
            and not any(m.end() == len(held.rstrip()) for m in _DAY.finditer(held)):
        return False  # "tomorrow Sam and I ..."; "haircut tomorrow and I ..." has ended with its day
    if _TIME.search(held) or _DAY.search(held) or _SAME_DAY.search(held):
        return True
    if re.match(r"\s*add\b", piece, re.I):
        return bool(_ONTO.search(piece) or _DAYS_LIST.search(piece))
    return bool(re.match(speaks, piece, re.I) and re.match(speaks + r"|^\s*add\b", held, re.I))


def _pieces(text: str) -> list[tuple[str, str]]:
    """Pure logic. (words, joined) for each separate thing (see `split`); `joined` is "then" or "and" when that word ties
    it to the thing before, else ""."""
    out: list[tuple[str, str]] = []
    also = r"\b(?:and|plus)\s+also\b|(?<!\bi )(?<!\bwe )\balso\s+(?=(?:add|put|remind|i|i'm|i've|we)\b)"
    cut = re.compile(rf"([,;\n]+|\b(?:and\s+)?(?:then|after that)\b|{also})", re.I)
    for sentence in _sentences(text or ""):
        joined = ""
        for k, part in enumerate(cut.split(sentence)):
            if k % 2:  # what stood between two parts
                joined = "then" if re.search(r"then|after that", part, re.I) else joined
                continue
            if not part.strip(" ."):
                continue  # ", then": the comma leaves nothing between
            held, *more = re.split(r"\s+and\s+", part, flags=re.I)
            for piece in more:
                if _starts_another(held, piece):
                    out.append((held, joined))
                    held, joined = piece, "and"
                else:
                    held = f"{held} and {piece}"
            out.append((held, joined))
            joined = ""
    tidy = [(re.sub(r"^\s*and\s+", "", p, flags=re.I).strip(" ."), joined) for p, joined in out]
    return [(p, joined) for p, joined in tidy if p][:MAX_THINGS]


def split(text: str) -> list[str]:
    """Pure logic. The line's separate things: at the end of a sentence, commas, semicolons, new lines, "then" and "also
    add"; at "and" only where another thing starts (`_starts_another`), so "buy milk and eggs" stays one."""
    return [words for words, _joined in _pieces(text)]


def _says_day(words: str) -> bool:
    """Pure logic. Whether the words name a day of their own (a repeat counts: it has its own days)."""
    return any(p.search(words) for p in (_DAY, _SAME_DAY, _PART, _DAILY, _WEEKLY, _DAYS_LIST))


def as_habit(words: str) -> Optional[str]:
    """Pure logic. The thing itself when he asks for it as a habit ("add work on MIA for 30 minutes to my habits", "make
    reading a habit", "new habit: stretch"), its day and time words kept; None when he doesn't."""
    said = _MUST.sub("", _SAID_TO_HER.sub("", " ".join(words.split())))
    said = re.sub(r"[\s,]+please$", "", said, flags=re.I)
    for ask in _HABIT_ASKS:
        found = ask.match(said.strip(" ,"))
        if found:
            return f"{found.group('what')} {found.groupdict().get('when') or ''}".strip()
    return None


def _habits_in(parts: list[str]) -> dict[int, str]:
    """Pure logic. Which of the line's things are habits, by number, with the asking taken out. "Add read, stretch to
    my habits" is both: a thing ending "to my habits" with no "add" of its own takes the ones back to the "add"."""
    out = {n: said for n, said in enumerate(map(as_habit, parts)) if said}
    for n, part in enumerate(parts):
        last = None if n in out else as_habit(f"add {part}")
        if last is None:
            continue
        first = next((k for k in range(n - 1, -1, -1) if k in out or re.match(r"(?:add|put)\b", parts[k], re.I)), None)
        if first is None or first in out or _ONTO.search(parts[first]):
            continue
        out[n] = last
        for k in range(first, n):
            out[k] = re.sub(r"^(?:add|put)\s+", "", parts[k], flags=re.I)
    return out


def _title_case(words: str) -> str:
    """Pure logic. "seed sale and tool swap" as "Seed Sale and Tool Swap"; a word with its own capitals (MIA,
    iPhone), an address or a number stays as he wrote it."""
    out = []
    for n, word in enumerate(words.split()):
        plain = word.islower() and not re.search(r"\w[.@/]\w", word)
        if plain and (n == 0 or word not in _SMALL):
            word = re.sub(r"[^\W\d_]", lambda m: m.group().upper(), word, count=1) if not word[0].isdigit() else word
        out.append(word)
    return " ".join(out)


def name_it(words: str) -> str:
    """Pure logic. What a thing is called, from how he said it (its day and time already out): the asking ("add ... to my
    plan", "remind me to") and the "I am getting" go, so "I am getting new gutters on my shed" is "New Gutters for
    Shed". Words that fit no rule are kept, never guessed at. "" when nothing is left to call it."""
    said = _SAID_TO_HER.sub("", " ".join(words.split()).strip(" -:.,"))
    asked = re.match(r"(?:add|put|schedule|write down|note)\b\s*", said, re.I)
    if asked:
        rest, onto = said[asked.end():], _ONTO.search(said)
        if onto:
            rest = f"{said[asked.end():max(onto.start(), asked.end())]} {said[onto.end():]}"
        noun = r"^(?:(?:an?|the)\s+(?:new\s+)?(?:event|task|reminder|mission)\s+(?:for|to|that|called)|that)\s+"
        # "add oil to the truck" and "schedule a vet visit" are jobs themselves
        if onto or re.match(noun, rest, re.I) or (
                asked.group().strip().lower() == "add" and not re.search(r"\b(?:to|in|into|on)\s+(?:the|my|our)\b", rest, re.I)):
            said = re.sub(noun, "", rest.strip(), flags=re.I)
    said = _REMIND.sub("", _SAID_TO_HER.sub("", said.strip()))
    said = re.sub(r"^((?:i|we)(?:'m|'re|'ve|'ll| am| are)?)\s+(?:also|just|really)\s+", r"\1 ", said, flags=re.I)

    going = re.match(_BEING + r"going to\s+", said, re.I)
    getting = re.match(_BEING + rf"(?:getting|having)\s+(?={_A}|new\b|\d)", said, re.I)
    being = re.match(_BEING + r"(?=[a-z]+ing\b)", said, re.I)
    having = re.match(r"^(?:(?:i|we) have(?: got)?|(?:i|we)'ve got|(?:i|we) got(?=\s+(?:an?|my|some)\b)|there(?:'s| is| are))\s+(?!to\b)", said, re.I)
    if _MUST.match(said):
        said = _MUST.sub("", said)
    elif going:
        said = said[going.end():]
        said = f"go to {said}" if re.match(_A, said, re.I) else said
    elif getting:
        said = re.sub(r"\bon (?:my|our|the)\s+", "for ", said[getting.end():], flags=re.I)
    elif being:
        said = re.sub(r"^starting\b", "start", said[being.end():], flags=re.I)
    elif having:
        said = said[having.end():]
    else:
        said = _OWN_WORDS.sub("", said)
    if getting or having:
        said = re.sub(rf"^{_A}\s+", "", said, flags=re.I)
    said = re.sub(r"^(?:an?|my|our)\s+", "", said, flags=re.I)
    said = re.sub(r"\b(?:my|our)\s+(?!own\b)", "", said, flags=re.I)
    said = re.sub(r"(?:\s+(?:at|on|by|for|around|is|are))+$", "", said.strip(" -:.,"), flags=re.I)
    return _title_case(said) if re.search(r"[^\W_]", said) else ""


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


def _read_one(words: str, now: datetime, flipped: bool, lead: Optional[date],
              before: Optional[date] = None, habit: bool = False) -> Optional[dict]:
    """Pure logic. One thing: its day, time, repeat and length taken out of the words, and what's left named
    (`name_it`). `before` is the day of the thing before it, for "that day". A `habit` with no repeat said is daily, from
    the day said or today. None when nothing is left to call it."""
    words = _DAYS_LIST.sub(lambda m: f" {m.group('day')} ", words)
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
    found = _SAME_DAY.search(rest) if before else None
    if found:
        day, part = before, found.group("part").lower().replace("day", "")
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
    if habit and not repeats:
        repeats, day = "daily", day or today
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
    title = name_it(rest)
    if not title:
        return None
    kind = "event" if day is not None else "mission"
    from core.calendar_view import day_label

    chips = [{"daily": "Every Day", "weekly": f"Every {day:%A}" if day else ""}.get(repeats)
             or (day_label(day, today) if day else "Mission")]
    if time:
        chips.append(clock_text(time) + ("?" if guessed else ""))
    if minutes:
        chips.append(f"{minutes} min")
    return {"title": title[:120], "date": day.isoformat() if day else "", "time": time, "guessed": guessed,
            "repeats": repeats, "minutes": minutes, "kind": kind, "habit": habit, "chips": chips}


def read(text: str, now: Optional[datetime] = None, flip: Iterable[int] = ()) -> list[dict]:
    """Pure logic. Every thing in the line (see the module's opening), each with its number `n`. A day said ahead of a
    colon ("tomorrow: dentist at 2, gym at 8") is the day for all of them; one said ahead of a comma ("On January 9th, I
    have a fitting") is for the next thing. "Add to my habits: read, stretch" makes each one a habit.
    A day said carries on to what "then" ties to it, and to what "and" does when that has a time ("work at 7am tomorrow
    and then dinner at 6"); after a repeat, or a day only guessed from a time, it doesn't."""
    now = now or datetime.now()
    text = str(text or "")[:MAX_LENGTH].replace("’", "'")
    lead, flipped = None, set(flip)
    ahead = _AHEAD.match(text)
    if ahead:
        lead = _day_meant(ahead.group("day").lower().replace("tonight", "today"), now.date())
        text = text[ahead.end():]
    text = _HABITS_AHEAD.sub(lambda m: m.group().replace(",", ", new habit: "), text)
    out, ahead_of, before, carried = [], None, None, None
    pieces = _pieces(text)
    parts = [words for words, _joined in pieces]
    habits = _habits_in(parts)
    for n, (words, joined) in enumerate(pieces):
        alone = _DAY.fullmatch(words)
        if alone:
            ahead_of = _day_meant(alone.group("day").lower().replace("tonight", "today"), now.date())
            continue
        follows = joined == "then" or (joined == "and" and _TIME.search(words))
        day = ahead_of or (carried if follows and n not in habits and not _says_day(words) else None)
        one = _read_one(habits.get(n, words), now, n in flipped, day or lead, before, n in habits)
        if one:
            out.append({"n": n, **one})
            ahead_of = None
            carried = date.fromisoformat(one["date"]) if one["date"] and not one["repeats"] and (
                day or _says_day(words)) else None
            before = date.fromisoformat(one["date"]) if one["date"] else before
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
    """Does `day.add`: dated things onto the calendar, loose jobs as missions (DEC-0300), and says how many (habits by name)."""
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
    if all(t["repeats"] == "daily" for t in things):
        names = [t["title"] for t in things]
        listed = names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"
        return f"Added to your habits, every day: {listed}."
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
    """Registers add_to_day and mark_event_done (DEC-0125: whatever Home's line and ticks do, voice does, habits too)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="add_to_day", domain="calendar",
        description="Adds several things to his day at once from one sentence, each with its own day and time (\"add to "
                    "my day: call Mike at 6:30, gym at 8, send proposal\"), or adds a daily habit (\"add stretching to my "
                    "habits\"). One event alone is add_calendar_event.",
        parameters={"type": "object", "properties": {"text": {"type": "string", "description": "his list, in his words"}},
                    "required": ["text"]},
        handler=_tool_add, trigger_phrases=("add to my day", "plan my day", "my day is", "put these on my day",
                                             "to my habits", "a habit", "new habit")))
    registry.register(AssistantAction(
        name="mark_event_done", domain="calendar",
        description="Checks off something on today's calendar, or a daily habit, as done (\"mark the gym done\").",
        parameters={"type": "object", "properties": {"title": {"type": "string", "description": "what he named"}},
                    "required": ["title"]},
        handler=_tool_done, trigger_phrases=("check off on my calendar", "off my day", "habit done", "on my calendar done")))
