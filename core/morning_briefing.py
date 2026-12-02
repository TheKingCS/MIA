"""
core.morning_briefing
=======================

The morning briefing he asks for (brainstorm round 14; the live sweep, 2026-11-25: "every morning tell me the weather
and my day" got a one-off answer and nothing kept): once a morning, from the hour he sets, the day's weather and his
day, worked out in code from his records like the evening wrap (core/evening_wrap.py): the forecast kept
(core/weather.card, never fetched for this), today's list (core/today.py: how many things, and the first, a timed one
with its time), the quest log (`quest_line`: the missions closest to done and each one's next step), and the
homestead (`homestead_line`: the weather's concerns for his garden, flock and builds, and the hens' week of eggs). Through the communication gate like any of her messages (paced, mutable from the message itself).

Off until he asks (`morning_briefing.hour` unset): "every morning at 7, tell me the weather and my day" sets it
(`asked`, `set_hour`), "stop the morning briefing" clears it. `briefing(context, now)` is the words; `offer(context,
now)` the daily check's message (from his hour on, once a day, gone at noon when it's a morning's); `now_said` the
same words asked for at any hour ("give me a status report"), greeted for the time of day.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

HOUR_KEY = "morning_briefing.hour"
DEFAULT_HOUR = 7

# Only a briefing asked for, said either way round, never a sentence about his own morning ("every morning I read the
# Bible", "the morning report from the greenhouse": the eleventh review)
# what's in it, said: "tell me the weather and my day", never "tell me a joke" or "give me the egg count" (the Fable
# review, 2026-11-25)
_WHAT = (r"\s+(?:the\s+|my\s+|a\s+|today'?s\s+)?(?:weather|forecast|day|schedule|calendar|briefing|brief|rundown|"
         r"summary|agenda|plan|news)\b")
_ASK = r"(?:brief me\b|(?:tell|give|show|send|read)\s+me" + _WHAT + ")"
_SET = re.compile(r"\b(?:every|each)\s+morning\b.{0,40}\b" + _ASK + "|"
                  r"\b" + _ASK + r".{0,40}\b(?:every|each)\s+morning\b|"
                  r"\b(?:set up|start|turn on|i want)\s+(?:a\s+|my\s+)?(?:daily\s+)?morning\s+"
                  r"(?:briefing|brief|summary|rundown)\b|"
                  r"\bgive me\s+(?:a\s+|my\s+)?(?:daily\s+)?morning\s+(?:briefing|brief|summary|rundown)\s+(?:at|every)\b",
                  re.I)  # "give me a morning briefing at 8am" is a standing one; "give me my morning briefing" isn't
# a negation or a question is never a setting: "don't stop the morning briefing", "did you stop it?"
# ("can you stop the morning briefing", "please stop it, I don't need it" are asks: Fable's check)
_NOT_A_SETTING = re.compile(r"\b(?:don'?t|do not|never)\s+(?:\w+\s+){0,2}(?:stop|cancel|start|give|send|turn|set|end|"
                            r"pause)\b|\b(?:didn'?t|did you|why)\b|^\s*(?:did|do|does|is|are|what|how|when)\b|"
                            r"^(?!\s*(?:can|could|will|would)\s+you\b).*\?\s*$", re.I)
_OFF = re.compile(r"\b(?:stop|cancel|turn off|no more|end|pause)\s+(?:the\s+|my\s+)?(?:daily\s+)?morning\s+"
                  r"(?:briefing|brief|summary|report|rundown)s?\b", re.I)
_AT = re.compile(r"\bat\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.)?", re.I)


def hour(context) -> Optional[int]:
    """The hour he set (4 to 11 in the morning), or None when he hasn't asked for one."""
    try:
        from core import person_settings

        value = person_settings.get(context, HOUR_KEY, None)
        if value in (None, ""):
            return None
        hour_of = int(value)
        return hour_of if 4 <= hour_of <= 11 else DEFAULT_HOUR
    except (TypeError, ValueError, AttributeError):
        return None


def set_hour(context, hour_of: Optional[int]) -> None:
    """Keeps his hour (None turns the briefing off)."""
    from core import person_settings

    person_settings.put(context, HOUR_KEY, hour_of if hour_of is None else int(hour_of))


def asked(words: str) -> Optional[tuple]:
    """Pure logic. ("on", hour) for "every morning at 7, tell me the weather and my day" (7 unless he says an hour
    from 4 to 11 am), ("off", None) for "stop the morning briefing", else None.
    Only a briefing asked for, either way round ("tell me the weather every morning"); never a sentence about his
    own morning or a reminder, a negation or a question ("don't stop the morning briefing"), or a one-off ("give me
    my morning briefing") or anything else every morning ("tell me a joke every morning": the Fable review)."""
    said = str(words or "")
    if _NOT_A_SETTING.search(said):
        return None
    if _OFF.search(said):
        return "off", None
    if not _SET.search(said) or re.search(r"\bremind me\b", said, re.I):
        return None  # "remind me every morning to give the dog his meds" is a reminder, never the briefing
    at = _AT.search(said)
    if not at:
        return "on", DEFAULT_HOUR
    hour_of = int(at.group(1))
    if (at.group(3) or "").lower().startswith("p") or not 4 <= hour_of <= 11:
        return "ask", None  # an evening or a night hour isn't a morning's
    return "on", hour_of


def weather_today(context) -> str:
    """Today's forecast in a few words, from the forecast already kept; "" without one."""
    from core import weather

    card = weather.card(context)
    if not card.get("text") or card.get("high") is None:
        return ""
    words = (card.get("today_words") or card.get("words") or "").lower()
    unit = card.get("unit", "")
    return f"{words + ', ' if words else ''}a high of {card['high']}{unit} and a low of {card['low']}{unit}"


def day_today(context, today) -> str:
    """Today's list in a few words: how many things and the first (a timed one with its time); "" for none.
    Alarms left out by `core/today.is_alarm`; tasks counted."""
    from core.today import is_alarm, today_items

    items = [i for i in today_items(context, today) if i.when in ("overdue", "today") and not is_alarm(i)]
    if not items:
        return ""
    first = items[0]
    first_words = first.title + (f" at {first.time}" if getattr(first, "time", "") else "")
    many = len(items)
    return f"{many} thing{'s' if many != 1 else ''} on today's list, first up {first_words}"


QUESTS = 2  # missions said in the morning


def quest_line(context) -> str:
    """The morning quest log (docs/MISSION_SYSTEM.md section 4: "today's loop and any adventure in the morning"): the
    active missions closest to done (never a daily one: today's list has those), each with how far and its next
    objective; "" with none. His own and shared ones only."""
    from core.person_settings import person_id

    missions = getattr(context, "missions", None)
    if missions is None:
        return ""
    me = person_id(context)
    rows = []
    for m in missions.all_missions():
        if m.status != "active" or getattr(m, "recurring_kind", None) == "daily" or m.profile_id not in (None, me):
            continue
        done, total = missions.group_objective_progress(m.mission_id)
        if not total or done >= total:
            continue
        nxt = next((o.description for i, o in enumerate(m.objectives)
                    if not missions.is_objective_complete(m.mission_id, i)), "")
        rows.append((done / total, m.name, done, total, nxt))
    if not rows:
        return ""
    rows.sort(key=lambda r: -r[0])
    said = "; ".join(f"{name} ({done} of {total}), next: {nxt[:1].lower() + nxt[1:]}" for _, name, done, total, nxt
                     in rows[:QUESTS])
    return f"On your missions: {said}."


def briefing(context, now: datetime, asked: bool = True) -> str:
    """The briefing's words; "" when there's no weather, nothing on the list, no mission on the go and nothing of the
    business. The day is followed by the quest log (`quest_line`: the missions closest to done, each one's next step,
    and an adventure in view offered: core/adventures.morning_line),
    then the business (core/business_morning.line: what came in yesterday; what's waiting on him on Mondays or when
    something joined it, so it isn't said every morning) and the print shop (core/print_shop.morning_line); a holiday in the next
    three days is named at its end (core/holidays.coming_line), and anything of the homestead's at a week or under
    (core/homestead_health.low_line), then the homestead's day (`homestead_line`: what tonight's weather means for
    what's planted and kept, and the hens' week of eggs; the weather's part only when he asks, `asked`, since
    unprompted the weather watch sends its own, core/weather_watch.offer). Greeted for the hour it's said at (good morning, afternoon or evening), since a
    status report can be asked for any time (`now_said`)."""
    parts = []
    for read, name in ((lambda: weather_today(context), "weather"), (lambda: day_today(context, now.date()), "day")):
        try:
            parts.append(read())
        except Exception:  # noqa: BLE001 - one part that can't be read never stops the briefing
            log.exception("Morning briefing: the %s couldn't be read", name)
            parts.append("")
    sky, day = parts
    try:
        from core.business_morning import line

        business = line(context, now.date(), weekly=True)  # what came in; what waits, Mondays or when it's new
    except Exception:  # noqa: BLE001 - never stops the briefing
        log.exception("Morning briefing: the business couldn't be read")
        business = ""
    try:
        from core.print_shop import morning_line

        shop = morning_line(context)  # the print shop: ready to pack, the queue, the printer, filament
    except Exception:  # noqa: BLE001 - never stops the briefing
        log.exception("Morning briefing: the print shop couldn't be read")
        shop = ""
    business = f"{business} {shop}".strip()
    try:
        quests = quest_line(context)  # the morning quest log: the missions closest to done, each one's next step
    except Exception:  # noqa: BLE001 - never stops the briefing
        log.exception("Morning briefing: the missions couldn't be read")
        quests = ""
    from core.adventures import morning_line

    if not (sky or day or business or quests):
        return ""  # an adventure on offer alone never makes a silent morning speak
    adventure = morning_line(context, now.date())  # an adventure in view, offered (it never fails the briefing)
    if adventure:
        quests = f"{quests} {adventure}".strip()
    said = ("Good morning." if now.hour < 12 else "Good afternoon." if now.hour < 17 else "Good evening.")
    if sky:
        said += f" Today: {sky}."
    said += f" {day[:1].upper() + day[1:]}." if day else " Nothing on today's list."
    if quests:
        said += f" {quests}"
    if business:
        said += f" {business}"
    try:
        from core.holidays import coming_line

        ahead = coming_line(context, now.date(), 3)  # a holiday in the next few days (brainstorm round 15)
    except Exception:  # noqa: BLE001 - never stops the briefing
        log.exception("Morning briefing: the holidays couldn't be read")
        ahead = ""
    if ahead:
        said += f" {ahead}"
    try:
        from core.homestead_health import low_line

        low = low_line(context, now.date())  # water, food, feed or fuel at a week or under (brainstorm round 16)
    except Exception:  # noqa: BLE001 - never stops the briefing
        log.exception("Morning briefing: the homestead's days couldn't be read")
        low = ""
    if low:
        said += f" {low}"
    yard = homestead_line(context, now, weather_too=asked)  # unprompted, the weather watch says its own
    if yard:
        said += f" {yard}"
    return said


def homestead_line(context, now: datetime, weather_too: bool = True) -> str:
    """The homestead in the briefing: what the kept forecast means for what's planted and kept (core/weather_watch:
    a frost on crops in the ground, heat or a frozen waterer for the flock, rain on a build in progress; at most three;
    only with `weather_too`, and the forecast isn't even read without it),
    and the hens' last seven days of eggs (core/egg_sales.flock_numbers); "" when there's neither. The forecast already
    kept, as the rest of the briefing reads it: it never waits on the network."""
    parts = []
    try:
        from core import weather
        from core.weather_watch import watch

        kept = weather.card(context) if weather_too else {}  # what's kept; never waits on the network
        found = watch(context, now.date(), forecast=kept) if kept and kept.get("text") else []
        parts += [c["text"] for c in found[:3]]
    except Exception:  # noqa: BLE001 - never stops the briefing
        log.exception("Morning briefing: the weather's concerns couldn't be read")
    try:
        from core.egg_sales import flock_numbers

        _hens, week, _month, _feed = flock_numbers(context, now.date())
        if week:
            parts.append(f"The hens laid {week:g} eggs in the last 7 days.")
    except Exception:  # noqa: BLE001 - never stops the briefing
        log.exception("Morning briefing: the flock couldn't be read")
    return " ".join(parts)


def offer(context, now: datetime) -> list:
    """The daily check's message: only when he asked for it, from his hour on, once a day, TIMELY until noon; the
    weather's concerns left to the weather watch's own message (`briefing(..., asked=False)`)."""
    from core.communication_gate import TIMELY, Candidate

    at = hour(context)
    if at is None or now.hour < at or now.hour >= 12:
        return []
    said = briefing(context, now, asked=False)  # the daily message: the weather watch says its own
    if not said:
        return []
    noon = datetime.combine(now.date(), datetime.min.time()) + timedelta(hours=12)
    return [Candidate(topic="morning_briefing", title="Your morning briefing", message=said, urgency=TIMELY,
                      source="system", fingerprint=f"morning-briefing-{now.date().isoformat()}",
                      expires=noon.isoformat())]


def now_said(context, now: Optional[datetime] = None) -> str:
    """For "give me a status report", "catch me up", "what's new?": the briefing now, at any hour (the twenty-fourth
    sweep, 2026-12-01: no plan or route answered them), else that nothing's waiting."""
    said = briefing(context, now or datetime.now())
    return said or "Nothing's waiting on you: no list for today, no mission on the go and nothing new in the business."


def register_briefing_actions(registry) -> None:
    """Registers status_report: the briefing asked for now (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="status_report", domain="today",
        description="A status report now: the weather, today's list, his missions' next steps, the business and the "
                    "homestead, as the morning briefing says them.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=lambda c, a: now_said(c),
        trigger_phrases=("status report", "catch me up", "brief me", "the rundown"),
    ))


def reply(context, words: str) -> Optional[str]:
    """His words about it, answered in code (core/assistant_turn.py): set from his hour, turned off, or asked again
    for a morning hour; None for anything else. Turned on, it says what comes (the weather, the day, the business's
    yesterday when there's a business). A time with minutes is said as sent on the hour."""
    found = asked(words)
    if found is None:
        return None
    kind, hour_of = found
    if kind == "off":
        set_hour(context, None)
        return "Morning briefing off. Say \"every morning, tell me the weather and my day\" to start it again."
    if kind == "ask":
        return "What time in the morning? Say an hour from 4 to 11, like \"every morning at 7\"."
    set_hour(context, hour_of)
    on_the_hour = " (I send it on the hour)" if re.search(r"\bat\s+\d{1,2}:(?!00)\d{2}", str(words or "")) else ""
    return (f"Done: every morning from {hour_of} am{on_the_hour}, the day's weather and your day (and the business's "
            "yesterday, when there's a business), in one message. Say \"stop the morning briefing\" to turn it off.")
