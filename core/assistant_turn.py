"""
core.assistant_turn
=====================

One Assistant turn — user text in, the things MIA should say back out —
shared by every voice surface: the headless Core loop
(`core/voice_loop.py`) and the phone voice endpoint (`server/app.py`).
Pulled out of `VoiceLoopController._handle_turn()` unchanged in
behavior, so both surfaces answer, act, and skip destructive bundled
tool calls identically instead of drifting apart.

Memory extraction (or, while journaling, organizing the journal
session: core/talk_it_out.py) is deliberately returned as a follow-up
(`AssistantTurn.followup`) rather than run inline: it's a second LLM
call, and running it before the reply is spoken/sent would add its
full latency to every answer. Callers speak/send first, then call
`run_followup()`.
A model reply that only says the person's words back (`echoes`) is replaced by a plain line asking again, and one
that claims a change no tool made is said honestly (core/claim_check.py). A tool's date the model fills is the day
his words name (`with_his_day`, `named_day`), and "remind me to X on a day" goes on his calendar in code
(`_reminder_reply`). What's left on one of his projects is said from its tasks in code (`left_on`), and whether a
saved recipe of his uses the foods he names (`found_words_need_recipes`).
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

from core.app_context import AppContext
from core.assistant_chat import build_chat_request, named_tool, split_safe_tool_calls
from core.conversation_manager import Conversation, ConversationMessage
from core import adventures as _adventures
from core import buying_prices as _buying_prices
from core.logger import get_logger
from core.talk_it_out import Followup, after_fixed_reply, apply_followup, plan_followup, pre_turn, with_offer

log = get_logger(__name__)


@dataclass
class AssistantTurn:
    """What one turn produced: each thing MIA says in order, a follow-up job to run in the background, whether
    the model answered, the memories it used (What I Used), a page to open, a job's checklist when one reply ran
    several changes (`steps`, core/job_steps.py), and for the trace how it was answered and the tools offered and
    called.
    """
    replies: list[str] = field(default_factory=list)  # each thing MIA should say, in order
    followup: Optional[Followup] = None  # background job for run_followup(), if any
    llm_available: bool = True
    # What I Used (DEC-0029): the memories this turn's answer was given,
    # so a surface can show them under the reply, each fixable or forgettable.
    used: list[dict] = field(default_factory=list)
    # A page for the surface to open (show-off mode's tour, DEC-0031).
    open: str = ""
    # For the turn trace (core/turn_trace.py): which way it was answered.
    route: str = ""
    tools_offered: list[str] = field(default_factory=list)
    tools_called: list[str] = field(default_factory=list)
    # A job of several changes in one reply, as Talk's checklist (core/job_steps.py): [{tool, words, status}].
    steps: list[dict] = field(default_factory=list)


def add_message(conversation: Conversation, role: str, content: str) -> None:
    """Adds a message to the conversation, stamped with the time and the conversation's privacy right now."""
    conversation.messages.append(
        ConversationMessage(
            role=role,
            content=content,
            timestamp=datetime.now(timezone.utc).isoformat(),
            privacy=conversation.current_privacy(),
        )
    )


def _direct_lookup(context, prompt: str) -> Optional[str]:
    """A question that clearly asks for one lookup ("When is my next
    alarm?") is answered by running it, no model (2026-10-13,
    core/assistant_actions.direct_lookup). How-to and teach-me questions
    about using MIA (asked of her tool registry, `about_mia`) still go to the help docs."""
    from core.assistant_chat import looks_like_how_to_question, looks_like_teaching_request

    registry = getattr(context, "assistant_actions", None)
    if (registry is None or looks_like_how_to_question(prompt, context) or looks_like_teaching_request(prompt, context)
            or _about_her(prompt)):
        return None
    action = registry.direct_lookup(prompt, context)
    return registry.execute(context, action.name, action.direct_arguments(prompt)) if action is not None else None


def _about_her(prompt: str) -> bool:
    """Whether the message is a question only MIA's own records answer (her history, limits, design, what she's
    being built toward, how she learns: core/self_knowledge.py). The person's question plans and lookups stand
    aside for it, and the model answers with those records beside it."""
    from core.self_knowledge import asks_about_her

    try:
        return asks_about_her(prompt)
    except Exception:
        log.exception("Couldn't tell whether the question is about MIA herself")
        return False


def instant_answer(context, conversation, prompt: str) -> Optional[str]:
    """For the desktop's chat panels, which build their own model request
    (2026-10-30: they never got these): the lockdown phrase and the stop
    commands (core/lockdown.py, core/stop.py), a plain-word command done by code
    ("workout complete", "undo that"), a job being walked through ("next",
    "checked", core/trade_actions.py), the greenhouse and its hardware
    ("take over the greenhouse", "flash the safety MCU", DEC-0150), what MIA runs on ("what breaks if Ollama
    stops?", core/service_map.py), what they did ("I put away the
    dishes", core/did_it.py), or a question one lookup answers, run by
    code, no model; None when a question plan will answer (it comes
    first, as in run_assistant_turn), it follows up on a tool's answer
    (core/conversation_state.follows_a_tool), or it's for the model. Never in a
    personal mode or the journal, except "stop", "stop everything" and
    "carry on" (core/stop.py), asked first in every conversation, as in
    a turn.
    Building an ESP32 lab along with MIA (core/esp32_sim.reply) is answered there too, after the greenhouse and what
    MIA runs on.
    A scenario drill (core/drills.reply) is answered there too.
    A design of hers not built yet is answered there too, as a plan.
    A first-aid how-to too (`_first_aid_reply`), and a burst or frozen pipe or a flooding basement in fixed words
    (`_home_urgent_reply`).
    A how-to from a course lesson too (`_lesson_reply`).
    Days of water too (`_water_on_hand_reply`).
    A slab's concrete with its thickness said too, ahead of the materials list's 4 inches (`_size_reply`).
    A materials question too (`_materials_reply`), and what a structure would cost to build (`_build_cost_reply`).
    A reminder on a day too (`_reminder_reply`).
    A course's next lesson too (`_next_lesson_reply`).
    His upkeep (`_upkeep_reply`) and an LED's resistor (`_led_reply`) too.
    A short follow-up to a code answer, made whole, too (`_follow_through_reply`: "what about this month?"), and a
    go-ahead to her own offer runs its words (core/conversation_state.offered_phrase), and the sentence is put in
    the shape her routes read (`reshaped`), as in a turn.
    What he spent on a category (`_spent_on_reply`) too.
    A crop's dates and the 72-hour kit (`_garden_kit_reply`) too.
    The hours he puts into his projects and what is left on one (`_project_time_reply`, `left_on`) too, and an outlet's voltage (`_mains_reply`).
    A monthly reminder (`_monthly_reminder_reply`) too, a unit conversion (`_convert_reply`) and a holiday's date
    (`_holiday_reply`), and the house's trouble (`_home_trouble_reply`), and when to fish (`_fish_when_reply`), and the
    power out (`_outage_reply`), and the small everyday answers (`_everyday_reply`), and a load's watts
    (`_load_watts_reply`), and a bill paid, a product's stock or a debt's balance (`_records_reply`), and the
    homestead's own answers (`_own_tool_reply`).
    A weekly reminder too (`_weekly_reminder_reply`).
    What he spent too (`_spent_reply`).
    The morning briefing too (`_morning_briefing_reply`).
    A quote from a job's words too (`_job_quote_reply`).
    A daily reminder too (`_daily_reminder_reply`).
    Two logs in one sentence too (`_two_things_reply`: "$40 on screws and 2 hours on the shed")."""
    from core import stop  # "stop", "stop everything", "carry on": in code, before anything else (REQ-AUT-010)
    from core.conversation_state import set_turn_follow_up

    set_turn_follow_up(prompt)  # a new turn: the last one's follow-up words never reach this one's lookups
    try:
        from core import lockdown

        stopped = lockdown.handle(context, prompt) or stop.handle(context, prompt)
    except Exception:
        log.exception("Couldn't follow the stop")
        stopped = None
    if stopped is not None:
        return stopped
    if _personal(conversation):
        return None
    from core.conversation_state import offered_phrase

    prompt = offered_phrase(conversation, prompt) or prompt  # "ok, start it" to her offer, as in a turn
    prompt = reshaped(prompt)  # a greeting before a question, the weekday first, as in a turn
    from core.trade_actions import reply as job_reply

    try:  # a job in progress, or "walk me through ..." (DEC-0149), as in a turn
        walked = job_reply(context, prompt)
    except Exception:
        log.exception("Couldn't follow the job")
        walked = None
    if walked is None:
        walked = _greenhouse_reply(context, prompt)  # the greenhouse and its hardware (DEC-0150), as in a turn
    if walked is None:
        walked = _service_reply(context, prompt)  # "what breaks if Ollama stops?" (core/service_map.py, T-0007)
    if walked is None:
        walked = _lab_build_reply(context, conversation, prompt)  # building a lab along with MIA, as in a turn
    if walked is None:
        walked = _drill_reply(context, conversation, prompt)  # a scenario drill, as in a turn
    if walked is None:
        walked = _home_urgent_reply(prompt)  # "a pipe burst!", "the basement is flooding": fixed words, as in a turn
    if walked is None:
        walked = _first_aid_reply(context, prompt)  # "how do you use a tourniquet?", as in a turn
    if walked is None:
        walked = _lesson_reply(context, prompt)  # "how do I sharpen a chisel?": her course's lesson, as in a turn
    if walked is None:
        walked = _water_on_hand_reply(context, prompt)  # "how many days of water do I have?", as in a turn
    if walked is None:
        walked = _job_quote_reply(context, prompt)  # "write a quote for Sarah's 12 by 16 deck", as in a turn
    if walked is None:
        walked = _build_cost_reply(context, prompt)  # "what would a 10 by 12 coop cost to build?", as in a turn
    if walked is None:
        walked = _size_reply(context, prompt, thick_only=True)  # a slab's thickness said, before the 4 in list
    if walked is None:
        walked = _materials_reply(context, prompt)  # "how many fence posts for 200 feet?", as in a turn
    if walked is None:
        walked = _next_lesson_reply(context, prompt)  # "what's my next guitar lesson?", as in a turn
    if walked is None:
        walked = _reminder_reply(context, prompt)  # "remind me to check the oil Saturday", as in a turn
    if walked is None:
        walked = _weekly_reminder_reply(context, prompt)  # "remind me every Monday to ...", as in a turn
    if walked is None:
        walked = _monthly_reminder_reply(context, prompt)  # "remind me to change the filter every month", as in a turn
    if walked is None:
        walked = _daily_reminder_reply(context, prompt)  # "remind me every morning to ...", as in a turn
    if walked is None:
        walked = _two_things_reply(context, prompt)  # "I spent $40 on screws and 2 hours on the shed", as in a turn
    if walked is None:
        walked = _spent_reply(context, prompt)  # "I spent $30 on groceries", as in a turn
    if walked is None:
        walked = _upkeep_reply(context, prompt)  # "when is my truck due for an oil change?", as in a turn
    if walked is None:
        walked = _led_reply(context, prompt)  # "what resistor for an LED on 5 volts?", as in a turn
    if walked is None:
        walked = _spent_on_reply(context, prompt)  # "how much did I spend on groceries this month?", as in a turn
    if walked is None:
        walked = _garden_kit_reply(context, prompt)  # a crop's dates, the 72-hour kit, as in a turn
    if walked is None:
        walked = _project_time_reply(context, prompt)  # "log 2 hours on the shed", as in a turn
    if walked is None:
        walked = _mains_reply(context, prompt)  # an outlet's voltage, in fixed safe words, as in a turn
    if walked is None:
        walked = _home_trouble_reply(context, prompt)  # a burst pipe, a flooded basement, as in a turn
    if walked is None:
        walked = _outage_reply(context, prompt)  # the power out, and his readiness, as in a turn
    if walked is None:
        walked = _follow_through_reply(context, conversation, prompt)  # "what about this month?", as in a turn
    if walked is None:
        walked = _records_reply(context, prompt)  # "did I pay the electric bill?", "how many cutting boards?", as in a turn
    if walked is None:
        walked = _own_tool_reply(context, prompt)  # the hens, the garden's water, the feed, canning, as in a turn
    if walked is None:
        walked = _load_watts_reply(context, prompt)  # "my freezer uses 150 watts", as in a turn
    if walked is None:
        walked = _everyday_reply(context, prompt)  # the time, days until, square feet, a walk logged, as in a turn
    if walked is None:
        walked = _fish_when_reply(context, prompt)  # "when's a good time to fish?", as in a turn
    if walked is None:
        walked = _convert_reply(context, prompt)  # "convert 5 gallons to liters", as in a turn
    if walked is None:
        walked = _holiday_reply(context, prompt)  # "when is Thanksgiving?", as in a turn
    if walked is None:
        walked = _morning_briefing_reply(context, prompt)  # "every morning, tell me the weather", as in a turn
    if walked is None:
        walked = _plan_reply(prompt)  # a design of hers not built yet, said as a plan
    if walked is not None:
        return walked
    from core.quick_commands import handle

    quick = handle(context, prompt)
    if quick is not None:
        return quick
    from core.did_it import reply as did_reply

    try:  # "I just put away the dishes" (DEC-0148), after the quick commands (a workout, a meal), as in a turn
        did = did_reply(context, conversation, prompt)
    except Exception:
        log.exception("Couldn't take in what the person did")
        did = None
    if did is not None:
        return did
    from core.conversation_state import follow_up, follows_a_tool
    from core.question_plans import match

    if _about_her(prompt):  # her own records answer it, in the model's turn
        return None
    if match(context, prompt) is not None or follow_up(conversation, prompt) is not None:
        return None
    if follows_a_tool(context, conversation, prompt):  # a follow-up to a tool's answer is the model's, with that tool
        return None
    return _direct_lookup(context, prompt)


def _lab_build_reply(context, conversation, prompt: str):
    """The framing simulator ("simulate building a 10 by 12 shed" and his answers to its steps, core/frame_sim.reply);
    building an ESP32 lab along with MIA, in code (core/esp32_sim.reply): a lab named to build, or "next step"
    right after a step; or one of My Bench's designs asked for ("build me a motion light", core/bench_designs.reply);
    None when the words aren't for it."""
    from core import bench_designs, esp32_sim, frame_sim

    try:
        return (frame_sim.reply(context, conversation, prompt) or bench_designs.reply(context, conversation, prompt)
                or esp32_sim.reply(context, conversation, prompt))
    except Exception:
        log.exception("Couldn't follow the lab's build")
        return None


def _plan_reply(prompt: str):
    """A design of hers that nothing builds yet, said in code as a plan (core/self_knowledge.plan_reply); None
    otherwise."""
    from core.self_knowledge import plan_reply

    try:
        return plan_reply(prompt)
    except Exception:
        log.exception("Couldn't say what her plan is")
        return None


def _drill_reply(context, conversation, prompt: str):
    """A scenario drill, in code (core/drills.reply): "give me a survival drill", or an answer to the question MIA
    just asked; None when the words aren't for a drill."""
    from core import drills

    try:
        return drills.reply(context, conversation, prompt)
    except Exception:
        log.exception("Couldn't follow the drill")
        return None


def _home_urgent_reply(prompt: str):
    """A burst or frozen pipe or a flooding basement, in fixed words (core/home_urgent.respond): the water off first,
    never into water near the wiring; None otherwise."""
    from core import home_urgent

    try:
        return home_urgent.respond(prompt)
    except Exception:
        log.exception("Couldn't answer the home's urgent water trouble")
        return None


def _first_aid_reply(context, prompt: str):
    """A first-aid how-to, in code (core/first_aid_floor.teach): the floor's own Red Cross and AHA words and the number
    for his country, then the drill to practise it when there is one (core/drills.FOR_KIND); None otherwise."""
    from core import drills, first_aid_floor
    from core.region import region_for

    try:
        taught = first_aid_floor.teach(prompt, region_for(context))
    except Exception:
        log.exception("Couldn't teach the first aid")
        return None
    if taught is None:
        return None
    kind = next((k for k, words in first_aid_floor._TOPIC if words.search(prompt.lower())), "")
    drill = drills.FOR_KIND.get(kind)
    return taught + (f" To practise it, say \"give me a {drill} drill\"." if drill else "")


_WATER_ON_HAND = re.compile(r"\b(?:days of (?:drinking )?water|how much (?:drinking )?water do (?:i|we) have|"
                            r"how long (?:will|would) (?:my|our|the) water last)\b")


def _water_on_hand_reply(context, prompt: str):
    """"How many days of water do I have?", in code, both ways it can mean (live check, 2026-11-25: three tools
    matched, and the model took the property's water budget and asked for the roof): the drinking water in the pantry
    against his target (core/preparedness.water_lines), then the property's stored water, its use and how long it
    lasts (core/water_budget.say). None for anything else.
    Only for a question, never a command or someone else's water (a car, the coop)."""
    from core.assistant_actions import looks_like_question

    said = prompt.lower().replace("’", "'")
    if not _WATER_ON_HAND.search(said) or not looks_like_question(prompt) \
            or re.match(r"\s*(?:remind|set|add|log|put|change|make)\b", said) \
            or re.search(r"\b(?:car|bottle|cooler|in the sun|coop|hens?|chickens?)\b", said):
        return None  # never a command or someone else's water ("remind me to buy 14 days of water": the sixth review)
    from core import preparedness, water_budget

    try:
        drinking = " ".join(preparedness.water_lines(context)).replace("Water: ", "Drinking water: ", 1)
        stored = water_budget.say(context)
    except Exception:
        log.exception("Couldn't answer the water on hand")
        return None
    return f"{drinking}\n\nFor the whole property: {stored}"


# Tools whose date the model fills, and his words may name a day for
_DATED = {"add_calendar_event": "date"}


def with_his_day(name: str, arguments, prompt: str, today=None) -> dict:
    """Pure logic. A call's arguments with the day his words name (`named_day`: "Friday", "tomorrow", "next
    Saturday") in place of the model's date, for a tool that takes one (`_DATED`; live sweep, 2026-11-25: "put the vet
    on the calendar for Friday at 2pm" went on 2024-03-15, made up and in the past). A date his words give themselves
    ("December 24", "12/04", "the 3rd"), or no day, leaves the model's as it is."""
    arguments = dict(arguments or {})
    field = _DATED.get(name)
    if not field:
        return arguments
    day = named_day(prompt, today)
    if day is not None:
        arguments[field] = day.isoformat()
    return arguments


_WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
_EXPLICIT = re.compile(r"\b(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|"
                       r"sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?\s+\d{1,2}\b|"
                       r"\b\d{1,2}/\d{1,2}\b|\b\d{4}-\d{2}-\d{2}\b|\bthe\s+\d{1,2}(?:st|nd|rd|th)\b", re.I)


def named_day(prompt: str, today=None):
    """Pure logic. The one day his words name, or None: none when they give a date themselves ("December 24",
    "12/04", "the 3rd": the seventh review, a stated date had been replaced by a weekday). "Today", "tonight",
    "tomorrow"; else a weekday, the one after "on", "for", "this", "next" or "by" before any other (a weekday in a
    title, "Tuesday trivia night ... for Thursday", is Thursday), and "next Friday" the one after the coming one.
    A weekday after "on", "by", "this" or "next" beats one after "for", and a weekday's own ("Tuesday's meeting") is
    never it."""
    from datetime import date as _date, timedelta

    said = " ".join(str(prompt or "").lower().replace("’", "'").split())
    today = today or _date.today()
    if _EXPLICIT.search(said):
        return None
    if re.search(r"\btomorrow\b", said):
        return today + timedelta(days=1)
    if re.search(r"\b(?:today|tonight|this (?:morning|afternoon|evening))\b", said):
        return today
    found = [(m.start(), m.group(2), m.group(1) or "") for m in
             re.finditer(r"\b(?:(on|for|this|next|by|coming)\s+)?(" + "|".join(_WEEKDAYS) + r")\b(?!'s)", said)]
    if not found:
        return None  # "Tuesday's meeting" is the meeting's day, never the reminder's (the eighth review)
    _at, weekday, before = next((f for f in found if f[2] in ("on", "by", "this", "next", "coming")),
                                next((f for f in found if f[2]), found[-1]))
    ahead = (_WEEKDAYS.index(weekday) - today.weekday()) % 7
    return today + timedelta(days=ahead + (7 if before == "next" else 0))


_REMIND_ON = re.compile(r"^\s*(?:(?:hey\s+)?mia[,:]?\s+)?(?:please\s+)?(?:can you\s+|could you\s+)?remind me to\s+(.+?)"
                        r"\s+(?:on\s+|this\s+|next\s+|this coming\s+)?(today|tonight|tomorrow|monday|tuesday|wednesday|"
                        r"thursday|friday|saturday|sunday)(?:\s+(?:morning|afternoon|evening|night))?"
                        r"(?:\s+at\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?)?\s*[.!]?\s*$", re.I)


# "remind me tomorrow at 9 to call the vet": the day and time first, said the other way round for _REMIND_ON
_REMIND_FIRST = re.compile(r"^(?P<lead>\s*(?:(?:hey\s+)?mia[,:]?\s+)?(?:please\s+)?(?:can you\s+|could you\s+)?remind me)"
                           r"\s+(?P<when>(?:on\s+|this\s+|next\s+)?(?:today|tonight|tomorrow|monday|tuesday|wednesday|"
                           r"thursday|friday|saturday|sunday)(?:\s+(?:morning|afternoon|evening|night))?"
                           r"(?:\s+at\s+\d{1,2}(?::\d{2})?\s*(?:am|pm)?)?)\s*,?\s+to\s+(?P<what>.+?)\s*[.!]?\s*$", re.I)


_EVERY = r"(monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
_REMIND_EVERY = re.compile(
    r"^\s*(?:(?:hey\s+)?mia[,:]?\s+)?(?:please\s+)?(?:can you\s+|could you\s+|would you\s+)?"
    r"(?:remind me (?:to\s+(?P<what1>.+?)\s+)?every\s+" + _EVERY + r"(?:\s+to\s+(?P<what2>.+?))?|"
    r"(?:automate|set up|add|make|create|schedule)\s+(?:a\s+)?(?:weekly\s+)?reminder\s+(?:for\s+)?every\s+"
    + _EVERY.replace("(", "(?P<day2>", 1) + r"\s+to\s+(?P<what3>.+?))"
    r"(?:\s+at\s+(?P<h>\d{1,2})(?::(?P<m>\d{2}))?\s*(?P<ap>am|pm)?)?\s*[.!?]?\s*$", re.I)


_REMIND_DAILY = re.compile(
    r"^\s*(?:(?:hey\s+)?mia[,:]?\s+)?(?:please\s+)?(?:can you\s+|could you\s+|would you\s+)?remind me\s+"
    r"(?:(?:to\s+(?P<what1>.+?)\s+)?(?:every|each)\s+(?P<part>morning|day|night|evening|afternoon)|daily)"
    r"(?:\s+at\s+(?P<h>\d{1,2})(?::(?P<m>\d{2}))?\s*(?P<ap>am|pm)?)?(?:\s+to\s+(?P<what2>.+?))?"
    r"(?:\s+at\s+(?P<h2>\d{1,2})(?::(?P<m2>\d{2}))?\s*(?P<ap2>am|pm)?)?\s*[.!]?\s*$", re.I)


def _daily_reminder_reply(context, prompt: str):
    """"Remind me every morning to give the dog his meds", "remind me daily to check the water", in code (the
    eleventh review: it had no home, and the morning briefing took it): a daily event on his calendar from today,
    through add_calendar_event (undoable), at the time said ("at 7", in the evening for "night" or "evening"). None
    otherwise.
    "At 12" with no am or pm sets no time; two times, or a question in the title, are the model's.
    "At 12:30" keeps its time.
    "Every night at 12:30" is half past midnight; "every evening at 12:30" sets no time.
    "Every night at 2:30" is in the small hours; "every morning at 12:30" sets no time."""
    from datetime import date as _date

    found = _REMIND_DAILY.match(prompt.replace("’", "'"))
    if not found:
        return None
    what = (found.group("what1") or found.group("what2") or "").strip().rstrip(",")
    what = re.sub(r",?\s+(?:or|and|but)\s+(?:is|would|should|will|do|does|can)\b.*$", "", what, flags=re.I).strip()
    # an aside or a question is no part of it, nor a second time ("at 7 to take meds at 9": the twelfth review)
    if not what or "?" in what or re.search(r",\s*(?:is|was|do|does|should|would|can|could)\b", what, re.I) \
            or (found.group("h") and found.group("h2")) \
            or (re.search(r"\bat\s+\d{1,2}(?::\d{2})?\s*(?:am|pm)?\b", what, re.I) and (found.group("h") or found.group("h2"))):
        return None
    args = {"title": what[:1].upper() + what[1:], "date": _date.today().isoformat(), "recurrence": "daily"}
    hour_said, minute_said, ap = (found.group("h") or found.group("h2"), found.group("m") or found.group("m2"),
                                  (found.group("ap") or found.group("ap2") or "").lower())
    if hour_said and int(hour_said) == 12 and not ap and not minute_said:
        hour_said = None  # "every night at 12": noon or midnight? no time rather than a wrong one ("12:30" is kept)
    part = (found.group("part") or "").lower()
    if hour_said and int(hour_said) == 12 and not ap and part in ("evening", "morning"):
        hour_said = None  # "every evening at 12:30" isn't clear: no time rather than a wrong one
    if hour_said and int(hour_said) == 12 and not ap and part == "night":
        ap = "am"  # "every night at 12:30" is half past midnight (the fourteenth review: it had been noon)
    if hour_said and 1 <= int(hour_said) <= 4 and not ap and part == "night":
        ap = "am"  # "every night at 2:30" is in the small hours, never the afternoon (the fifteenth review)
    if hour_said:
        hour, minute = int(hour_said), int(minute_said or 0)
        later = ap == "pm" or (not ap and part in ("night", "evening", "afternoon"))
        hour += 12 if later and hour < 12 else 0
        hour = 0 if ap == "am" and hour == 12 else hour
        if hour < 24 and minute < 60:
            args["time"] = f"{hour:02d}:{minute:02d}"
    try:
        return context.assistant_actions.execute(context, "add_calendar_event", args)
    except Exception:
        log.exception("Couldn't put the daily reminder on the calendar")
        return None


_REMIND_MONTHLY = re.compile(
    r"^\s*(?:(?:hey\s+)?mia[,:]?\s+)?(?:please\s+)?(?:can you\s+|could you\s+|would you\s+)?(?:"
    r"remind me (?:to|about)\s+(?P<what>.+?)\s+(?:every month|each month|monthly|once a month)|"
    r"remind me (?:every|each) month,?\s+to\s+(?P<what3>.+?)|"
    r"(?:every|each) month,?\s+remind me to\s+(?P<what2>.+?))"
    r"(?:\s+on the (?P<day>\d{1,2})(?:st|nd|rd|th)?)?\s*[.!]?\s*$", re.I)


def _monthly_reminder_reply(context, prompt: str):
    """"Remind me to change the furnace filter every month" (or "remind me every month to ..."), in code (the live
    sweep, 2026-11-25: the model called
    add_maintenance_task for a furnace he hasn't listed, and it was refused): a monthly event on his calendar, from
    today, or from the next day of the month he names ("on the 1st"), through add_calendar_event (undoable). None
    otherwise, and None for a bill (his bill tools remind him of those)."""
    from datetime import date as _date

    found = _REMIND_MONTHLY.match(prompt.replace("’", "'"))
    if not found:
        return None
    what = (found.group("what") or found.group("what2") or found.group("what3") or "").strip().rstrip(",")
    if not what or "?" in what or re.search(r"\b(?:pay|bills?|rent|mortgage|loan)\b", what, re.I) \
            or re.search(r"\b(?:every|each)\b", what, re.I):
        return None
    today = _date.today()
    start = today
    if found.group("day"):
        day = int(found.group("day"))
        if not 1 <= day <= 28:
            return None  # the 29th to the 31st aren't in every month: the model asks
        start = today.replace(day=day)
        if start < today:
            start = (start.replace(month=start.month % 12 + 1, year=start.year + (start.month == 12)))
    args = {"title": what[:1].upper() + what[1:], "date": start.isoformat(), "recurrence": "monthly"}
    try:
        return context.assistant_actions.execute(context, "add_calendar_event", args)
    except Exception:
        log.exception("Couldn't put the monthly reminder on the calendar")
        return None


def _weekly_reminder_reply(context, prompt: str):
    """"Remind me every Monday to check the water filter", "can you automate a reminder every Monday to ...", in code
    (live sweep, 2026-11-25: no tool was called, and the model promised a notification about the electric bill): a
    weekly event on his calendar from the next one of that weekday, through add_calendar_event (undoable). None
    otherwise.
    An aside (", or is that too much?") and a time said at its end ("at 9 tonight", "at noon") come out of the
    title."""
    from datetime import date as _date, timedelta

    found = _REMIND_EVERY.match(prompt.replace("’", "'"))
    if not found:
        return None
    what = (found.group("what1") or found.group("what2") or found.group("what3") or "").strip().rstrip(",")
    weekday = (found.group(2) or found.group("day2") or "").lower()
    # an aside or a question is no part of it (the tenth review: "..., or is that too much?" had been the title)
    what = re.sub(r",?\s+(?:or|and|but)\s+(?:is|would|should|will|do|does|can)\b.*$", "", what, flags=re.I).strip()
    if not what or not weekday or "?" in what:
        return None
    clock = re.search(r"\s+at\s+(noon|midnight|\d{1,2})(?::(\d{2}))?\s*(am|pm)?(?:\s+(tonight|in the (?:morning|"
                      r"afternoon|evening)|at night))?\s*$", what, re.I)
    if clock and not found.group("h"):  # "check the filter at 9 tonight", "at noon": the time, out of the title
        what = what[:clock.start()].strip()
        word, part = clock.group(1).lower(), (clock.group(4) or "").lower()
        hour = 12 if word == "noon" else 0 if word == "midnight" else int(word)
        if word.isdigit():
            ap = (clock.group(3) or "").lower()
            later = ap == "pm" or (not ap and any(w in part for w in ("tonight", "evening", "night", "afternoon")))
            hour += 12 if later and hour < 12 else 0
            hour = 0 if ap == "am" and hour == 12 else hour
        if hour < 24:
            found_time = f"{hour:02d}:{int(clock.group(2) or 0):02d}"
        else:
            found_time = ""
    else:
        found_time = ""
    today = _date.today()
    first = today + timedelta(days=(_WEEKDAYS.index(weekday) - today.weekday()) % 7)
    args = {"title": what[:1].upper() + what[1:], "date": first.isoformat(), "recurrence": "weekly"}
    if found_time:
        args["time"] = found_time
    if found.group("h"):
        hour, minute = int(found.group("h")), int(found.group("m") or 0)
        hour += 12 if (found.group("ap") or "").lower() == "pm" and hour < 12 else 0
        hour = 0 if (found.group("ap") or "").lower() == "am" and hour == 12 else hour
        if hour < 24 and minute < 60:
            args["time"] = f"{hour:02d}:{minute:02d}"
    try:
        return context.assistant_actions.execute(context, "add_calendar_event", args)
    except Exception:
        log.exception("Couldn't put the weekly reminder on the calendar")
        return None


def _reminder_reply(context, prompt: str, titled: bool = False):
    """"Remind me to check the oil Saturday", in code (live sweep, 2026-11-25: offered the alarms, the model called no
    tool and said "You've been reminded"): what and the day his words name (and a time, when said) go on his calendar
    through add_calendar_event, so it's undoable like any change of hers. A time with no day stays the alarms'; a
    repeating one ("every Saturday") the model's. None otherwise.
    "Tonight" or "evening" with an hour and no am or pm is the evening's.
    Evening only for "tonight" or a day's evening; "tonight at 12" sets no time.
    The day first is the same ("remind me tomorrow at 9 to call the vet", `_REMIND_FIRST`: the live sweep, where the
    model had written its alarm call out as text), its date from the day said first, never one in the task. An hour
    from 1 to 5 with no am, pm or morning is the afternoon ("tomorrow at 3").
    "Morning" counts only in the day and time, never in the task ("the morning glories"). Said the other way, the
    day is the one after the task, never one inside it ("remind me to send the invoice by Friday on Monday": the
    Fable review). A task ending on "before", "by", "and" or "or" is a deadline, the model's ("order feed before
    Friday": the cross-route review, 2026-11-26). A part of the day with no hour ("Saturday morning", "tonight") is
    that part's usual time: 8am, 2pm, 6pm, 8pm, never one already gone today ("tonight" said at 9pm sets no time).
    A weekday said on that same weekday is next week's ("on Monday" said on a Monday), unless it's "this Monday".
    "Remind me to do that Saturday" is the conversation's (`_then_reply` knows what "that" is and hands it back
    `titled`, "follow up on: <his question>", so the day and time handling here stays), never "Do that". The hour said before the
    day is read too ("feed the chickens at 6 tonight" is "Feed the chickens" at 6 pm: a sweep, 2026-12-03)."""
    first = _REMIND_FIRST.match(prompt.replace("’", "'"))
    day_words = None
    if first:
        prompt = f"{first.group('lead')} to {first.group('what')} {first.group('when')}"
        day_words = first.group("when")  # the day he said first, never one in the task (the eighteenth review)
    found = _REMIND_ON.match(prompt.replace("’", "'"))
    if not found or re.search(r"\b(?:every|each)\b", found.group(1), re.I):
        return None
    if day_words is None:  # the day said after the task, never one inside it ("send the invoice by Friday on Monday")
        day_words = prompt.replace("’", "'")[found.end(1):]
    what = found.group(1).strip().rstrip(",")
    hour_said, minute_said, half_said = found.group(3), found.group(4), found.group(5)
    trailing = re.match(r"(.+?)\s+at\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?$", what, re.I)
    if trailing and not hour_said:  # "feed the chickens at 6 tonight": the hour said before the day (a sweep)
        what, hour_said, minute_said, half_said = trailing.group(1), trailing.group(2), trailing.group(3), trailing.group(4)
    if not titled and (re.fullmatch(r"(?:do |look into |check on |deal with |get to |work on |start on )?(?:that|it|"
                                    r"this)", what, re.I) or (what.lower() == "do" and re.search(r"\bdo this\b",
                                                                                                prompt, re.I))):
        return None  # "remind me to do that Saturday": what "that" is is the conversation's (_then_reply)
    if re.search(r"\b(?:before|by|until|till|after|and|or|on|for)$", what, re.I):
        return None  # "order feed before Friday" is a deadline, not an event called "Order feed before" (cross-route review)
    args = with_his_day("add_calendar_event", {"title": what[:1].upper() + what[1:]}, day_words)
    evening = re.search(r"\btonight\b|\b(?:this|tomorrow|" + "|".join(_WEEKDAYS) + r")\s+(?:evening|night)\b", day_words,
                        re.I)  # never "night crawlers" or "game night saturday" (the eighth review)
    if "date" not in args:
        return None
    from datetime import date as _date, timedelta as _days

    if (str(args["date"]) == _date.today().isoformat() and re.search(r"\b(?:" + "|".join(_WEEKDAYS) + r")\b", day_words, re.I)
            and not re.search(r"\b(?:today|tonight|this)\b", day_words, re.I)):
        args["date"] = (_date.today() + _days(days=7)).isoformat()  # "on Monday" said on a Monday: next Monday
    if hour_said:
        hour, minute = int(hour_said), int(minute_said or 0)
        if evening and not half_said and hour == 12:
            hour = 99  # "tonight at 12": noon or midnight? no time rather than a wrong one
        # "morning" in the day and time, never in the task ("check the morning glories saturday at 4", the nineteenth)
        morning = re.search(r"\bmorning\b", day_words, re.I)
        small = not half_said and not morning and 1 <= hour <= 5  # "tomorrow at 3" is the afternoon (the eighteenth)
        hour += 12 if ((half_said or "").lower() == "pm" or (evening and not half_said) or small) \
            and hour < 12 else 0  # "tonight at 9" is 9 pm (the seventh review)
        hour = 0 if (half_said or "").lower() == "am" and hour == 12 else hour
        if hour < 24 and minute < 60:
            args["time"] = f"{hour:02d}:{minute:02d}"
    else:  # "Saturday morning" with no hour: that part of the day's usual time (the fishing conversation check)
        part = re.search(r"\b(morning|afternoon|evening|night)\b", day_words, re.I)
        named = part.group(1).lower() if part else ("night" if re.search(r"\btonight\b", day_words, re.I) else "")
        from datetime import datetime as _now

        usual = {"morning": 8, "afternoon": 14, "evening": 18, "night": 20}.get(named)
        if usual is not None and str(args.get("date")) == _now.now().date().isoformat() and _now.now().hour >= usual:
            named = ""  # "tonight" at 9pm: never a time already gone (the Fable review)
        if named:
            args["time"] = {"morning": "08:00", "afternoon": "14:00", "evening": "18:00", "night": "20:00"}[named]
    try:
        return context.assistant_actions.execute(context, "add_calendar_event", args)
    except Exception:
        log.exception("Couldn't put the reminder on the calendar")
        return None


def _next_lesson_reply(context, prompt: str):
    """"What's my next guitar lesson?", read only, in code (core/assistant_path_actions.next_lesson_reply); None
    otherwise."""
    from core.assistant_path_actions import next_lesson_reply

    try:
        return next_lesson_reply(context, prompt)
    except Exception:
        log.exception("Couldn't say the next lesson")
        return None


# "...and 2 hours on the shed" inside what money was for: a second thing, never part of the first (_two_things_reply)
_AND_HOURS = re.compile(r"\band\s+(?:i\s+\w+(?:\s+in)?\s+)?(?:\d+(?:\.\d+)?|an?|one|two|three|four|five|six|seven|"
                        r"eight|nine|ten|eleven|twelve|half an?)(?: and a half)?\s*(?:hours?|hrs?|minutes?|mins?)\b",
                        re.I)
_AMOUNT = r"(?:\$\s?(?P<d>\d[\d,]*(?:\.\d{1,2})?)|(?P<n>\d[\d,]*(?:\.\d{1,2})?)\s*(?:dollars|bucks))"
_SPENT = re.compile(r"^\s*(?:i\s+)?(?:just\s+)?(?:spent|paid|dropped)\s+" + _AMOUNT + r"\s+(?:on|for)\s+(?P<what>.+?)"
                    r"\s*[.!]*\s*$", re.I)
# "I spent $40 at Tractor Supply (on fencing)": a store's own name, capitalised, kept beside what it was for (a sweep,
# 2026-12-03); never a time, a day, a season or an event ("at 3pm", "at the end of the month", "at the door": the
# review), which stay the model's
_SPENT_AT = re.compile(r"^\s*(?:[Ii]\s+)?(?:just\s+)?(?:spent|paid|dropped)\s+" + _AMOUNT + r"\s+at\s+(?P<store>[A-Z][\w'&.-]*"
                       r"(?: [A-Z][\w'&.-]*){0,3})(?:\s+(?:on|for)\s+(?P<what>[^.!?]+?))?\s*[.!]*\s*$")
_NOT_A_STORE = re.compile(r"^(?:Christmas|Easter|Thanksgiving|Halloween|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|"
                          r"Sunday|January|February|March|April|May|June|July|August|September|October|November|"
                          r"December|Noon|Midnight|Lunch|Dinner|Breakfast|Closing|Church|School|Work|Home)\b")
_BOUGHT = re.compile(r"^\s*(?:i\s+)?(?:just\s+)?(?:bought|purchased)\s+(?P<what>.+?)\s+for\s+" + _AMOUNT +
                     r"\s*[.!]*\s*$", re.I)
# What it was for, by its words: the budget's categories (core/budget_manager.EXPENSE_CATEGORIES)
_SPENT_ON = (
    # the Fable review (2026-11-25): "chicken wire" and "the chicken coop" had been Groceries, "a board game" lumber
    ("Building Materials", r"\bchicken (?:coop|wire|run|tractor)\b|\bhardware cloth\b|\bfencing\b"),
    ("Entertainment", r"\b(?:board|video|card) games?\b"),
    ("Medical", r"\bhay fever\b|\ballerg\w*\b"),
    ("Groceries", r"\bchicken (?:breasts?|thighs?|wings?|legs?|drumsticks?|nuggets?|tenders?)\b|\bwhole chicken\b"),
    ("Animals & Feed", r"\b(?:feed|hay|straw|bedding|vet|chicks|scratch|oyster shell|dog food|cat food|kibble|goats?|"
                       r"(?:chicken|hen|goat|pig|pet|horse|rabbit) food|food for (?:the )?(?:dogs?|cats?|chickens|hens|"
                       r"goats|pigs|horses|rabbits|animals|pets)|pet supplies|"
                       r"horses?|pigs?|piglets?|livestock|lambs?|calf|calves)\b"),
    ("Groceries", r"\b(?:groceries|grocery|milk|bread|eggs|meat|produce|chicken|food|walmart|aldi|kroger|costco)\b"),
    ("Maintenance", r"\b(?:repairs?|fix(?:ing|ed)?|plumber|electrician|mechanic|parts)\b"),
    ("Transportation", r"\b(?:gas|fuel|diesel|gasoline|oil change|tires?|parking|toll)\b"),
    ("Building Materials", r"\b(?:lumber|2x\d+s?|plywood|screws|nails|concrete|fence|posts?|shingles|boards?)\b"),
    ("Tools & Equipment", r"\b(?:tools?|saw|drill|bits?|blade|clamps?|sander|router)\b"),
    ("Medical", r"\b(?:doctor|dentist|pharmacy|prescription|meds|medicine)\b"),
    ("Entertainment", r"\b(?:movie|movies|game|games|concert|streaming)\b"),
)
# A bill, rent, a loan, a card or a utility is a bill paid (mark_bill_paid and the debt tools), never a stray
# expense; money paid back isn't spending; a quote, an offer, a refund or a job is money that wasn't spent (the
# eleventh review: "I got a quote for $3,000" had been an expense)
_NOT_SPENDING = re.compile(r"\b(?:bills?|rent|loan|mortgage|card|insurance|invoice|deposit|back|internet|electricity|"
                           r"electric|phone bill|cable|utilit\w*|subscription|quote|offer|refund|raise|bonus)\b|"
                           r"\b(?:my|the) phone$|^(?:the|a|that) job$", re.I)  # his phone, or a job: his bill tools
# A person, not a thing: "I paid $100 for Sarah", "I spent $50 on him" (the twelfth review); a name counts only when
# it's someone he knows (`_known_person`), never Netflix, Costco or Uber (the thirteenth)
_A_PERSON = re.compile(r"(?:him|her|them|you|us|me|(?:my|the|our) (?:wife|husband|son|daughter|kid|kids|mom|dad|"
                       r"mother|father|brother|sister|friend|girlfriend|boyfriend|grandkids|grandson|granddaughter|"
                       r"parents|in-laws|nephew|niece|aunt|uncle|cousin|grandma|grandpa))", re.I)


def _known_person(context, words: str) -> bool:
    """Whether the words are only the name of someone in his people or his customers.
    A first name counts only written as a name (capitalized): "gas" is never Gas Station Co."""
    said = " ".join(str(words or "").split())
    full, first = set(), set()
    people = getattr(context, "relationships", None)
    named = [str(p.name) for p in (people.all_people() if people is not None and hasattr(people, "all_people") else [])]
    book = getattr(context, "business", None)
    named += [str(c.name) for c in (getattr(book, "customers", None) or [])]
    for name in named:
        full.add(name.lower())
        first.add(name.lower().split(" ")[0])
    # a first name only as he wrote a name, capitalized ("Sarah"): "gas" is never Gas Station Co (the fourteenth review)
    return bool(said) and (said.lower() in full or (said[:1].isupper() and said.lower() in first))
_SPENT_WHEN = re.compile(r"\s+(?:on\s+)?(yesterday|today|last week|(?:last\s+)?(?:monday|tuesday|wednesday|thursday|"
                         r"friday|saturday|sunday))$", re.I)


# What's left of "what it was for" that this route can't read whole (the Fable review, 2026-11-25): a day ("two days
# ago", "last night", "on the 20th", "November 20"), a debt or a payment ("my student loans", "the car payment",
# "the truck"), a retraction ("scratch that"), or money that fell ("on the floor")
_DAY_WORDS = (r"\b(?:ago|last|tonight|tomorrow|next|yesterday|on (?:monday|tuesday|wednesday|thursday|friday|"
              r"saturday|sunday)|january|february|march|april|june|july|august|september|october|november|december|"
              r"(?:on|in) (?:jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec)\b|the \d{1,2}(?:st|nd|rd|th)|"
              r"\d{1,2}/\d{1,2})\b")
# (Fable's check: "ground beef", "floor mats", "a week of groceries", "playing cards" are things bought)
_NOT_WHOLE = re.compile(_DAY_WORDS + r"|\b(?:loans?|(?:credit|debit|store|my|the) cards?|mortgages?|payments?|"
                        r"installments?|scratch that|never ?mind|actually|wait|post office|stamps)\b|"
                        r"^(?:the )?(?:floor|ground)$|^(?:the |my |our )?(?:truck|car|house|boat|van)$", re.I)
_DAY_LEFT = re.compile(_DAY_WORDS, re.I)


def _spent_reply(context, prompt: str):
    """"I spent $30 on groceries", "spent 12 dollars on gas", "bought 50 lb of layer feed for $22", in code (brainstorm
    round 14's sweep: the first went to the money month's plan and nothing was kept, the second got small talk, a
    third was only "Noted"): an expense through add_expense, in the budget's category its words name (feed, hay and
    the vet are Animals & Feed), undoable; feed with its weight goes to the flock's feed log (log_feed) when there's a
    flock. Never a question, a bill, rent, a loan, a card or money paid to a person (their own tools). None otherwise.
    Never a quote, an offer, a refund, "it" or two amounts at once; a repair is Maintenance, grocery chicken
    Groceries, goat feed never the hens', and "yesterday" dates it.
    Never money for a person ("for Sarah", "on him"); a weekday said after ("on Monday") is the one just gone.
    A name is a person only when he knows them (`_known_person`): Netflix and Costco are purchases; "last week" or a
    day alone is the model's to ask.
    The bill tools' words are checked again once a day said is cut off ("my phone yesterday"); family words (my
    mother, the kids) are people. Anything left it can't read whole (`_NOT_WHOLE`: another day, a debt, a
    retraction) is the model's (the Fable review). Money paid for one of his bills ("I paid $85 for propane") is that
    bill's to mark paid, never a stray expense (the cross-route review). A second thing after "and" ("...and 2 hours
    on the shed", `_AND_HOURS`) is never part of what it was for: the sentence is `_two_things_reply`'s.
    Gas bought by the gallon for one of his vehicles ("I bought 10 gallons of gas for $35") is a fill-up
    (core/fuel_log: the gallons and odometer kept with the money). "I spent $60 at Walmart on groceries" is kept as
    "Groceries at Walmart" (`_SPENT_AT`: a store's own capitalised name only, never a time, an event or "the door")."""
    said = prompt.replace("’", "'").strip()
    actions = getattr(context, "assistant_actions", None)
    try:
        from core import fuel_log

        if actions is not None and "?" not in said and fuel_log.parse(said) is not None                 and fuel_log.vehicle_named(context, said)[0] is not None:
            return actions.execute(context, "log_fill_up", {"question": said})
    except Exception:
        log.exception("Couldn't keep the fill-up")
    at = _SPENT_AT.match(said)
    if at and not _NOT_A_STORE.match(at.group("store")):  # the store kept beside what it was for (its category's)
        amount = at.group("d") or at.group("n")
        said = f"I spent ${amount} on " + (f"{at.group('what').strip()} at " if at.group("what") else "") + \
            at.group("store")
    found = _SPENT.match(said) or _BOUGHT.match(said)
    if not found or "?" in said:
        return None
    what = found.group("what").strip().rstrip(",.")
    if _NOT_SPENDING.search(what) or re.search(r"\$\s?\d|\b\d+\s*(?:dollars|bucks)\b", what, re.I) \
            or re.fullmatch(r"(?:it|that|this|them|one)", what, re.I) or _AND_HOURS.search(what):
        return None  # two amounts in one ("$5 on a coffee and $10 on gas") are the model's to split
    when = _SPENT_WHEN.search(" " + what)
    day = ""
    if when:  # "spent $30 on groceries yesterday": its day, out of what it was for
        from core.budget_manager import read_date

        said_day = when.group(1).lower()
        if said_day == "last week":
            return None  # which day? the model asks, never today by default (the thirteenth review)
        if re.fullmatch(r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)", said_day):
            said_day = "last " + said_day  # "gas on Monday", said after: the Monday just gone
        day = read_date(said_day) or ""
        what = (" " + what)[:when.start()].strip()
        if _NOT_SPENDING.search(what):
            return None  # "my phone yesterday" is still his phone's bill (the fourteenth review)
    if not what or _A_PERSON.fullmatch(what) or _known_person(context, what):
        return None  # "spent $30 on Monday" names no thing; money for a person is a gift or a debt, not this
    if _NOT_WHOLE.search(what):
        return None  # a day it doesn't read, a debt, a retraction or a dropped bill: the model's (the Fable review)
    amount = float((found.group("d") or found.group("n")).replace(",", ""))
    if amount <= 0:
        return None
    category = next((c for c, words in _SPENT_ON if re.search(words, what, re.I)), "Other")
    weight = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:lb|lbs|pounds?)\b", what, re.I)
    flock = getattr(context, "flock", None)
    try:
        poultry = not re.search(r"\b(?:goats?|horses?|pigs?|hogs?|cattle|cows?|rabbits?|dogs?|cats?|sheep|llamas?|"
                                r"alpacas?)\b", what, re.I)
        if category == "Animals & Feed" and weight and re.search(r"\bfeed\b", what, re.I) and poultry \
                and flock is not None and getattr(flock, "flocks", None):  # goat feed never counts for the hens
            return context.assistant_actions.execute(context, "log_feed", {"pounds": float(weight.group(1)),
                                                                           "cost": amount})
        budget = getattr(context, "budget", None)
        bills = budget.all_bills() if budget is not None and hasattr(budget, "all_bills") else []
        thing = re.sub(r"^(?:the|my|our)\s+", "", what.lower()).strip()
        if any(thing and (thing == b.name.lower() or thing + " bill" == b.name.lower() or b.name.lower() in (thing,
                                                                                               thing.rstrip("s")))
               for b in bills):
            return None  # a bill of his: marking it paid is the bill tool's (the model's), never a stray expense
        args = {"amount": amount, "category": category, "description": what[:1].upper() + what[1:]}
        if day:
            args["date"] = day
        return context.assistant_actions.execute(context, "add_expense", args)
    except Exception:
        log.exception("Couldn't record what he spent")
        return None


def _morning_briefing_reply(context, prompt: str):
    """"Every morning at 7, tell me the weather and my day", "stop the morning briefing", in code
    (core/morning_briefing.reply); None otherwise."""
    from core import morning_briefing

    try:
        return morning_briefing.reply(context, prompt)
    except Exception:
        log.exception("Couldn't set the morning briefing")
        return None


def _job_quote_reply(context, prompt: str):
    """"Write a quote for Sarah's 12 by 16 deck", in code (core/job_quote.reply: the calculators' list, priced from
    the workshop, a draft quote for his yes); None otherwise, and None when a price, labor, a second job, his own
    build or a repair is said with it (the draft would drop them)."""
    from core import job_quote

    # a price, labor, two jobs, his own build or a repair said with it are the model's: the draft would drop them
    # (the Fable review, 2026-11-25)
    if re.search(r"\$\s?\d|\b\d+\s*(?:an|per|/)\s*(?:hour|hr)\b|\blabou?r\b|\bhours?\b|\band an? \d|\band (?:a|the) "
                 r"\d+\s*(?:by|x|foot|ft)|\bi (?:want|plan|need) to build\b|\bmy own\b|\bfor me\b|\brepairs?\b|"
                 r"\bfix\w*\b", prompt, re.I):
        return None
    try:
        return job_quote.reply(context, prompt)
    except Exception:
        log.exception("Couldn't draft the quote")
        return None


_DUE = re.compile(r"^\s*when(?:'s| is| are|s)?\s+(?:my|the|our)\s+(?P<asset>[\w' -]+?)\s+(?:due|next due)\s+for\s+"
                  r"(?:a\s+|an\s+|its\s+|the\s+|new\s+)?(?P<task>[\w' -]+?)\s*\??\s*$", re.I)
# a task with no asset named ("when is my next oil change?", a sweep, 2026-12-01: it went to the model)
_DUE_ANY = re.compile(r"^\s*(?:hey mia,? )?(?:when(?:'s| is| are|s)\s+(?:my|the|our)\s+next\s+(?P<task>[\w' -]+?)"
                      r"(?:\s+due)?|when (?:do|should) (?:i|we) (?:need to )?(?:do |get )?(?:my |the |our |an? )?(?:next )?"
                      r"(?P<task2>[\w' -]+?)(?: done)?(?: next| again)?)\s*\??\s*$", re.I)
_NEEDS = re.compile(r"^\s*(?:my\s+|the\s+|our\s+)(?P<asset>[\w' -]+?)\s+needs\s+(?:a\s+|an\s+|new\s+|its\s+)?"
                    r"(?P<what>[\w' ,-]+?)\s*[.!]?\s*$", re.I)  # "its 30,000 mile service"
# what a need never is: a repeat, a day, a number, a question word, or no task at all (the fifteenth review)
_NOT_A_TASK = re.compile(r"^\s*(?:gas|fuel|gasoline|diesel|work)\s*$|\d+\s*(?:days?|weeks?|months?|years?|st|nd|rd|th)\b|"
                         r"\b(?:to|be|more|some|every|each|soon|today|tomorrow|tonight|next|this|week|month|year|"
                         r"monday|tuesday|wednesday|thursday|friday|saturday|sunday|nothing|it|that|them|"
                         r"how|what|when|why|where|anything|something|help|"
                         # a time, a remark or a list (the seventeenth review: "tires in the spring", "wipers,
                         # badly", "an oil change, a new filter", "3 quarts of oil")
                         r"in|on|at|before|after|by|for|of|with|from|and|or|but|asap|badly|lot|really|again|"
                         r"quarts?|gallons?|liters?)\b|,\s|^(?:\S+\s+){5,}", re.I)
_FILLER = {"new", "the", "its", "his", "her", "our", "and", "replace", "replacement", "replaced"}
# What a need is added from: an upkeep job by name, never any noun after "needs" (the Fable review, 2026-11-25:
# "the truck needs no work", "my truck needs me", "the truck needs a name" had each become a task)
_UPKEEP_JOB = re.compile(r"\b(?:oil|filters?|brakes?|brake pads?|rotors?|tires?|tyres?|battery|batteries|wipers?|"
                         r"wiper blades?|tune-?up|belts?|spark plugs?|plugs?|rotation|alignment|inspection|service|"
                         r"servicing|coolant|antifreeze|transmission|fluid|grease|lube|bearings?|blades?|sharpen\w*|"
                         r"gutters?|caulk\w*|paint\w*|seal\w*|shingles?|roof|chimney|furnace|hoses?|chain|bar oil|"
                         r"air filter|fuel filter|shocks?|struts?|muffler|exhaust|headlights?|bulbs?|registration|"
                         r"tags?|emissions|smog|winteriz\w*|flush|gas cap|caps?|(?:body|brake|engine|paint) work|"
                         r"pump|gauge|fuel \w+|starter|alternator|radiator|thermostat|tune ?up|clutch|windshield|"
                         r"glass|wheel bearings?|u-?joints?|ball joints?|tie rods?|axle|cv joints?)\b", re.I)


def _assets(context) -> list:
    """His maintenance assets' names, lowercased."""
    book = getattr(context, "maintenance", None)
    return [str(a.name).lower() for a in (book.all_assets() if book is not None and hasattr(book, "all_assets") else [])]


def _task_line(context, asset: str, task: str, same: bool = False):
    """The line for that asset's task from his maintenance ("Oil Change (Truck): due in 3 days"), its own asset only
    (the fifteenth review: "truck" lists every vehicle, and the Car's oil change had been said for the truck); None
    when there's none.
    `same`: for a need, only the same task (whole words of the title, a plural as its one), never one sharing a
    word.
    Words are matched by their stems ("a tire rotation" is Rotate Tires), "replace" and "new" left out."""
    listed = context.assistant_actions.execute(context, "list_maintenance_tasks", {"query": asset})

    def words(text):
        """Its words' stems: a plural as its one, a long word by its first five letters ("rotation", "rotated"
        and "rotate" are one), "replace" and "new" left out ("new brake pads" is Replace Brake Pads)."""
        stems = set()
        for w in re.findall(r"[a-z]{3,}", text.lower()):
            if w in _FILLER:
                continue
            w = w[:-1] if len(w) > 3 and w.endswith("s") else w
            stems.add(w[:5])
        return stems

    said = words(task)
    for ln in str(listed).splitlines():
        line = ln.lstrip("- ").strip()
        title, _, rest = line.partition(" (")
        if not said or not rest.lower().startswith(f"{asset.lower()}):"):
            continue
        # asked when it's due, his words among the title's ("tags": Renew Tags); a need already listed only as the
        # same task ("a new battery" is never the Battery check, the sixteenth review)
        if (said == words(title)) if same else said <= words(title):
            return line
    return None


def _upkeep_reply(context, prompt: str):
    """His upkeep in code (the live sweep, 2026-11-25): "when is my truck due for an oil change?" is that task's line
    from his own maintenance (the model had asked for the truck's make and model, or added a task), and "when is my
    next oil change?" with no asset named the line of each asset that has that task (`_DUE_ANY`); "the truck needs
    new brakes" adds the task for that asset (it had tried to mark one complete), only when the asset is one of his
    ("the mower" is his Riding Mower: the said words the end of only one asset's name, never a modifier).
    None otherwise.
    The line is that asset's own (`_task_line`); a need already listed is said, never added twice, and a remark, a
    repeat, a date or a non-task (`_NOT_A_TASK`) is the model's.
    A part or a mileage is a real need ("a new fuel filter", "its 30,000 mile service"); only a lone "gas" or "work"
    isn't.
    A need is added only for an upkeep job by name (`_UPKEEP_JOB`), never "needs me" or "needs a name" (the Fable
    review)."""
    assets = _assets(context)
    said = prompt.replace("’", "'")
    found = _DUE.match(said)
    if found and found.group("asset").lower() in assets:
        line = _task_line(context, found.group("asset"), found.group("task"))
        if line is None:
            return None
        tail = (" Log its reading (its miles or hours) and I'll say when it's due."
                if "no readings" in line.lower() else "")
        return f"{line}.{tail}"
    found = _DUE_ANY.match(said)
    if found and assets:  # no asset named: the task on each of his assets that has it, or the model's
        task = found.group("task") or found.group("task2")
        lines = [ln for ln in (_task_line(context, a, task) for a in assets) if ln]
        if lines:
            tail = (" Log its reading (its miles or hours) and I'll say when it's due."
                    if any("no readings" in ln.lower() for ln in lines) else "")
            return "; ".join(lines) + "." + tail
    found = _NEEDS.match(said)
    if found and found.group("asset").lower() not in assets:
        # "the mower" is his Riding Mower: the said words the end of one asset's name, never a modifier ("the house"
        # is never the House Generator, "the f-150" never the Ford F-250: the Fable review)
        said_words = found.group("asset").lower().split()
        fits = [a for a in assets if said_words and a.split()[-len(said_words):] == said_words]
        if len(fits) == 1:
            said = said[:found.start("asset")] + fits[0] + said[found.end("asset"):]
            found = _NEEDS.match(said)
    if found and found.group("asset").lower() in assets and not _NOT_A_TASK.search(found.group("what")) \
            and _UPKEEP_JOB.search(found.group("what")) \
            and not re.search(r"\b(?:i think|maybe|probably|no|me|you|him|her|name|bigger|smaller)\b", found.group("what"),
                              re.I):
        title = found.group("what").strip()
        line = _task_line(context, found.group("asset"), title, same=True)
        if line is not None:
            return f"That's already on your list: {line}."  # never a second one (the fifteenth review)
        return context.assistant_actions.execute(context, "add_maintenance_task", {
            "asset_name": found.group("asset"), "title": title[:1].upper() + title[1:]})
    return None


_SIZE = r"(?P<l>\d+(?:\.\d+)?)\s*(?:'|ft|feet|foot)?\s*(?:x|by|\u00d7)\s*(?P<w>\d+(?:\.\d+)?)\s*(?:'|ft|feet|foot)?"
_SLAB_ASK = re.compile(r"^\s*(?:hey mia,? )?how (?:much concrete|many (?:bags|yards|cubic yards)(?: of (?:concrete|"
                       r"quikrete|sakrete|premix|mix))?) (?:do (?:i|we) need |would (?:i|we) need |will (?:i|we) need |"
                       r"does it take )?(?:for|to pour) (?:a |an |my |the )?(?:(?P<t0>\d+(?:\.\d+)?) ?(?:\"|in|inch|"
                       r"inches)(?: thick| deep)? (?:slab|pad|floor|patio),? (?:that'?s |of |measuring )?" + _SIZE.replace(
                           "?P<l>", "?P<l0>").replace("?P<w>", "?P<w0>") + r"|" + _SIZE + r" (?:slab|pad|floor|patio)"
                       r"(?: (?P<t>\d+(?:\.\d+)?) ?(?:\"|in|inch|inches)(?: thick| deep)?)?)\s*[?.!]*\s*$", re.I)
_ROOM_ASK = re.compile(r"^\s*(?:hey mia,? )?how many (?:square feet|sq\.? ?ft|square foot) (?:is|are|in) (?:a |an |my |"
                       r"the )?" + _SIZE + r"(?: (?:room|floor|shed|deck|garden|bed|space|area|house|building|shop|"
                       r"barn|cabin|garage|patio|slab|lot|bedroom|kitchen))?\s*[?.!]*\s*$", re.I)


def _size_reply(context, prompt: str, thick_only: bool = False):
    """A slab's concrete and a room's square feet, worked out in code (a sweep, 2026-12-02: each went to the model):
    "how many bags of concrete for a 10x10 slab?" is the calculate_concrete tool with its sizes (4 inches when no
    thickness is said, said as that; the thickness before the size too, "a 6 inch slab 10 by 12"; never a footing,
    which is deep), and "how many square feet is a 10 by 12 room?" its length times width (never a side of 0). None
    otherwise. `thick_only`: only a slab with its thickness said, ahead of the materials list's 4 inches (the
    review). A pond's or a tank's gallons and what a cubic yard of a material weighs too (core/house_sums
    .water_volume, .yard_weight). "How heavy" is a weight's question too; a tank or a trough stays core/more_sums' fish pond."""
    said = prompt.replace("\u2019", "'")
    found = _SLAB_ASK.match(said)
    if found:
        actions = getattr(context, "assistant_actions", None)
        thick = found.group("t") or found.group("t0")
        if actions is None or (thick_only and not thick):
            return None
        length, width = float(found.group("l") or found.group("l0")), float(found.group("w") or found.group("w0"))
        args = {"length_ft": length, "width_ft": width, "thickness_in": float(thick or 4)}
        out = actions.execute(context, "calculate_concrete", args)
        return out if thick else f"At 4 inches thick: {out}"
    if not thick_only:  # a pond's gallons and a yard's weight (a sweep, 2026-12-02: both went to the model)
        from core import house_sums

        worked = house_sums.water_volume(said) or house_sums.yard_weight(said)
        if worked and re.match(r"\s*(?:hey mia,? )?(?:how many|how much|how heavy|what)\b", said, re.I):
            return worked
    found = _ROOM_ASK.match(said) if not thick_only else None
    if found:
        length, width = float(found.group("l")), float(found.group("w"))
        if length <= 0 or width <= 0:
            return None
        return f"{length:g} by {width:g} feet is {length * width:,.0f} square feet."
    return None


_LED = re.compile(r"\bresistor\b.{0,40}\bleds?\b.{0,30}?\b(\d+(?:\.\d+)?)\s*(?:v|volts?)\b|"
                  r"\bleds?\b.{0,30}?\b(\d+(?:\.\d+)?)\s*(?:v|volts?)\b.{0,30}\bresistor\b", re.I)


def _led_reply(context, prompt: str):
    """"What resistor do I need for an LED on 5 volts?", worked out in code (core/eng_calcs led_resistor: the live
    sweep's model answer had its formula backwards): for a red LED (about 2 V) and a white or blue one (about 3.1 V),
    at 20 mA, rounded up to a stock value. None otherwise.
    Only the plain question: a forward voltage, two voltages, ohms, current, several LEDs or a strip are the
    model's; mains is a warning, and over a quarter watt of heat says to use a 1/2 W resistor.
    A current in mA or several LEDs in words are the model's; mains is over 50 V or said; the resistor is rated
    twice its heat.
    The note gives the rating only, never a heat figure that disagrees with the stock resistor's."""
    found = _LED.search(prompt)
    if not found:
        return None
    # only the plain question (the fifteenth review): a forward voltage or two voltages said, a resistor he has, the
    # current asked, several LEDs or a strip are the model's
    if (re.search(r"\b(?:forward|vf|ohms?|current|amps?|milliamps?|series|parallel|strips?|\d+\s*ma|"
                  r"(?:\d+|two|three|four|five|six|several|multiple|many)\s+leds)\b|\u03a9", prompt, re.I)
            or len(re.findall(r"\d+(?:\.\d+)?\s*(?:v|volts?)\b", prompt, re.I)) > 1):
        return None
    supply = float(found.group(1) or found.group(2))
    if supply > 50 or re.search(r"\bmains\b", prompt, re.I):  # a 5 V wall adapter is no mains (the sixteenth review)
        return ("Don't run an LED from mains through a resistor alone: the resistor would burn (watts of heat), the "
                "LED needs protecting from the reverse half of AC, and it's a shock hazard. Use a bulb or LED made for "
                "mains, or a low-voltage supply (5 or 12 V DC) with a resistor.")
    from core import eng_calcs

    said = []
    for color, forward in (("a red", 2.0), ("a white or blue", 3.1)):
        if supply <= forward:
            continue
        try:
            result = eng_calcs.calculate("led_resistor", {"supply": f"{supply:g} V", "forward": f"{forward:g} V",
                                                          "current": "20 mA"})
        except Exception:  # noqa: BLE001 - a calculation that can't be done is the model's
            return None
        said.append(f"for {color} LED (about {forward:g} V), {result['said'].rstrip('.')}")
        heat = (supply - forward) * 0.02
        rating = next(r for r in (0.25, 0.5, 1, 2, 3, 5) if r >= 2 * heat)  # rated twice its heat
        if rating > 0.25:
            said[-1] += f" (use a {'1/2' if rating == 0.5 else f'{rating:g}'} W resistor)"
    if not said:
        return None
    return ("At 20 mA, " + "; ".join(said) + ". R = (supply - the LED's forward voltage) / current: check your LED's "
            "own forward voltage and current on its datasheet.")


_SPENT_ON_ASK = re.compile(r"^\s*(?:how much (?:money )?(?:did|have) (?:i|we) (?:spend|spent|spended)|what (?:did|have) (?:i|we) "
                           r"(?:spend|spent)) (?:on|at) (?P<what>[\w&' -]+?)"  # a store too (a sweep, 2026-12-03)
                           r"(?:\s+(?P<when>(?:so far )?(?:this|last) (?:week|month|year)|today|yesterday|so far|"
                           r"(?:in|for|during) (?:january|february|march|april|may|june|july|august|september|october|"
                           r"november|december)(?:,? \d{4})?))?\s*\??\s*$", re.I)


_PLANT_WHEN = re.compile(r"^\s*when\s+(?:should|do|can|would)\s+(?:i|we)\s+(?:need to\s+|have to\s+)?(?:start|plant|sow|"
                         r"transplant|put out|set out)"
                         r"\b(?P<rest>.+?)\s*\??\s*$", re.I)
_PLANT_NOW = re.compile(r"^\s*what (?:should|can|could|do) (?:i|we) (?:plant|sow|grow|start (?:planting|seeds|in the "
                        r"garden|now|this month|indoors))(?: (?:now|in the spring|this "
                        r"spring|this month|this week|next|soon|in the garden|this time of year))?\s*\??\s*$", re.I)
_PLANT_FALL = re.compile(r"^\s*(?:hey mia,? )?(?:what (?:should|can|could|do) (?:i|we) (?:plant|sow|grow)(?: (?:in|for) "
                         r"(?:the|a|my|our))? (?:fall|autumn)(?: garden)?|what (?:can|should) (?:i|we) (?:plant|sow|grow) "
                         r"(?:this|next) (?:fall|autumn)|what (?:goes|grows) (?:in|well in) a (?:fall|autumn) garden|when "
                         r"(?:do|should) (?:i|we) (?:plant|start) (?:my|our|a|the) (?:fall|autumn) garden)\s*[?.!]*\s*$",
                         re.I)
_KIT_ASK = re.compile(r"^\s*(?:what\s+(?:should|would|do i|goes|do you)\s+(?:be\s+|go\s+|i\s+(?:put|pack|have|keep|need)\s+|"
                      r"need\s+|put\s+|pack\s+)?(?:in|into|for)\s+|check\s+|am i missing\s+(?:anything\s+)?(?:from|in|for)?\s*)"
                      r"(?:a|an|my|the|our)?\s*(?:72[- ]?hour|go[- ]?|bug[- ]?out|emergency|disaster|get[- ]home)\s*(?:bag|kit)s?"
                      r"\s*\??\s*$", re.I)


def _garden_kit_reply(context, prompt: str):
    """Two of hers the model passed over (the live sweep, 2026-11-25: it answered from what it knew, with a made-up
    frost date, and asked him to log a kit): "when should I start my tomato seeds?" is that crop's dates from his
    own last frost (core/planting_now.say_crop), and "what should be in a 72 hour bag?" the kit against his records
    (core/ready_kit.say). None otherwise, or for a crop she has no dates for.
    Never "when should I start selling tomatoes?" (a verb after start), and the kit only when what's in it is asked.
    Spring and string are crops' words, never a verb ("start spring peas").
    "What should I plant in the spring?" is what's due to plant from his frost (core/planting_now.say_now,
    `_PLANT_NOW`); "what should I plant in the fall?" the fall garden from his first frost (planting_now.say_fall,
    `_PLANT_FALL`); "when should I plant garlic?" is fall's, from his first frost (planting_now.say_garlic); "my last
    frost is April 20" is kept as his frost date (planting_now.keep_frost)."""
    found = _PLANT_WHEN.match(prompt)
    try:
        from core import planting_now as _planting

        kept = _planting.keep_frost(context, prompt)  # "my last frost is April 20": kept, then what's due from it
        if kept is not None:
            return kept
        if _PLANT_FALL.match(prompt):  # the fall garden from his first frost (a sweep, 2026-12-01: spring's frost asked)
            return _planting.say_fall(context)
        if _PLANT_NOW.match(prompt):  # "what should I plant in the spring?": what's due from his frost (the live sweep)
            from core import planting_now

            return planting_now.say_now(context)
        if found and re.match(r"\s*(?!spring\b|string\b)\w+ing\b", found.group("rest")) and not re.match(r"\s*(?:my|the|our)\b",
                                                                                     found.group("rest")):
            return None  # "when should I start selling tomatoes?" is no planting date (the eighteenth review)
        if found:
            from core import planting_now

            if re.search(r"\bgarlic\b(?!\s+(?:chives|mustard))", found.group("rest"), re.I):  # fall-planted: his first frost
                return planting_now.say_garlic(context)
            return planting_now.say_crop(context, found.group("rest")) if planting_now.crop_named(found.group("rest")) \
                else None
        if _KIT_ASK.match(prompt):
            from core import ready_kit

            return ready_kit.say(context)
    except Exception:
        log.exception("Couldn't answer the garden's dates or the kit")
    return None


_TIME_ON = (
    re.compile(r"^\s*(?:please\s+)?(?:log|put down|add|record|track)\s+" + r"(?P<h>(?:\d+(?:\.\d+)?|an?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|half an?)(?: and a half)?\s*(?:hours?|hrs?|minutes?|mins?)(?: and a half)?)" + r"\s+(?:on|to|for|into)\s+(?P<p>.+?)"
               r"(?:\s+(?P<day>today|yesterday))?\s*[.!]?\s*$", re.I),
    re.compile(r"^\s*(?:i\s+)?(?:just\s+)?(?:worked|spent|put in|put)\s+" + r"(?P<h>(?:\d+(?:\.\d+)?|an?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|half an?)(?: and a half)?\s*(?:hours?|hrs?|minutes?|mins?)(?: and a half)?)" + r"\s+(?:on|into|at)\s+(?P<p>.+?)"
               r"(?:\s+(?P<day>today|yesterday))?\s*[.!]?\s*$", re.I),
    re.compile(r"^\s*i\s+worked\s+on\s+(?P<p>.+?)\s+for\s+" + r"(?P<h>(?:\d+(?:\.\d+)?|an?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|half an?)(?: and a half)?\s*(?:hours?|hrs?|minutes?|mins?)(?: and a half)?)" + r"(?:\s+(?P<day>today|yesterday))?\s*[.!]?\s*$", re.I),
)
# what's still open on one of his projects (a whole-turn sweep, 2026-12-03: "what's left to do on the barn?" went to
# the model), its tasks from the Tasks store
_LEFT_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:still )?(?:left|remaining|open|left to do|still to do|to "
                       r"do)|what (?:do|have) (?:i|we) (?:still )?(?:got |have |need )?(?:left )?to do|what(?:'s| is) "
                       r"next) (?:on|for|with) (?:the |my |our )?(?P<p>[a-z0-9' -]{2,40}?)(?: project| build| job)?\s*"
                       r"[?.!]*\s*$", re.I)
_HOURS_ASK = re.compile(r"^\s*how many hours (?:have|did) (?:i|we) (?:put|spent|spend|logged|log|worked|work)\s+(?:in\s+)?"
                        r"(?:into|on|in)\s+(?P<p>.+?)\s*\??\s*$", re.I)
_WORKED_ASK = re.compile(r"^\s*(?:what (?:did|have) i (?:work|been working) on|how (?:many hours|much|long) (?:did|have) i "
                         r"(?:work(?:ed)?|put in|logged)(?: on (?:my )?projects| in (?:the|my) (?:work)?shop)?)\s+"
                         r"(?P<when>today|yesterday|this "
                         r"week|last week)\s*\??\s*$", re.I)


def _project_time_reply(context, prompt: str):
    """The hours he puts into his projects, in code (the live sweep, 2026-11-25: "log 2 hours on the shed build" had
    been a maintenance reading, and "what did I work on yesterday?" read as his workouts): "log 2 hours on the shed",
    "I spent 3 hours on the deck yesterday" or "I worked on the coop for an hour" run log_project_time, only for a
    project of his (core/project_time.project_named); "how many hours have I put into the shed?" and "what did I work
    on this week?" (or "how many hours did I work this week?", the fifth sweep) run project_hours. "Log 2 hours on" something that's neither a project nor one of his machines is
    said as no such project, with his projects' names, only when the words say it's a project ("the shed build"); a
    machine's ("the mower") stays its engine hours, and an oven timer or guitar practice is never one. A day it
    doesn't read is the model's (the Fable review). Money in the project's words ("the shed and $40 on screws") is
    `_two_things_reply`'s, never one project's hours. "What's left to do on the barn?" is its open tasks (`left_on`,
    a sweep, 2026-12-03), only for a project of his. None otherwise."""
    from core import project_time
    from core.budget_manager import read_date

    said = prompt.replace("’", "'")
    actions = getattr(context, "assistant_actions", None)
    if actions is None:
        return None
    try:
        for n, pattern in enumerate(_TIME_ON):
            found = pattern.match(said)
            if found and _DAY_LEFT.search(found.group("p")):
                return None  # "on the deck on Saturday", "two days ago": a day it doesn't read is the model's
            if found and re.search(r"\$\s?\d|\b\d+\s*(?:dollars|bucks)\b", found.group("p"), re.I):
                return None  # "2 hours on the shed and $40 on screws": both halves are _two_things_reply's
            if found and n == 0 and project_time.project_named(context, found.group("p")) is None \
                    and re.search(r"\b(?:build|project|job|remodel|rewire|renovation|reno|addition)\b", found.group("p"),
                                  re.I):
                named = project_time._words(found.group("p"))
                if not any(named & project_time._words(a) for a in _assets(context)):
                    # "log 2 hours on the shed build" with no such project: said so with his projects, never a
                    # machine's hours (the live check); "log 2 hours on the mower" stays its engine's reading
                    return actions.execute(context, "log_project_time", {"project": found.group("p"), "hours": 1})
            if found and project_time.project_named(context, found.group("p")) is not None:
                hours = project_time.hours_said(found.group("h"))
                if not hours or hours > 24:
                    return None
                args = {"project": found.group("p"), "hours": hours}
                if (found.group("day") or "").lower() == "yesterday":
                    args["date"] = read_date("yesterday") or ""
                return actions.execute(context, "log_project_time", args)
        found = _HOURS_ASK.match(said)
        if found and project_time.project_named(context, found.group("p")) is not None:
            return actions.execute(context, "project_hours", {"project": found.group("p")})
        found = _LEFT_ASK.match(said)
        project = project_time.project_named(context, found.group("p")) if found else None
        if project is not None and getattr(context, "tasks", None) is not None:
            return left_on(context, project)
        found = _WORKED_ASK.match(said)
        if found:
            return actions.execute(context, "project_hours", {"period": found.group("when").lower()})
    except Exception:
        log.exception("Couldn't log or read his project hours")
    return None


_TWO_THINGS = re.compile(
    r"^\s*(?P<left>.+?)\s*,?\s+and\s+(?:then\s+)?(?P<right>(?:i\s+(?:also\s+)?(?:just\s+)?(?:spent|paid|dropped|bought|"
    r"purchased|worked|put in|put|logged)\s.+|(?:also\s+)?(?:\$\s?\d|\d[\d,.]*\s*(?:dollars|bucks|hours?|hrs?|minutes?|"
    r"mins?)\b|\d+(?:\.\d+)? and a half (?:hours?|hrs?)\b|(?:an?|one|two|three|four|five|six|seven|eight|nine|ten|"
    r"eleven|twelve|half an?)(?: and a half)?\s+(?:hours?|hrs?|minutes?|mins?)\b).*))$", re.I)


def _one_thing(context, clause: str) -> str:
    """Pure logic. Which of her two logging routes a clause is whole for: "money" ("I spent $40 on screws"), "time"
    ("I spent 2 hours on the shed", a day it reads), or "" for neither."""
    found = _SPENT.match(clause) or _BOUGHT.match(clause)
    if found and "?" not in clause and not re.search(r"\$\s?\d|\b\d+\s*(?:dollars|bucks)\b", found.group("what"),
                                                     re.I) and not _AND_HOURS.search(found.group("what")):
        return "money"
    for pattern in _TIME_ON:
        found = pattern.match(clause)
        if found and not re.search(r"\$\s?\d", found.group("p")) and not _DAY_LEFT.search(found.group("p")):
            return "time"
    return ""


def _no_such_project(context, clause: str):
    """The hours half `_project_time_reply` turned down: log_project_time's own answer (no such project, and his
    projects' names; nothing kept) only when the words say it's a project ("the porch build") and it isn't one of his;
    a project of his it turned down (30 hours), "the phone", "hold" or one of his machines ("the mower") handed back
    as None (the Fable review, 2026-11-26)."""
    from core import project_time

    for pattern in _TIME_ON:
        found = pattern.match(clause)
        if found:
            if project_time.project_named(context, found.group("p")) is not None or not re.search(
                    r"\b(?:build|project|job|remodel|rewire|renovation|reno|addition)\b", found.group("p"), re.I):
                return None
            named = project_time._words(found.group("p"))
            if any(named & project_time._words(a) for a in _assets(context)):
                return None
            return context.assistant_actions.execute(context, "log_project_time",
                                                     {"project": found.group("p"), "hours": 1})
    return None


def _two_things_reply(context, prompt: str):
    """Two things in one sentence (brainstorm round 18): "I spent $40 on screws and 2 hours on the shed", "I paid $5
    for coffee and $10 for gas", each half through its own code (an expense by `_spent_reply`, a project's hours by
    `_project_time_reply`) and said back together. A half with no verb takes "I spent"; a day said at the end
    ("...yesterday", or one after the first half) is both halves', never added beside another day. Never a question.
    Only when both halves are whole for one of them; if one is then turned down (a
    bill of his, a person), the other's record is said and that half handed back in his words, never dropped; hours on
    no project of his are said as that, with his projects (`_no_such_project`). None otherwise."""
    said = (prompt or "").replace("’", "'").strip()
    found = _TWO_THINGS.match(said)
    if not found or "?" in said or getattr(context, "assistant_actions", None) is None:
        return None  # "...on the shed, right?" is a question, never two records
    left = found.group("left").strip().rstrip(",")
    right = re.sub(r"^also\s+", "", found.group("right").strip(), flags=re.I)
    right = re.sub(r"^i\s+also\s+", "I ", right, flags=re.I)
    if not re.match(r"^i\s", right, re.I):
        verb = re.match(r"^\s*(?:i\s+)?(?:just\s+)?(spent|paid|dropped)\b", left, re.I)
        money = re.match(r"^(?:\$|\d[\d,.]*\s*(?:dollars|bucks)\b)", right, re.I)
        right = f"I {verb.group(1).lower() if verb and money else 'spent'} {right}"  # "paid $85 ... and $40 ..."
    day = re.search(r"\s+(today|yesterday)\s*[.!]*\s*$", right, re.I)
    if day and not _DAY_LEFT.search(left) and not re.search(r"\btoday\b", left, re.I):
        left = f"{left} {day.group(1)}"  # "...and 2 hours on the shed yesterday": both were yesterday
    left_day = re.search(r"\s+(today|yesterday)\s*$", left, re.I)
    if left_day and not day and not _DAY_LEFT.search(right):
        right = f"{right.rstrip('.! ')} {left_day.group(1)}"  # "screws yesterday and 2 hours on the shed"
    kinds = [_one_thing(context, left), _one_thing(context, right)]
    if not all(kinds):
        return None
    replies = []
    for clause, kind in zip((left, right), kinds):
        reply = _spent_reply(context, clause) if kind == "money" else _project_time_reply(context, clause)
        if reply is None and kind == "time":
            reply = _no_such_project(context, clause)
        replies.append((clause, reply))
    kept = [r for _c, r in replies if r]
    if not kept:
        return None
    left_out = [c for c, r in replies if not r]
    return " ".join(kept) + "".join(f' I didn\'t keep "{c}": say it on its own and I\'ll sort it out.'
                                    for c in left_out)


_MAINS = re.compile(r"^(?!.*\b(?:power bill|outlet mall|outlet store|solar panels?|breaker list)\b)(?=.*\b(?:check|test|"
                    r"measure|read)\w*\b)(?=.*\b(?:voltage|volts|power|live|wired|wiring)\b)(?=.*\b(?:outlets?|sockets?|"
                    r"receptacles?|breakers?|breaker panel|electrical panel|panel|wall plugs?|mains)\b)|"
                    r"\b(?:outlets?|sockets?|receptacles?|breakers?|mains)\b.{0,40}\b(?:check|test|measure|read)\w*\b"
                    r".{0,40}\b(?:voltage|volts|power|live)\b|\bis (?:the|this|my|an?) (?:outlet|socket|wire) live\b|"
                    r"\b(?:check|test|tell)\w*\b.{0,20}\b(?:outlets?|sockets?|receptacles?)\b.{0,20}\b(?:live|hot|wired|"
                    r"working|has power|getting power)\b",
                    re.I)
MAINS_REPLY = ("The safe way to check an outlet: a plug-in outlet tester (its lights say whether it's live and wired "
               "right), or a non-contact voltage tester held near it, which beeps at a live wire without touching it. "
               "A multimeter on an outlet means touching live mains: only with a meter rated CAT II or higher, set to AC "
               "volts, probes with finger guards, one hand where you can. If anything reads wrong, or there's heat, "
               "buzzing or a burning smell, switch that breaker off and call an electrician.")


def _mains_reply(context, prompt: str):
    """"How do I check the voltage at an outlet?", in fixed words (the live sweep, 2026-11-25: the model walked him
    through a multimeter on a live outlet, setting it to "V or \u03a9"): a plug-in outlet tester or a non-contact
    tester first, a meter only rated for mains, and the breaker and an electrician when anything's off. None
    otherwise, and None for a vehicle's or a trailer's wiring (never the house's mains)."""
    if re.search(r"\b(?:truck|trailer|car|camper|rv|vehicle|boat|tractor)\b", prompt or "", re.I):
        return None  # a 12-volt outlet or trailer lights aren't the house's mains (cross-route review)
    return MAINS_REPLY if _MAINS.search(prompt or "") else None


_CONVERT = re.compile(r"^\s*(?:please\s+)?(?:convert|change|turn)\s+(?P<v>\d[\d,]*(?:\.\d+)?)\s*(?P<f>[a-z°][\w° .-]*?)\s+"
                      r"(?:to|into|in)\s+(?P<t>[a-z°][\w° .-]*?)\s*[.?!]?\s*$|"
                      r"^\s*how many\s+(?P<t2>[a-z°][\w° .-]*?)\s+(?:are |is )?in\s+(?:a\s+|an\s+)?(?P<v2>\d[\d,]*(?:\.\d+)?)?"
                      r"\s*(?P<f2>[a-z°][\w° .-]*?)\s*\??\s*$|"
                      r"^\s*what(?:'s| is)\s+(?P<v3>\d[\d,]*(?:\.\d+)?)\s*(?P<f3>[a-z°][\w° .-]*?)\s+in\s+"
                      r"(?P<t3>[a-z°][\w° .-]*?)\s*\??\s*$", re.I)


_FISH_WHEN = re.compile(r"\b(?:when(?:'s|s| is)?|what(?:'s| is))\s+(?:a\s+|the\s+)?(?:good|best|right)\s+time\s+(?:of\s+day\s+)?"
                        r"to\s+(?:go\s+)?fish(?:ing)?\b|\bbest time (?:of day )?to (?:go )?fish|\bwhen should i (?:go )?"
                        r"fish(?:ing)?\b|\bshould i (?:go )?fish(?:ing)? (?:today|tomorrow|this weekend|this morning|"
                        r"tonight)\b", re.I)


def _fish_when_reply(context, prompt: str):
    """"When's a good time to fish?", from his own catch log and today's weather (core/catch_log.best_time); None
    otherwise.
    Never a note to keep, "compliments", or a place that isn't his water ("in florida").
    A place is a capitalised name or a state, never "in the pond" or "in winter"."""
    said = str(prompt or "")
    if not _FISH_WHEN.search(said):
        return None
    # never a note to keep, a figure of speech, or a place that isn't his water (the Fable review: "in florida" is the
    # model's, never his own log's)
    if re.match(r"\s*(?:add|note|remind|log|save|write)\b", said, re.I) or re.search(r"\bcompliments?\b", said, re.I) \
            or re.search(r"\bin (?:[A-Z][a-z]+|alabama|alaska|arizona|arkansas|california|colorado|florida|georgia|"
                         r"idaho|illinois|indiana|iowa|kansas|kentucky|louisiana|maine|maryland|michigan|minnesota|"
                         r"mississippi|missouri|montana|nebraska|nevada|ohio|oklahoma|oregon|texas|utah|vermont|virginia|"
                         r"washington|wisconsin|wyoming|canada|mexico)\b", said):
        return None
    from core import catch_log

    try:
        return catch_log.best_time(context)
    except Exception:
        log.exception("Couldn't say when to fish")
        return None


_TIME_NOW = re.compile(r"^\s*(?:hey\s+mia[,:]?\s+)?(?:what(?:'s| is)? (?:the )?time(?: is it)?(?: (?:now|right now))?|what time "
                       r"is it(?: (?:now|right now))?|(?:do you know )?what time it is|what(?:'s| is) (?:the |today'?s )?"
                       r"date(?: today)?|what day is (?:it|today)|what(?:'s| is) today)\s*\??\s*$", re.I)
_DAYS_UNTIL = re.compile(r"^\s*how (?:many|much) (?P<unit>days|weeks|time)(?: is it| are there| left| do i have)? (?:until|"
                         r"till|til|to)\s+(?P<what>.+?)\s*\??\s*$", re.I)
_NUM = r"\d[\d,]*(?:\.\d+)?"
_AREA = re.compile(r"\b(?:square (?:footage|feet|foot)|sq\.? ?ft)\b.{0,25}?(?<![\d,.])(?P<a>" + _NUM + r")\s*(?:'|ft|feet|foot)?\s*"
                   r"(?:by|x)\s*(?P<b>" + _NUM + r")\b|(?<![\d,.])(?P<a2>" + _NUM + r")\s*(?:by|x)\s*(?P<b2>" + _NUM +
                   r")\b.{0,25}\b(?:in square feet|square (?:footage|feet)|sq\.? ?ft)\b", re.I)
# a measure that isn't feet, a quote, lumber or a rug's size is the model's (the Fable review)
_NOT_AREA = re.compile(r"\b(?:meters?|metres?|inch(?:es)?|cm|mm|tiles?|rugs?|area code|quote|dollars?|\$|lumber|boards?|"
                       r"2 by 4|2x4|long)\b|\b\d+\s*(?:ft|feet|')\s*\d", re.I)
_LOG_ACTIVITY = re.compile(r"^\s*(?:please\s+)?log (?:a |an |my )?(?P<n>\d+(?:\.\d+)?)[- ]?(?P<unit>minutes?|mins?|hours?|"
                           r"hrs?) (?P<what>walk|run|jog|hike|bike ride|ride|swim|workout|yoga|stretch(?:ing)?|"
                           r"lift(?:ing)?|row(?:ing)?)(?:\s+(?P<day>yesterday|today|this morning|last night))?\s*[.!]?\s*$",
                           re.I)
# a night's sleep said, and the week's asked (a whole-turn sweep, 2026-12-03: both went to the model); "got" only with
# "of sleep" ("I got 6 hours of overtime" is never sleep), and only last night's or no night said
_SLEPT = re.compile(r"^\s*(?:i |we )?(?:only |just |barely |finally )?(?:slept|got) (?:about |around |maybe |only |just |"
                    r"barely |like )?(?P<n>\d{1,2}(?:\.\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|"
                    r"twelve)(?P<half> and a half)? (?:hours?|hrs?)(?P<of> of sleep)?(?: last night)?\s*[.!]?\s*$", re.I)
# water drunk and steps walked (DEC-0302, Zac 2026-12-04): said and asked
_COUNT_WORD = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "half a": 0.5}
_DRANK = re.compile(r"^\s*(?:i |i've |i have )?(?:just )?(?:drank|drunk|had|finished) (?:another )?(?P<n>\d+(?:\.\d+)?|a|an|"
                    r"one|two|three|four|five|six|half a) (?P<unit>glass(?:es)?|cups?|bottles?|oz|ounces?|liters?|litres?|"
                    r"quarts?|pints?) of water(?: today| this morning| so far)?\s*[.!]?\s*$", re.I)
_STEPS_SAID = re.compile(r"^\s*(?:i |i've |i have )?(?:walked|did|got|hit|took|logged) (?P<n>\d{1,3}(?:,\d{3})+|\d{3,6}) steps"
                         r"(?: today| so far| so far today)?\s*[.!]?\s*$|^\s*(?:my )?steps (?:today )?(?:were|are|is|was) "
                         r"(?P<n2>\d{1,3}(?:,\d{3})+|\d{3,6})\s*[.!]?\s*$", re.I)
_WATER_STEPS_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:how much (?P<water>water) (?:have i|did i) (?:drunk|drink|drank|had)(?: today)?|"
                              r"how many (?P<steps>steps) (?:have i|did i) (?:taken|take|walked|walk|done|do|got|get)"
                              r"(?: today| this week)?|how many (?P<steps2>steps) (?:today|this week)|how(?:'s| is) my "
                              r"(?P<water2>water) today)\s*"
                              r"[?.!]*\s*$", re.I)
_SLEEP_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:how (?:did|have) i (?:been )?sleep(?:ing)?|how(?:'s| is| has) my sleep(?: "
                        r"been)?|how much (?:sleep (?:have i been getting|did i get|am i getting)|have i been sleeping))"
                        r"(?: (?:this|the last|the past) week| lately| recently| last night)?\s*[?.!]*\s*$", re.I)
# his water tank's level and the day's power (a whole-turn sweep, 2026-12-03: each went to the model)
_TANK_FULL = re.compile(r"^\s*(?:hey mia,? )?(?:is (?:my|our|the) (?:water |rain ?water )?(?:tank|cistern|barrels?)s? (?:full|"
                        r"empty|low|getting low)|how full is (?:my|our|the) (?:water |rain ?water )?(?:tank|cistern)|how "
                        r"much water is (?:in|left in) (?:my|our|the) (?:water )?(?:tank|cistern|barrels?)|what(?:'s| is) "
                        r"(?:my|our|the) (?:water )?(?:tank|cistern) (?:level|at|reading))\s*[?.!]*\s*$", re.I)
_POWER_TODAY = re.compile(r"^\s*(?:hey mia,? )?how much (?:power|electricity|energy) (?:am i|are we|do i|do we|is the house|does "
                          r"the house) (?:using|use|draw|drawing)(?: today| a day| per day| each day| right now| now)?"
                          r"\s*[?.!]*\s*$", re.I)
# whether to run the generator, from his battery bank's charge (a whole-turn sweep, 2026-12-03: it went to the model)
_RUN_GENERATOR = re.compile(r"^\s*(?:hey mia,? )?(?:should|do) (?:i|we) (?:need to )?(?:run|start|fire up|turn on|kick on) (?:the |"
                            r"my |our )?generator(?: now| today| tonight| yet)?\s*[?.!]*\s*$", re.I)
# what to learn next, from his paths (a whole-turn sweep, 2026-12-03: it went to the model)
_LEARN_NEXT = re.compile(r"^\s*(?:hey mia,? )?(?:what (?:should|can|could) (?:i|we) (?:learn|study) (?:next|now|today|this "
                         r"week)|what (?:should|can|could) (?:i|we) practice next|what(?:'s| is) (?:my )?next (?:lesson|thing to learn|skill(?: to learn)?)|"
                         r"what should i learn)\s*[?.!]*\s*$", re.I)
# his flock's head count (a whole-turn sweep, 2026-12-03: "how many chickens do I have?" went to the model)
_FLOCK_COUNT = re.compile(r"^\s*(?:hey mia,? )?how many (?P<what>chickens|hens|layers|laying hens|roosters|birds) (?:do|have) "
                          r"(?:i|we) (?:got|have|have got)?\s*(?:now|left|in all|altogether|in (?:my|our|the) flock)?"
                          r"\s*[?.!]*\s*$", re.I)
_WORD_HOURS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
               "ten": 10, "eleven": 11, "twelve": 12}
# what he should charge for his own eggs, never a store's price, a recipe or another thing by the dozen
_EGG_PRICE = re.compile(r"\b(?:how much|what) (?:should|could|do|can) (?:i|we) (?:charge|ask|sell|get)\b.{0,25}\b(?:eggs?\b|"
                        r"(?:a|per) dozen\b(?!\s+(?!eggs?\b)[a-z]))|\bprice (?:my|our) eggs\b|\bcharge (?:per|a|for a) dozen\b"
                        r"(?!\s+(?!eggs?\b)[a-z])", re.I)
_NOT_EGG_PRICE = re.compile(r"\b(?:walmart|store|costco|aldi|kroger|grocery|benedict|cupcakes?|donuts?|doughnuts?|cookies?|"
                            r"rolls|bagels?|last (?:week|month)|did i|legal|chickens)\b", re.I)


def _everyday_reply(context, prompt: str):
    """The small everyday answers, in code (the live sweep, 2026-11-25): the time and the date ("I'm not sure what
    time it is"), days until a holiday ("how many days until Christmas?" had said the library's instruction aloud),
    a floor's square footage ("12 by 16": the model had listed a shed's materials), "log a 30 minute walk" through
    log_workout (the model had only said "I'll log it"), and an egg price from his own feed cost per dozen
    (core/flock.figures). None otherwise.
    Only what's its own (the Fable review): today's date for "what's today", a holiday itself in days or weeks, feet
    only (never meters, a rug or a quote), a walk of up to a day (yesterday's too), and what he should charge for
    his own eggs, never a store's price. And (a whole-turn sweep, 2026-12-03) a night's sleep said ("I slept 6 hours
    last night": log_sleep; "got" only with "of sleep", never more than 16 hours, "just" or "finally" only with
    "last night", since a nap would replace the night) and the week's asked ("how did I
    sleep this week?": get_health's sleep), whether he did something he'd tell her he did ("did I feed the chickens
    today?": core/did_it.did_ask; "when did I last feed the fish?", did_it.last_did), water drunk and steps walked said
    and asked (`_DRANK`, `_STEPS_SAID`, `_WATER_STEPS_ASK`: log_water, log_steps, get_health; DEC-0302), what to learn next (core/paths.learn_next), whether to run the generator (from his
    battery's charge: core/power_picture.run_generator), his water tank's level (core/water_budget.tank_said), the
    day's power (core/power_picture.use_today), and his flock's head count ("how many chickens do I have?", from his
    Chickens records, only when he keeps one), the rain his gauge logged ("how much rain did we get this month?",
    core/weather_watch.rain_said), one thing's upkeep ("what's due on the truck?", core/maintenance_said.due_for,
    only for one thing of his named), how long his stores carry him off grid (core/offgrid_runway), and the books he
    said he finished (core/did_it.books_said)."""
    from datetime import datetime as _dt

    said = prompt.replace("’", "'")
    from core.weather_watch import rain_said

    rain = rain_said(context, said)  # "how much rain did we get this month?": his gauge's log (a sweep, 2026-12-04)
    if rain is not None:
        return rain
    from core.maintenance_said import due_for

    upkeep = due_for(context, said)  # "what's due on the truck?": that one thing's upkeep (a sweep, 2026-12-04)
    if upkeep is not None:
        return upkeep
    from core import offgrid_runway

    runway = offgrid_runway.reply(context, said)  # "how long can I go off grid?": his stores, the weakest first
    if runway is not None:
        return runway
    from core.did_it import books_said

    books = books_said(context, said)  # "how many books have I read this year?": the ones he said he finished
    if books is not None:
        return books
    if _TIME_NOW.match(said):
        now = _dt.now()
        if re.search(r"\b(?:date|day|today)\b", said, re.I):
            return f"It's {now:%A}, {now:%B} {now.day}, {now.year}."
        return f"It's {now.strftime('%I:%M %p').lstrip('0')}, {now:%A}."
    found = _DAYS_UNTIL.match(said)
    if found:
        from core import holidays

        what = found.group("what")
        name = holidays.named(what)
        if name is None:
            return None
        left = re.sub(rf"\b(?:{holidays.HOLIDAYS[name][0]})\b", " ", what.lower().replace("’", "'"))
        if re.sub(r"\b(?:the|this year|day)\b|[?.!,]", " ", left).strip():
            return None  # "the day after thanksgiving", "christmas break ends": not the holiday itself
        today = _dt.now().date()
        when = holidays.day_of(name, today.year)
        when = when if when >= today else holidays.day_of(name, today.year + 1)
        days = (when - today).days
        label = name.split(" (")[0]
        if not days:
            return f"{label} is today."
        if found.group("unit").lower() == "weeks":
            return f"About {days / 7:.1f} weeks ({days} days) until {label} ({when:%A}, {when:%B} {when.day})."
        return f"{days} day{'' if days == 1 else 's'} until {label} ({when:%A}, {when:%B} {when.day})."
    found = _AREA.search(said)
    if found and not re.search(r"\b(?:materials?|how many|cost|price|build)\b", said, re.I) and not _NOT_AREA.search(said):
        a = float((found.group("a") or found.group("a2")).replace(",", ""))
        b = float((found.group("b") or found.group("b2")).replace(",", ""))
        return f"{a:g} by {b:g} feet is {a * b:,.0f} square feet." if (a * b).is_integer() else \
            f"{a:g} by {b:g} feet is {a * b:,.2f} square feet."
    from core import did_it

    asked_did = did_it.did_ask(context, said) if did_it.DID_ASK.match(said) else None
    if not asked_did and did_it.LAST_ASK.match(said):  # "when did I last feed the fish?" (did_it.last_did)
        asked_did = did_it.last_did(context, said)
    if asked_did:  # "did I feed the chickens today?": what he said he did (core/did_it; a sweep, 2026-12-03)
        return asked_did
    if _TANK_FULL.match(said):  # "is my water tank full?": its last logged level (core/water_budget.tank_said)
        from core import water_budget

        try:
            level = water_budget.tank_said(context)
        except Exception:
            log.exception("Couldn't say the tank's level")
            level = None
        if level:
            return level
    if _POWER_TODAY.match(said):  # "how much power am I using today?" (core/power_picture.use_today)
        from core import power_picture

        try:
            return power_picture.use_today(context)
        except Exception:
            log.exception("Couldn't say the day's power")
            return None
    if _RUN_GENERATOR.match(said):  # "should I run the generator?": from his battery's charge (core/power_picture)
        from core import power_picture

        try:
            ran = power_picture.run_generator(context)
        except Exception:
            log.exception("Couldn't say whether to run the generator")
            ran = None
        if ran:
            return ran
    if _LEARN_NEXT.match(said):  # "what should I learn next?" (core/paths.learn_next; a sweep, 2026-12-03)
        from core import paths as _paths

        try:
            learned = _paths.learn_next(context)
        except Exception:
            log.exception("Couldn't say what to learn next")
            learned = None
        if learned:
            return learned
    counted = _FLOCK_COUNT.match(said)
    flocks = list(getattr(getattr(context, "flock", None), "flocks", None) or []) if counted else []
    if flocks:  # his flock's head count from its records; none kept is the model's
        hens = sum(int(f.hens or 0) for f in flocks)
        roosters = sum(int(f.roosters or 0) for f in flocks)
        each = "; ".join(f"{f.name}: {int(f.hens or 0)} hen{'s' if int(f.hens or 0) != 1 else ''}"
                         + (f", {int(f.roosters)} rooster{'s' if int(f.roosters) != 1 else ''}" if f.roosters else "")
                         + (f" ({f.breed})" if f.breed else "") for f in flocks)
        lead = (f"{hens} hen{'s' if hens != 1 else ''}" + (f" and {roosters} rooster{'s' if roosters != 1 else ''}"
                                                            if roosters else ""))
        if counted.group("what").lower() == "roosters":  # roosters asked: theirs first
            lead = f"{roosters} rooster{'s' if roosters != 1 else ''} (and {hens} hen{'s' if hens != 1 else ''})"
        return (f"{lead}, from your Chickens records" + (f": {each}." if len(flocks) > 1 or flocks[0].breed else ".")
                + " Meat birds in a batch are counted on their own.")
    slept = _SLEPT.match(said)
    if slept and getattr(context, "health", None) is not None and (slept.group("of") or re.search(r"\bslept\b", said, re.I)) and \
            "log_sleep" in getattr(context.assistant_actions, "_actions", {"log_sleep": 1}):
        word = slept.group("n").lower()
        if re.search(r"\b(?:just|finally)\b", said, re.I) and not re.search(r"\blast night\b", said, re.I):
            word = ""  # "I just slept 2 hours" may be a nap: never put over last night's
        hours = (float(_WORD_HOURS.get(word, word)) + (0.5 if slept.group("half") else 0)) if word else 0
        if 0 < hours <= 16:  # never "slept 20 hours": the model's to ask
            try:
                return context.assistant_actions.execute(context, "log_sleep", {"hours": hours})
            except Exception:
                log.exception("Couldn't log the sleep")
                return None
    health_ok = getattr(context, "health", None) is not None
    tools = getattr(getattr(context, "assistant_actions", None), "_actions", {})
    drank = _DRANK.match(said)
    if drank and health_ok and "log_water" in tools:  # "I drank 2 glasses of water" (DEC-0302)
        n = drank.group("n").lower()
        return context.assistant_actions.execute(context, "log_water", {
            "amount": float(n) if n[0].isdigit() else _COUNT_WORD.get(n, 1), "unit": drank.group("unit").lower()})
    walked = _STEPS_SAID.match(said)
    if walked and health_ok and "log_steps" in tools:  # "I walked 8,000 steps today" (DEC-0302)
        return context.assistant_actions.execute(context, "log_steps", {
            "steps": int((walked.group("n") or walked.group("n2")).replace(",", ""))})
    asked_body = _WATER_STEPS_ASK.match(said)
    if asked_body and health_ok and "get_health" in tools:
        what = "water" if (asked_body.group("water") or asked_body.group("water2")) else "steps"
        return context.assistant_actions.execute(context, "get_health", {"what": what})
    if _SLEEP_ASK.match(said) and getattr(context, "health", None) is not None and "get_health" in getattr(context.assistant_actions, "_actions", {"get_health": 1}):
        try:
            return context.assistant_actions.execute(context, "get_health", {"what": "sleep"})
        except Exception:
            log.exception("Couldn't read the sleep")
            return None
    found = _LOG_ACTIVITY.match(said)
    if found:
        minutes = float(found.group("n")) * (60 if found.group("unit").lower().startswith("h") else 1)
        if not 0 < minutes <= 24 * 60:
            return None  # "a 0 minute walk", "90 hours": the model's to ask
        what = found.group("what").lower()
        args = {"exercises": [f"{minutes:g} minute {what}"], "duration_minutes": minutes}
        if (found.group("day") or "").lower() in ("yesterday", "last night"):
            from core.budget_manager import read_date

            args["date"] = read_date("yesterday")
        try:
            return context.assistant_actions.execute(context, "log_workout", args)
        except Exception:
            log.exception("Couldn't log the activity")
            return None
    if _EGG_PRICE.search(said) and not _NOT_EGG_PRICE.search(said):
        return _egg_price(context)
    return None


def _egg_price(context):
    """What a dozen of his eggs costs him in feed (core/flock.figures, the last 30 days) and how to price from it;
    the general rule when there's no flock or no feed logged."""
    from datetime import date as _date

    flock = getattr(context, "flock", None)
    rows = getattr(flock, "flocks", None) or []
    cost = None
    if rows:
        try:
            from core.flock import figures

            got = figures(rows[0], flock.entries_for(rows[0].flock_id), _date.today())
            cost = got.get("feed_per_dozen") or None
        except Exception:
            log.exception("Couldn't work out the feed cost per dozen")
    from core.region import money

    rule = ("Price from your costs up: feed per dozen, plus cartons (about 50 cents each new), plus something for your "
            "time, then check what farm eggs sell for near you (a farm stand, a feed store's board, local listings) and "
            "sit at or a little under that. Many places need a permit or labeling to sell eggs: check your state's rules.")
    if cost:
        return f"Your feed costs you about {money(cost)} a dozen (the last 30 days). {rule}"
    return "Log your feed and eggs and I'll work out what a dozen costs you. " + rule


_LOAD_WATTS = re.compile(r"^\s*(?:my|the|our)\s+(?P<load>[a-z][\w' -]{1,30}?)\s+(?:uses|draws|pulls|runs at|takes)\s+"
                         r"(?:about\s+|around\s+)?(?P<w>\d[\d,]*)\s*(?:w|watts)\b(?:\s+(?:for|and runs)\s+(?P<h>\d+(?:\.\d+)?)"
                         r"\s*hours?(?: a day)?)?\s*[.!]?\s*$", re.I)


# "my battery is 10 kWh", "our battery bank holds 13.5 kWh": its usable size, for the battery's hours
_BATTERY_SIZE = re.compile(r"^\s*(?:my|our|the)\s+(?:home\s+|house\s+)?(?:battery(?:\s+bank)?|batteries|power\s?wall|"
                           r"battery\s+system)\s+(?:is|are|holds|has|stores|is about|is around)\s+(?:about\s+|around\s+)?"
                           r"(?P<k>\d+(?:\.\d+)?)\s*(?:kwh|kilowatt[- ]hours?)(?:\s+usable)?\s*[.!]?\s*$", re.I)


# "send an invoice to Sarah", "invoice Mike for the table": that order's invoice drafted, never sent (a sweep, 2026-12-03)
_INVOICE_TO = re.compile(r"^\s*(?:hey mia,? )?(?:(?:send|make|draft|write|do)(?: up)? (?:an |the )?invoice (?:to|for) "
                         r"|invoice )(?!(?:me|it|them|him|her|the|my|our|due|is|was|for|number|template)\b)(?P<who>[a-z][a-z' -]{1,40}?)(?:'s order| for (?:the |his |her |their "
                         r")?[a-z][a-z' -]{1,30}?)?\s*[.!?]*\s*$", re.I)
# "should I buy or build a chicken coop?": her build's cost against a bought one (a sweep, 2026-12-03: the deals finder
# had answered)
_BUY_OR_BUILD = re.compile(r"^\s*(?:hey mia,? )?(?:should (?:i|we) (?:buy or build|build or buy|buy|build) (?:a|an|the|my|our)? ?"
                           r"[a-z][a-z -]{2,30}?(?: or (?:build|buy|make) (?:one|it|my own|our own))?|is it cheaper to "
                           r"(?:build|buy) (?:a|an|my own|our own) [a-z][a-z -]{2,30}?(?: or (?:build|buy) (?:one|it))?|"
                           r"(?:buy|build) or (?:build|buy) (?:a|an|the|my|our) [a-z][a-z -]{2,30}?)\s*[?.!]*\s*$", re.I)
_BUY_OR_BUILD_SAID = re.compile(r"\b(?:buy or build|build or buy|or (?:build|buy|make) (?:one|it|my own|our own)|cheaper to "
                                r"(?:build|buy))\b", re.I)
# "add an order for 2 birdhouses for Mike", "Mike ordered a cutting board for $45 due Friday": add_order (a sweep,
# 2026-12-03: it went to the model); "mark Mike's order done", "Mike picked up his order": order_status
_COUNT = (r"\d{1,3}|a dozen|a couple(?: of)?|an?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
          r"fifteen|twenty")  # "a dozen" before "a" (the review)
_DAY_WORD = (r"today|tomorrow|(?:this |next )?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|"
             r"\d{4}-\d\d-\d\d")
# a price "at" is each, "for" the whole order unless said each (the review); a day with or without "due"; when it was
# ordered is never part of what was ordered ("yesterday", "from me": the review)
_ORDER_TAIL = (r"(?i:(?: (?:from|with) (?:me|us))?(?: (?:yesterday|today|this (?:morning|afternoon|week)|last (?:night|"
               r"week)))?(?: (?:for \$?(?P<price>\d[\d,]*(?:\.\d\d)?)(?: (?:total|all together|for (?:all|both|the lot)))?|"
               r"(?:at|for) \$?(?P<each>\d[\d,]*(?:\.\d\d)?)(?: (?:each|apiece|a piece))?(?<=each|iece)|at \$?(?P<each2>"
               r"\d[\d,]*(?:\.\d\d)?)))?(?: (?:due |by |on )?(?P<due>" + _DAY_WORD + r"))?)\s*[.!]?\s*$")
# a name's second word is never a day said after it ("for Sarah tomorrow": the review)
_NAME_2 = r"(?: (?!(?:today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|next|this|due|by|on|for|at)\b)"
_ORDER_ADD = re.compile(r"^\s*(?:hey mia,? )?(?:please )?(?:add|take|put in|write up|new) (?:an |a new |a |the )?order (?:for )?"
                        r"(?:(?P<n>" + _COUNT + r") )?(?P<what>[a-z][a-z' -]{1,40}?) for (?P<who>[a-z]+" + _NAME_2 +
                        r"[a-z]+)?)" + _ORDER_TAIL, re.I)
# "Mike ordered 2 birdhouses": a capitalised name, only for a customer of his and a product he makes (the gate in
# _own_tool_reply: "Mike ordered lunch" is never an order)
_ORDER_ORDERED = re.compile(r"^\s*(?:[Hh]ey [Mm]ia,? )?(?P<who>[A-Z][a-z]+(?: [A-Z][a-z]+)?) (?:just )?ordered (?:(?P<n>"
                            + _COUNT + r") )?(?P<what>[a-z][a-z' -]{1,40}?)" + _ORDER_TAIL)
_ORDER_MARK = re.compile(r"^\s*(?:hey mia,? )?(?:mark (?P<who>[A-Za-z][a-z]+(?: [A-Za-z][a-z]+)?)'s order (?:as )?(?P<st>ready|"
                         r"done|delivered|finished|cancell?ed|picked up)|(?P<who2>[A-Za-z][a-z]+(?: [A-Za-z][a-z]+)?)'s "
                         r"order is (?P<st2>ready|done|delivered|finished|cancell?ed|picked up)|(?P<who3>[A-Z][a-z]+(?: "
                         r"[A-Z][a-z]+)?) (?P<st3>picked up) (?:his|her|their) order)\s*[.!]?\s*$", re.I)
# "what's the next step on the shed?": his project's first open task (core/project_manager.next_step; a sweep,
# 2026-12-03: it went to the model)
_PROJECT_NEXT = re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:the )?next (?:step )?(?:on|for|with) (?:the |my |our )?"
                           r"(?P<what>[a-z0-9][a-z0-9' -]{1,40}?)(?: project)?|what (?:do|should) (?:i|we) do next on (?:the |"
                           r"my |our )?(?P<what2>[a-z0-9][a-z0-9' -]{1,40}?)(?: project)?|what(?:'s| is) left (?:to do )?on "
                           r"(?:the |my |our )?(?P<what3>[a-z0-9][a-z0-9' -]{1,40}?)(?: project)?)\s*[?.!]*\s*$", re.I)
# "add fix the gate to my list": a job is a mission (DEC-0300, Zac 2026-12-04: "basically all tasks are missions"); only
# a job said with its verb, so "add milk to my list" (groceries?) stays the model's to ask
_JOB_VERBS = (r"fix|repair|clean|call|build|paint|mow|split|stack|order|check|replace|change|finish|start|plant|prune|"
              r"weed|haul|move|sort|organi[sz]e|wash|sharpen|oil|grease|patch|seal|hang|install|clear|cut|trim|dig|"
              r"pick up|drop off|return|mail|email|text|write|sell|list|post|price|measure|inspect|winteri[sz]e|"
              r"cover|feed|water|harvest|can|freeze|split|chop|cook|bake|research|look into|set up|tune up|test|"
              r"service|sweep|vacuum|declutter|tidy|deworm|vaccinate|trim|shear|butcher|fence|frame|roof|pour")
_JOB_ADD = re.compile(r"^\s*(?:hey mia,? )?(?:please )?(?:can you |could you )?(?:add|put) (?P<what>(?:" + _JOB_VERBS +
                      r")\b[\w' ,-]{1,60}?) (?:to|on|onto) (?:my|the) (?:to[- ]?do |task |job |chore |mission(?:s)? )?"
                      r"(?:list|missions)\s*[.!?]*\s*$|^\s*(?:hey mia,? )?(?:please )?(?:make|add|start|create) (?:a )?"
                      r"(?:mission|task|to[- ]?do) (?:to |for )?(?P<what2>(?:" + _JOB_VERBS + r")\b[\w' ,-]{1,60}?)\s*"
                      r"[.!?]*\s*$", re.I)
# "when is Mike's order due?": that customer's open orders (list_orders, a sweep, 2026-12-03: it went to the model)
_ORDER_DUE = re.compile(r"^\s*(?:hey mia,? )?(?:when (?:is|are|'s) (?P<who>[A-Za-z][a-z]+(?: [A-Za-z][a-z]+)?)'s? orders? "
                        r"due|when do (?:i|we) (?:owe|need to (?:deliver|finish|have)) (?P<who2>[A-Za-z][a-z]+(?: "
                        r"[A-Za-z][a-z]+)?)'s? orders?(?: done| ready| by)?|what(?:'s| is) (?P<who3>[A-Za-z][a-z]+(?: "
                        r"[A-Za-z][a-z]+)?)'s? orders?(?: status)?)\s*[?.!]*\s*$", re.I)
# "my battery is lead acid", "our batteries are lithium": its chemistry, for when to start the generator (the review)
_BATTERY_TYPE = re.compile(r"^\s*(?:my|our|the)\s+(?:home\s+|house\s+)?(?:battery(?:\s+bank)?|batteries|battery\s+system)\s+"
                           r"(?:is|are)\s+(?:a\s+|an\s+)?(?P<kind>lithium(?:\s+iron\s+phosphate)?|lifepo4|lfp|lead[- ]acid|agm|"
                           r"flooded(?:\s+lead[- ]acid)?|gel|deep[- ]cycle\s+lead[- ]acid)(?:\s+batter(?:y|ies))?\s*[.!]?\s*$", re.I)
# "the battery bank is at 60%", "battery's at 45 percent": its charge now, logged on his Battery Bank source
_BATTERY_CHARGE = re.compile(r"^\s*(?:(?:my|our|the)\s+)?(?:battery\s+bank|(?:house|home|solar)\s+batter(?:y|ies)|batteries|"
                             r"power\s?wall)(?:'s|\s+is|\s+are)?"
                             r"\s+(?:at|on|reads?|showing|down to|up to)\s+(?P<p>\d+(?:\.\d+)?)\s*(?:%|percent)"
                             r"(?:\s+(?:now|right now|charged))?\s*[.!]?\s*$", re.I)


def _battery_charge_kept(context, pct: float):
    """Logs the battery bank's charge through log_energy_reading (on its "Charge" meter, in %; undoable) and says
    how long that carries his essentials. With no "Battery Bank" source yet, says where to add one; None when the
    tools aren't there."""
    actions = getattr(context, "assistant_actions", None)
    store = getattr(context, "energy", None)
    if actions is None or store is None or getattr(context, "actions", None) is None or \
            "log_energy_reading" not in getattr(actions, "_actions", {}):
        return None
    banks = [b for b in store.all_energy_sources() if b.source_type == "Battery Bank"]
    if not banks:
        return ("No battery bank in your Power app yet: add one there (type Battery Bank), and I'll log its charge and "
                "say how long it lasts.")
    try:
        done = actions.execute(context, "log_energy_reading", {"source": banks[0].name, "value": f"{pct:g}%",
                                                               "unit": "%", "meter": "Charge"})
        from core import power_picture

        return f"{done} " + power_picture.say_battery_hours(context)
    except Exception:
        log.exception("Couldn't log the battery's charge")
        return None


# "add 12 lb of venison to the freezer", "put 6 packs of ground beef in the freezer": kept in the pantry (the seventh
# sweep: the model said it was already there and nothing was kept)
_FREEZER_ADD = re.compile(r"^\s*(?:please\s+)?(?:add|put|i put|we put)\s+(?P<q>\d+(?:\.\d+)?)\s*(?P<u>lbs|lb|pounds?|ounces?|"
                          r"oz|kilograms?|kilos?|kg|packages?|packs?|bags?|quarts?|pints?|jars?|bottles?|boxes|box|"
                          r"cans?)?\b\s*(?:of\s+)?(?:the\s+)?(?P<n>[a-z][a-z' -]{1,40}?)\s+(?:to|in|into)\s+(?:the|my|"
                          r"our)\s+(?:chest\s+|deep\s+)?freezer\s*[.!]?\s*$", re.I)
# "drove 34 miles to the Maple duplex for the business": a business trip logged (the seventh sweep: the model chatted)
_BUSINESS_DRIVE = re.compile(r"^\s*(?:i\s+)?(?:just\s+)?drove\s+(?P<m>\d+(?:\.\d+)?)\s*miles?\s+(?:to\s+(?P<w>[\w' -]{2,40}?)\s+)?"
                             r"for\s+(?:the\s+|my\s+|a\s+)?(?:business|client)(?:\s+in\s+(?:the|my)\s+"
                             r"(?P<v>[\w -]{2,30}?))?\s*[.!]?\s*$", re.I)


# the eighth live sweep (2026-12-01): what he tells MIA, kept in code. "The hens laid 9 eggs" had been 9 dozen in the
# pantry, "one of the hens died" small talk about basil, "sold a cutting board for $45" a request for a recipe name,
# "I cut 2 cords of firewood" what he burns, and a gasoline fill a propane grill's hours
# "I used 2 boards of walnut", "used half a sheet of plywood on the shelf": a material of his used, taken off its
# stock (adjust_material_quantity, undoable; a whole-turn sweep, 2026-12-03: it went to the model); only a material
# whose name his words say (the gate), never "I used 2 eggs"
_USED_MATERIAL = re.compile(r"^\s*(?:i |we )?(?:just )?used (?:up )?(?P<n>\d+(?:\.\d+)?|a|an|one|two|three|four|five|six|"
                            r"half an?|a half) (?:(?P<unit>boards?|sheets?|feet|ft|foot|pieces?|lbs?|pounds?|gallons?|"
                            r"quarts?|cups?|bags?|boxes?|rolls?|tubes?|bottles?|cans?|sticks?|lengths?|yards?) (?:of )?)?"
                            r"(?P<what>[a-z0-9][a-z0-9' x-]{1,40}?)(?: (?:on|for) (?:the |my |a )?[a-z][a-z' -]{1,30})?"
                            r"(?: today| this morning| yesterday)?\s*[.!]?\s*$", re.I)
def _unit_one(unit) -> str:
    """Pure logic. A unit in one form to compare: lower case, singular ("boxes" box, "feet" foot, "lbs" pound)."""
    u = " ".join(str(unit or "").lower().split())
    u = {"feet": "foot", "ft": "foot", "lbs": "pound", "lb": "pound", "pcs": "piece"}.get(u, u)
    if u.endswith(("xes", "ches", "shes", "sses")):
        return u[:-2]
    return u[:-1] if u.endswith("s") and not u.endswith("ss") else u


# money owed to him (DEC-0301, Zac 2026-12-04): "Mike owes me $50 for the saw", "I lent Mike $50", "Mike paid me back
# $20", "how much does Mike owe me?" (core/iou_book); a person by name or by who he is to him
# a person: "my brother", "Mike", "Uncle Jim"; never a pronoun or "everyone" (the review: "He owes me $50" kept "He")
_IOU_WHO = (r"(?P<who>(?:[Mm]y |[Oo]ur )?(?:brother|sister|son|daughter|dad|father|mom|mother|uncle|aunt|cousin|friend|"
            r"neighbou?r|buddy|boss|coworker|landlord|tenant)(?: [A-Z][a-z]+)?|(?!(?:He|She|They|It|We|You|I|Everyone|"
            r"Everybody|Someone|Somebody|Nobody|That|This|There|What|Who)\b)[A-Z][a-z]+(?: [A-Z][a-z]+)?)")
_IOU_SAID = re.compile(r"^\s*(?:[Hh]ey [Mm]ia,? )?(?:" + _IOU_WHO + r" (?:still )?owes me|[Ii] (?:lent|loaned|fronted|spotted) "
                       + _IOU_WHO.replace("?P<who>", "?P<who2>") + r") \$\s?(?P<n>\d[\d,]*(?:\.\d\d)?)(?: (?:for|on) "
                       r"(?P<what>[a-z][a-z0-9' -]{1,60}?))?\s*[.!]?\s*$")
_IOU_PAID = re.compile(r"^\s*(?:[Hh]ey [Mm]ia,? )?" + _IOU_WHO + r" (?:paid|gave) me (?:back )?(?:\$\s?(?P<n>\d[\d,]*(?:\.\d\d)?) "
                       r"back|back(?: \$\s?(?P<n2>\d[\d,]*(?:\.\d\d)?))?|the (?:money|\$\s?(?P<n3>\d[\d,]*(?:\.\d\d)?)) (?:back|he owed|she "
                       r"owed|they owed))(?: for (?P<what>[a-z][a-z0-9' -]{1,60}?))?\s*[.!]?\s*$")  # "...for the saw"
_IOU_ASK = re.compile(r"^\s*(?:[Hh]ey [Mm]ia,? )?(?:[Hh]ow much (?:money )?(?:does|do) " + _IOU_WHO + r" (?:still )?owe me|[Ww]hat "
                      r"(?:does|do) " + _IOU_WHO.replace("?P<who>", "?P<who2>") + r" (?:still )?owe me|[Dd]oes "
                      + _IOU_WHO.replace("?P<who>", "?P<who3>") + r" (?:still )?owe me (?:anything|money))\s*\??\s*$")

# MIA Pocket by voice (DEC-0299; a whole-turn sweep, 2026-12-04: both went to the model): its switch and pairing by the
# code its screen shows, each a card for his press (core/pocket_pairing.py); "pair my 3DS" with no code says how
_POCKET_SWITCH = re.compile(r"^\s*(?:hey mia,? )?(?:(?:turn|switch) (?P<on>on|off) (?:mia )?pocket(?: access)?|(?:turn|switch) "
                            r"(?:mia )?pocket (?P<on2>on|off)|(?P<allow>let) (?:mia pocket|my 3ds) (?:reach|in|connect))"
                            r"\s*[.!]?\s*$", re.I)
_POCKET_PAIR = re.compile(r"^\s*(?:hey mia,? )?pair (?:the device|the 3ds|my 3ds|mia pocket|my pocket)(?: with)?(?: (?:code|"
                          r"number))?(?: (?P<code>\d{3} ?\d{3}))?\s*[.!]?\s*$", re.I)

# a unit's own word never names a material alone ("I used a can": the review)
_UNIT_WORDS = {"can", "sheet", "box", "board", "bag", "roll", "tube", "bottle", "stick", "piece", "length", "yard", "foot",
               "ft", "pound", "lb", "gallon", "quart", "cup", "coupon", "pack", "set", "pair"}
# "I made 2 birdhouses today", "finished a cutting board": a product of his made, added to its stock (a whole-turn sweep,
# 2026-12-03: it was only noted as done); a product named whole only (the gate), never "made dinner"
_MADE_PRODUCT = re.compile(r"^\s*(?:i |we )?(?:just )?(?:made|finished|built|completed|turned|carved) (?:making |building )?"
                           r"(?P<n>\d{1,3}|a dozen|a couple(?: of)?|a|an|one|two|three|four|five|six|seven|eight|nine|ten|"
                           r"eleven|twelve) "  # "a dozen" before "a" (the review)
                           r"(?:more )?(?P<what>[a-z][a-z' -]{2,40}?)(?: (?:today|this morning|this afternoon|tonight|"
                           r"yesterday|for the shop|to sell))?\s*[.!]?\s*$", re.I)
_EGGS_LAID = re.compile(r"^\s*(?:the |my |our )?(?:hens|chickens|girls|flock) (?:laid|gave (?:us |me )?)\s*(?P<n>\d{1,3}) eggs?"
                        r"(?: today| this morning| tonight)?\s*[.!]?\s*$|^\s*(?:i |we )?(?:collected|gathered) (?P<n2>\d{1,3}) "
                        r"eggs?(?: today| this morning| tonight| from the coop)?\s*[.!]?\s*$|^\s*(?:i |we )?(?:got|"
                        r"picked up) (?P<n3>\d{1,3}) eggs?(?: from the (?:coop|hens|nest(?: boxes)?)(?: today| this "
                        r"morning| tonight)?| (?:today|this morning|tonight))\s*[.!]?\s*$|^\s*(?:please )?(?:log|record|"
                        r"add) (?P<n4>\d{1,3}) eggs?(?: (?:today|this morning|tonight|for today))?\s*[.!]?\s*$", re.I)
# "log 12 eggs today" (a whole-turn sweep, 2026-12-03: it went to the model); "got 12 eggs" alone
# may be bought: "from the coop" or the day's time says they were collected (the eighth sweep; a sweep, 2026-12-03)
# readings and logs he says as he goes (a whole-turn sweep, 2026-12-03: each went to the model, though a tool keeps it)
# (a battery bank's charge is _BATTERY_CHARGE's, logged on its own source's Charge meter with the hours it carries)
# each source with the units its readings come in, said: solar's kWh, propane's % or gallons, the generator's hours
# or gallons; a bare number or another unit is the model's (the review)
_ENERGY_SAID = re.compile(r"^\s*(?:the )?(?:(?P<sol>solar|panels)(?:'s| is| are)? (?:made|produced|put out|generated|is at|"
                          r"at|read|reads) (?P<v1>\d{1,4}(?:\.\d+)?)\s*(?P<u1>kwh|kilowatt[- ]hours?)|(?P<pro>propane(?: "
                          r"tank)?)(?:'s| is)? (?:at|reads?|shows?|is at) (?P<v2>\d{1,4}(?:\.\d+)?)\s*(?P<u2>%|percent|"
                          r"gallons?|gal)|(?P<gen>generator)(?:'s| is)? (?:at|reads?|shows?|is at) (?P<v3>\d{1,6}(?:\.\d+)?)"
                          r"\s*(?P<u3>hours?|hrs|gallons?|gal))(?: (?:today|this morning|tonight|so far))?\s*[.!]?\s*$", re.I)
# rain said ("rained", "of rain" or the gauge), in the forms core/weather_watch.rain_inches reads; never "we got 3
# inches" alone, which may be snow (the review)
_RAIN_AMOUNT = (r"(?P<{name}>(?:an|half an|a half|a quarter(?: of an)?|three quarters of an|\d+(?:\.\d+)?|\d+/\d+|(?:\d|"
                r"a|one|two|three|four|five|six|seven|eight|nine) tenths? of an) ?(?:inch(?:es)?|in|mm|millimeters?))")
_RAIN_SAID = re.compile(r"^\s*(?:(?:the )?(?:rain )?gauge (?:says|shows|reads|read|had) " + _RAIN_AMOUNT.format(name="a")
                        + r"|(?:it )?rained " + _RAIN_AMOUNT.format(name="a2") + r"|(?:we )?got "
                        + _RAIN_AMOUNT.format(name="a3") + r" of rain(?:fall)?)(?: of rain(?:fall)?)?"
                        r"(?: (?P<w>today|yesterday|last night|overnight|this morning))?\s*[.!]?\s*$", re.I)
# an upkeep job done, a machine's meter read and a bill paid (a whole-turn sweep, 2026-12-03: each went to the model
# though a tool keeps it); each only when his own records hold the thing named
_UPKEEP_DONE = re.compile(r"^\s*(?:i |we )?(?:just )?(?:changed|replaced|rotated|sharpened|cleaned|serviced|greased|"
                          r"flushed|inspected|did|swapped|topped off|put new) (?:the |a |new )?(?P<what>[a-z' -]{2,30}?) "
                          r"(?:on|in|of|for) (?:the |my |our )?(?P<asset>[a-z' -]{2,25}?)(?: (?:for|it was|cost(?: me)?)"
                          r"\s*\$?(?P<cost>\d[\d,]*(?:\.\d{1,2})?)| \$(?P<cost2>\d[\d,]*(?:\.\d{1,2})?))?(?: (?:today|"
                          r"this morning))?\s*[.!]?\s*$", re.I)  # a cost said with "$", "for" or "cost", never "at 84000"
# a job done whose verb fits the task: "inspected" or "cleaned" completes only a task named for that work (the review)
_UPKEEP_VERB_TASK = {"rotated": "rotat", "sharpened": "sharpen", "cleaned": "clean", "greased": "greas",
                     "flushed": "flush", "inspected": "inspect"}
_METER_SAID = re.compile(r"^\s*(?:the |my |our )?(?P<asset>truck|car|van|suv|jeep|tractor|mower|riding mower|atv|utv|side "
                         r"by side|generator|chainsaw|boat|motorcycle|bike)(?:'s)?(?: is at|'s at| has| reads?| shows?| hit| just "
                         r"hit| is showing)\s+(?P<v>\d[\d,]{0,7}(?:\.\d+)?)\s*(?P<u>miles|mi|hours|hrs|k miles)\b(?: on it)?"
                         r"\s*[.!]?\s*$", re.I)
_PAID_BILL_SAID = re.compile(r"^\s*(?:i |we )?(?:just )?paid (?:the |my |our )?(?P<name>[a-z' -]{2,25}?) bill(?: (?:for |of )?\$?"
                        r"(?P<amt>\d[\d,]*(?:\.\d{1,2})?))?(?: (?:today|this morning))?\s*[.!]?\s*$", re.I)
_OWE_SAID = re.compile(r"^\s*(?:[Ii] |[Ww]e )(?:still )?owe (?:the )?(?P<who>[A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)?) \$(?P<amt>\d[\d,]*(?:\.\d{1,2})?)"
                       r"(?: (?:for|from) (?P<why>[a-z][a-z ]{1,30}?))?\s*[.!]?\s*$")  # his own words' capital: a name
# a water tank's level said (a whole-turn sweep, 2026-12-03: "the cistern is at 800 gallons" went to the model);
# "the cistern is 1500 gallons" is its size, never a level (the review)
_TANK_SAID = re.compile(r"^\s*(?:the |my |our )?(?P<tank>(?:rain ?water |water |big |house |barn |garden )?(?:cistern|water "
                        r"tank|tank|rain barrels?|barrels?|ibc(?: tote)?|tote))(?:'s at| is at| is down to| is up to| has(?: got)?| "
                        r"reads| is reading)(?: about| around)? (?P<g>\d[\d,]*(?:\.\d+)?) ?(?:gallons|gal)\b(?: (?:left|in it|now|today))?\s*[.!]?\s*$", re.I)
_FREEZER_AT = re.compile(r"^\s*(?:the |my |our )?(?:chest |upright |deep |shop |garage |house )?freezer(?:'s| is)? (?:at|"
                         r"reads?|says|showing|shows|running at) (?P<t>-?\d{1,2})\s*(?:degrees|°)?\s*(?:(?P<c>c|celsius|"
                         r"centigrade)|f|fahrenheit)?(?: (?:right now|now|today|this morning))?\s*[.!]?\s*$", re.I)
# (a whole sentence about the freezer, "C" read as Celsius: the review)
# "I finished the garage rewire", "the coop build is done" (a whole-turn sweep, 2026-12-03: kept as a generic note)
_PROJECT_DONE = re.compile(r"^\s*(?:(?:i |we )?(?:just |finally )?(?:finished|completed|wrapped up) (?:building )?(?:the |my |"
                           r"our )?(?P<p>[a-z0-9' -]{2,40}?)|(?:the |my |our )?(?P<p2>[a-z0-9' -]{2,40}?) is (?:all )?(?:done|"
                           r"finished|complete|completed))(?: today| this morning| tonight)?\s*[.!]?\s*$", re.I)
_JARS_SAID = re.compile(r"^\s*(?:i |we )?(?:canned|put up|put by|pressure[- ]canned|water[- ]bath canned) (?P<n>\d{1,3}) "
                        r"(?P<size>half[- ]pints?|pints?|quarts?|half[- ]gallons?|jars?)(?: jars?)? of (?P<food>[a-z][a-z "
                        r"'-]{1,30}?)(?: today| this morning| tonight| this weekend)?\s*[.!]?\s*$", re.I)
_HEN_LOST = re.compile(r"^\s*(?:one of (?:the|my|our) (?:hens|chickens)|(?:the|my|our) (?:hen|chicken)|an? (?:hen|chicken)|"
                       r"(?:i|we) lost an? (?:hen|chicken))(?: (?:died|passed(?: away)?|is dead|was killed|got killed|"
                       r"got taken))?(?: (?:to|by) an? "
                       r"(?P<by>fox|hawk|raccoon|coyote|dog|owl|possum|opossum|weasel|bobcat))?(?: (?:last night|today|"
                       r"this morning|overnight))?\s*[.!]?\s*$|^\s*an? (?P<by2>fox|hawk|raccoon|coyote|dog|owl|possum|"
                       r"opossum|weasel|bobcat) (?:got|killed|took) (?:one of (?:the|my|our) (?:hens|chickens)|(?:a|my|"
                       r"our|the) (?:hen|chicken))"
                       r"(?: last night| today| overnight)?\s*[.!]?\s*$", re.I)
_SOLD_ONE = re.compile(r"^\s*(?:i |we )?(?:just )?sold (?P<q>an?|one|two|three|four|five|\d+) (?P<n>[a-z][a-z' -]{1,40}?)"
                       r"(?: to (?P<who>[a-z]+(?: [a-z]+)?))? for "
                       r"\$\s?(?P<a>\d+(?:\.\d{1,2})?)(?: (?:at|on) (?:the )?(?:market|farmers market|etsy|stand))?"
                       r"\s*[.!]?\s*$", re.I)
# "got paid $1200": income with its amount (the eighteenth sweep: "I did X" had kept it as an activity, no money)
_GOT_PAID = re.compile(r"^\s*(?:i |we )?(?:just )?got paid (?:about |around )?\$\s?(?P<a>\d[\d,]*(?:\.\d{1,2})?)(?: dollars)?"
                       r"(?: (?P<d>today|this morning|yesterday))?(?: (?:for|to) (?:the |my |some )?(?P<f>[a-z0-9][a-z0-9' -]"
                       r"{1,40}?))?(?: (?P<d2>today|yesterday))?(?:,? (?:but|and) [^?]{2,60})?\s*[.!]?\s*$", re.I)
_PAY_PERIOD = re.compile(r"^(?:last |this |the |my )?(?:week|month|two weeks|pay ?period|paycheck|shift|overtime)$", re.I)
_CORDS_CUT = re.compile(r"^\s*(?:i |we )?(?:just )?(?:cut|bought|got|picked up) (?P<n>\d{1,2}|a|one|two|three|four|"
                        r"five|six) (?:full )?cords? of (?:fire)?wood(?: today| this week)?\s*[.!]?\s*$", re.I)
_NUMBER = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
# a cord or more burned, off his woodpile (a whole-turn sweep, 2026-12-03: it went to the model); whole cords only, as
# the record counts them
_CORDS_BURNED = re.compile(r"^\s*(?:i |we )?(?:have |'ve )?(?:already |just )?(?:burned|burnt|went through|used up|used|"
                           r"burned through) (?P<n>\d{1,2}|a|one|two|three|four|five|six) (?:full )?cords? of (?:fire)?"
                           r"wood(?: (?:this|last) (?:week|month)| so far| already)?\s*[.!]?\s*$", re.I)
# the ninth sweep: "picked 5 lb of green beans" had been small talk, "I harvested 20 lb of tomatoes" only a note (never
# the harvest log production counts), "I got 8 hens" a note, "bought 25 cornish cross chicks" refused
_HARVESTED = re.compile(r"^\s*(?:i |we )?(?:just )?(?:harvested|picked|dug(?: up)?) (?P<a>\d+(?:\.\d+)?|(?:a|an|one|two|three|"
                        r"four|five|six)(?= (?:lbs?|pounds?|ounces?|oz|quarts?|pints?|cups?|gallons?|bushels?|pecks?|"
                        r"heads?|bunch(?:es)?|ears?|baskets?|kg|dozen)\b)|a dozen|a couple(?: of)?|a few|a handful(?: of)?)"
                        r"\s*(?P<u>lbs|lb|pounds?|ounces?|oz|quarts?|pints?|cups?|gallons?|bushels?|pecks?|heads?|"
                        r"bunch(?:es)?|ears?|baskets?|kg|dozen)?\b\s*(?:of\s+)?(?P<c>[a-z][a-z' -]{1,30}?)"
                        r"(?: (?P<day>today|yesterday|this morning|this afternoon|tonight|last night))?"
                        r"(?: (?:from|out of) (?:the )?(?P<w>garden|greenhouse|bed \d+|[a-z]+ bed|row \d+))?"
                        r"(?: (?:today|yesterday|this morning|this afternoon))?\s*[.!]?\s*$", re.I)
# a crop only: one MIA knows (core/planting_now.crop_named), one of his plantings, or a fruit, berry or herb
_HARVEST_EXTRA = re.compile(r"\b(?:\w*berr(?:y|ies)|apples?|pears?|peach(?:es)?|plums?|cherr(?:y|ies)|grapes?|figs?|"
                            r"apricots?|mushrooms?|basil|parsley|cilantro|dill|mint|oregano|thyme|sage|rhubarb|"
                            r"asparagus|garlic|scallions?|chard|spinach|lettuce|arugula|herbs?)\b", re.I)
_A_FEW = {"a dozen": 12, "a couple": 2, "a couple of": 2, "a few": 3, "a handful": 1, "a handful of": 1}


def _is_crop(context, crop: str) -> bool:
    """Whether his words name a crop: one MIA knows, one of his grow lab's plantings, or a fruit, berry or herb;
    never "a fight", "3 weeds", "2 holes for posts" or "3 ideas"."""
    try:
        from core import harvest_log, planting_now

        return bool(planting_now.crop_named(crop) or harvest_log.growing(context, crop) or _HARVEST_EXTRA.search(crop))
    except Exception:  # noqa: BLE001
        return False


_HENS_ADDED = re.compile(r"^\s*(?:i |we )?(?:just )?(?:(?:bought|picked up|brought home) (?P<n>\d{1,3}|two|three|four|five|six) "
                         r"(?:new )?(?:laying )?(?:hens|pullets)(?: (?:from|at) (?P<w>(?!the (?:grocery|store)\b)"
                         r"[\w' -]{2,30}?))?|(?:got|added) (?P<n2>\d{1,3}|two|three|four|five|six) (?:new )?(?:laying )?"
                         r"(?:hens|pullets)(?: (?:from|at) (?P<w2>(?!the (?:grocery|store)\b)[\w' -]{2,30}?)| to the "
                         r"flock))(?: today| this morning)?\s*[.!]?\s*$", re.I)
_CHICKS_CAME = re.compile(r"^\s*(?:i |we )?(?:just )?(?:got|bought|picked up|brought home) (?P<n>[1-9]\d{0,2}) (?P<b>cornish(?: "
                          r"cross)?|cornish rocks?|freedom rangers?|red rangers?|broilers?|meat birds?|meat)"
                          r" chicks(?: today| this morning)?\s*[.!]?\s*$", re.I)


def _said_number(word: str) -> float:
    """Pure logic. A small number in figures or words."""
    word = word.lower()
    return float(_NUMBER[word]) if word in _NUMBER else float(word)


def _egg_goods(context) -> list:
    """His egg goods: each flock's cartons good, else a Workshop good named for eggs ("Eggs", "Farm Eggs")."""
    book = getattr(context, "craft_recipes", None)
    if book is None:
        return []
    recipes = list(book.all_recipes())
    ids = [f.egg_recipe_id for f in (getattr(getattr(context, "flock", None), "flocks", None) or [])
           if getattr(f, "egg_recipe_id", "")]
    goods = [r for r in recipes if r.recipe_id in ids]
    if not goods:
        goods = [r for r in recipes if re.fullmatch(r"(?:[a-z]+ )?eggs?(?: \(?(?:dozen|doz)\)?)?", r.name.strip(), re.I)]
    seen, out = set(), []
    for r in goods:
        if r.recipe_id not in seen:
            seen.add(r.recipe_id)
            out.append(r)
    return out


def _eggs_sold(context, actions, has, eggs: float, amount: float, said_kind: str = "", who: str = ""):
    """"sold 3 dozen eggs for $15" (the eighteenth live sweep: it was "No homestead goods on hand"): his egg good's
    sale (`sell_goods`) in the good's own unit (dozens, half dozens, eggs; the review), the good his words name when
    he has several ("duck eggs"), else asked which; with no egg good, the money kept as income (`add_income`, Egg
    sales, with `who` bought them when he said: "to Sarah") with how to count the cartons too; None when neither tool
    is here."""
    from core.units import convert, kind

    goods = _egg_goods(context)
    if len(goods) > 1:
        named = [g for g in goods if said_kind and said_kind in g.name.lower()]
        if len(named) != 1:
            from core.region import money

            return (f"Which eggs were those: {' or '.join(g.name for g in goods[:3])}? Say it with the name, like "
                    f"\"sold 3 dozen {goods[0].name.lower()} for {money(amount)}\".")
        goods = named
    if goods and has("sell_goods"):
        good = goods[0]
        unit = getattr(good, "makes_unit", "") or "dozen"
        plain = " ".join(unit.lower().replace("-", " ").split())
        if plain in ("egg", "eggs"):
            qty = eggs
        elif plain in ("half dozen", "half dozens", "half a dozen"):
            qty = eggs / 6
        else:
            qty = convert(eggs, "", unit) if kind(unit) == "count" else None
        if not qty:
            return None  # a "flat" or a "carton" of eggs: the model asks how many
        return actions.execute(context, "sell_goods", {"item": good.name, "quantity": round(qty, 3),
                                                       "amount": amount})
    dozens = eggs / 12
    if not has("add_income"):
        return None
    to = f" to {who[:1].upper() + who[1:]}" if who else ""  # who bought them, kept with the sale
    kept = actions.execute(context, "add_income", {"amount": amount, "category": "Other",
                                                   "description": f"Egg sales: {dozens:g} dozen{to}"})
    if not str(kept).startswith("Recorded"):
        return kept
    return (f"{kept} Kept as egg sales ({dozens:g} dozen). To count the cartons too, make an egg good in the Workshop "
            "and choose it in Flock: then each sale comes off what's on hand.")


def _told_reply(context, prompt: str):
    """What he tells MIA about the homestead, kept through its own tools and actions (each undoable): a harvest
    (`_HARVESTED`: log_harvest, the record production counts; only a crop, `_is_crop`, never "a fight" or "3 weeds";
    the bed he names, "a dozen ears"; yesterday's is the model's), hens added (`_HENS_ADDED`: hens_added, bought or
    with where from, never "we got 12 hens" alone, which may be what he has), a batch of meat chicks (`_CHICKS_CAME`:
    start_broilers, "chicks" said, dated to processing day), each only when its record is on this MIA, eggs
    collected
    (`_EGGS_LAID`: log_eggs, "log 12 eggs today" too; never eggs he got at the store), one hen lost (`_HEN_LOST`: the hen_lost tool, so undo
    takes it back, with what took her; never a plural, which is the model's), one of his products sold (`_SOLD_ONE`:
    record_sale for a product, sell_goods for a batch good, by its own name; "to Sarah" read, said back when a product
    sale can't keep who bought it) and cords of firewood cut or bought
    (`_CORDS_CUT`: his one firewood record by the cord, or a new one; never wood stacked or split, already counted)
    or burned (`_CORDS_BURNED`: off that one record, whole cords; none or two such records are the model's),
    and (a whole-turn sweep, 2026-12-03) the solar's, propane's or generator's reading (`_ENERGY_SAID`:
    log_energy_reading, "the solar made 12 kWh today"; a battery bank's charge is `_BATTERY_CHARGE`'s), rain off the
    gauge (`_RAIN_SAID`: log_rain) and jars put up (`_JARS_SAID`: put_up_jars); an upkeep job done
    (`_UPKEEP_DONE`: complete_maintenance_task, only one of his own tasks), a machine's meter read (`_METER_SAID`:
    log_maintenance_reading, only his own machine) and a bill paid with its amount (`_PAID_BILL_SAID`:
    mark_bill_paid, only one of his), a project of his finished (`_PROJECT_DONE`: project.edit to Complete, as the
    Projects page does), a debt to a person said with a name and an amount (`_OWE_SAID`: add_debt,
    "I owe Mike $200"), a water tank's level said (`_TANK_SAID`: log_water_level, never a fuel or septic tank) and
    the freezer's temperature said (`_FREEZER_AT`: its safe range and what to do),
    and pay with its amount (`_GOT_PAID`: his tracked paycheck marked received when the amount is its own, else
    add_income, Salary, or Other with what it was for, eggs as Egg sales), and a fill-up (log_fill_up: the gallons,
    the odometer for its mileage upkeep and the gas money, core/fuel_log).
    None otherwise, or when the record it needs isn't there (the model has it). "I made 2 birdhouses today" adds to a product of
    his stock (`_MADE_PRODUCT`: adjust_product_stock, his words its own name and nothing more: "made dinner", "for
    Mike", "as gifts" or "an order" never). "I used 2 boards of walnut" takes a material of
    his off its stock (`_USED_MATERIAL`: adjust_material_quantity, its name's words said, never a unit's
    word alone; a unit said must be the stock's own, none said only for a stock counted in pieces). Money owed to him (DEC-0301): "Mike owes me $50
    for the saw" or "I lent Mike $50" is add_iou (`_IOU_SAID`), "Mike paid me back $20" iou_paid (`_IOU_PAID`, only
    for someone who owes him; "gave me the $20 back" pays $20; a pronoun is never a person; "...back for
    the saw" names which debt). MIA Pocket (DEC-0299): "turn on MIA Pocket" is pocket_access (`_POCKET_SWITCH`) and
    "pair the device 482915" pair_device (`_POCKET_PAIR`), each a card for his press; with no code, how to get one."""
    actions = getattr(context, "assistant_actions", None)
    if actions is None:
        return None
    said = prompt.replace("’", "'")
    has = lambda name: name in getattr(actions, "_actions", {name: 1})  # noqa: E731
    try:
        energy = _ENERGY_SAID.match(said)
        if energy and energy.group("gen") and not any(
                "generator" in f"{s.name} {s.source_type}".lower()
                for s in (getattr(getattr(context, "energy", None), "all_energy_sources", lambda: [])() or [])):
            energy = None  # no generator in the energy log: its hours are the maintenance meter's (the review)
        if energy and has("log_energy_reading"):  # "the solar made 12 kWh today", "propane is at 40%"
            source = "solar" if energy.group("sol") else "propane" if energy.group("pro") else "generator"
            value = energy.group("v1") or energy.group("v2") or energy.group("v3")
            unit = (energy.group("u1") or energy.group("u2") or energy.group("u3") or "").lower()
            unit = {"percent": "%", "kilowatt-hour": "kWh", "kilowatt-hours": "kWh", "kilowatt hours": "kWh",
                    "kilowatt hour": "kWh", "kwh": "kWh", "gallons": "gal", "gallon": "gal", "hrs": "hours",
                    "hour": "hours"}.get(unit, unit)
            return actions.execute(context, "log_energy_reading", {"source": source, "value": value, "unit": unit})
        rain = _RAIN_SAID.match(said)
        if rain and has("log_rain"):  # "it rained an inch last night", "the rain gauge says half an inch"
            when = (rain.group("w") or "").lower()
            when = "yesterday" if when in ("yesterday",) else "today"  # last night's is read this morning: today's
            amount = rain.group("a") or rain.group("a2") or rain.group("a3")
            return actions.execute(context, "log_rain", {"amount": amount, "when": when})
        finished = _PROJECT_DONE.match(said)
        if finished and getattr(context, "projects", None) is not None:
            from core import project_time
            from core.actions import ACTION_TYPES, run_as_tool

            words = finished.group("p") or finished.group("p2")
            project = project_time.project_named(context, words, whole=True)  # "the garage" is never the Garage Rewire
            # one of his own projects not yet complete, named whole ("the garden" is never the Garden Fence), through
            # project.edit like the Projects page (undoable, its skill credited); never "half done" or a task
            half = re.search(r"\b(?:half|almost|nearly|mostly|partly)\b", said, re.I)
            if project is not None and not half and project.status == "Complete":
                return f"{project.name} is already marked complete."
            if project is not None and not half and "project.edit" in ACTION_TYPES:
                params = {"project_id": project.project_id, "status": "Complete"}
                undo = getattr(context, "undo", None)
                if undo is not None:  # recorded as the action registry records a tool, so "undo that" puts it back
                    from core.person_settings import person_id
                    from core.undo_log import recording as record_change

                    with record_change("project.edit", person_id(context)) as change:
                        done = run_as_tool(context, "project.edit", params)
                    change.by = "mia"
                    change.summary = f"marked {project.name} complete"
                    undo.add(change)
                else:
                    done = run_as_tool(context, "project.edit", params)
                if done and done.endswith("is updated."):  # the record table's own words, said as what they mean
                    return f"Marked {project.name} complete. Well done. (Say “undo that” to take it back.)"
                return done or None
        owed = _OWE_SAID.match(said)
        budget = getattr(context, "budget", None)
        if owed and has("add_debt") and budget is not None and any(
                owed.group("who").lower() in d.name.lower() or d.name.lower() in owed.group("who").lower()
                for d in budget.all_debts()):
            owed = None  # one he already tracks: never a second (updating it is the model's: the review)
        if owed and has("add_debt"):  # "I owe Mike $200" (a whole-turn sweep, 2026-12-03): a debt to a person
            args = {"name": owed.group("who"), "balance": float(owed.group("amt").replace(",", "")),
                    "debt_type": "Other"}  # a person, a store or the taxman: never a "personal loan" (the review)
            kept = str(actions.execute(context, "add_debt", args))
            return kept.replace(" What's its interest rate? I'll rank it better once I know.", "")
        level = _TANK_SAID.match(said)
        if level and has("log_water_level") and not re.search(r"\b(?:fuel|gas|propane|diesel|fish|septic|hot water)\b",
                                                                said, re.I):
            return actions.execute(context, "log_water_level",  # "the cistern is at 800 gallons": its level, undoable
                                   {"tank": level.group("tank"), "gallons": float(level.group("g").replace(",", ""))})
        cold = _FREEZER_AT.match(said)
        if cold:  # "the freezer is at 15 degrees": its safe range and what to do, said in code
            temp = int(cold.group("t"))
            shown = f"{temp} F"
            if cold.group("c"):
                shown = f"{temp} C ({round(temp * 9 / 5 + 32)} F)"
                temp = round(temp * 9 / 5 + 32)  # Celsius said: worked in Fahrenheit (the review)
            if temp <= 0:
                return f"{shown} is right: a freezer keeps food safe indefinitely at 0 F or colder."
            if temp <= 10:
                return (f"{shown} is a little warm: 0 F or colder is the mark. Food is still frozen and safe; turn the "
                        "dial colder, check the door seal (a dollar bill shut in it should hold), keep the door shut, "
                        "and give the coils and the lid's sides room to breathe. Check it again in a day.")
            return (f"{shown} is too warm for a freezer (0 F is the mark). Food that still has ice crystals or reads 40 F "
                    "or below can be refrozen; anything above 40 F for over 2 hours goes. Check that it's running, the "
                    "door seals and the plug, keep it shut, and move what you can to a colder freezer or a cooler with "
                    "ice. Log it again in a few hours to see it coming down.")
        jars = _JARS_SAID.match(said)
        if jars and re.search(r"\b(?:yesterday|last|ago|for|on|this past|weekend|week|monday|tuesday|wednesday|"
                              r"thursday|friday|saturday|sunday|and)\b", jars.group("food"), re.I):
            jars = None  # a day or a person said after the food is the model's, never part of its name (the review)
        if jars and has("put_up_jars"):  # "we canned 7 quarts of tomatoes": the canning shelf's batch
            size = jars.group("size").lower().replace("-", " ").rstrip("s")
            size = {"half pint": "half-pints", "pint": "pints", "quart": "quarts", "half gallon": "half-gallons",
                    "jar": ""}.get(size, "")
            args = {"food": jars.group("food").strip(), "jars": int(jars.group("n"))}
            if size:
                args["size"] = size
            return actions.execute(context, "put_up_jars", args)
        done = _UPKEEP_DONE.match(said)
        if done and re.search(r"\b(?:last|ago|yesterday|week|month|year|at \d)\b", done.group("asset"), re.I):
            done = None  # a day or a reading said after the machine is the model's (the review)
        if done and has("complete_maintenance_task") and getattr(context, "maintenance", None) is not None:
            from core.assistant_tools import AssistantTools

            task, _error = AssistantTools._resolve_maintenance_task_tolerant(context, done.group("what"),
                                                                           done.group("asset"))
            title = str(getattr(task, "title", "")).lower()
            verb = said.lower().split()
            stem = next((s for v, s in _UPKEEP_VERB_TASK.items() if v in verb), "")
            words = [w for w in re.findall(r"[a-z]+", done.group("what").lower()) if w not in ("the", "a", "new")]
            # one of his own tasks, never "the sheets on the bed"; every word of the job in its name ("oil filter" is
            # never "Oil Change") and a verb that fits it ("inspected the oil" never completes the change: the review)
            if task is not None and all(w.rstrip("s") in title for w in words) and (not stem or stem in title):
                args = {"title": done.group("what"), "asset_name": done.group("asset")}
                cost = done.group("cost") or done.group("cost2")
                if cost:
                    args["cost"] = float(cost.replace(",", ""))
                return actions.execute(context, "complete_maintenance_task", args)
        meter = _METER_SAID.match(said)
        if meter and has("log_maintenance_reading") and getattr(context, "maintenance", None) is not None:
            word = meter.group("asset").lower().split()[-1]
            if any(word in a.name.lower() for a in context.maintenance.all_assets()):  # his own machine only
                value = float(meter.group("v").replace(",", ""))
                unit = meter.group("u").lower()
                if unit == "k miles":
                    value, unit = value * 1000, "miles"
                unit = {"mi": "miles", "hrs": "hours"}.get(unit, unit)
                return actions.execute(context, "log_maintenance_reading", {"asset_name": meter.group("asset"),
                                                                           "value": value, "unit": unit})
        paid = _PAID_BILL_SAID.match(said)
        if paid and has("mark_bill_paid") and getattr(context, "budget", None) is not None:
            from datetime import date as _date

            name = paid.group("name").strip().lower()
            # the bill he named, never one inside a longer phrase ("half the electric": the review)
            bill = next((b for b in context.budget.all_bills() if name == b.name.lower() or name in b.name.lower()), None)
            already = _paid_this_time(bill, _date.today()) if bill is not None else None
            if already is not None:  # never a second payment for the same time round (as the older route: the review)
                return f"{bill.name} is already marked paid ({already:%B} {already.day})."
            if bill is not None:
                args = {"name": paid.group("name").strip()}
                if paid.group("amt"):
                    args["amount"] = float(paid.group("amt").replace(",", ""))
                return actions.execute(context, "mark_bill_paid", args)
        from core import fuel_log  # "filled up the truck with 15 gallons for $52 at 52,300 miles" (core/fuel_log)

        if has("log_fill_up") and fuel_log.parse(said) is not None and getattr(context, "maintenance", None) is not None \
                and fuel_log.vehicle_named(context, said) != (None, None):  # no vehicle, or the boat's: the model's
            return actions.execute(context, "log_fill_up", {"question": said})
        found = _HARVESTED.match(said)
        if found and has("log_harvest") and getattr(context, "grow_lab", None) is not None and \
                _is_crop(context, found.group("c")):
            unit = (found.group("u") or "").lower()
            unit = {"lbs": "lb", "pound": "lb", "pounds": "lb", "ounce": "oz", "ounces": "oz"}.get(unit, unit)
            amount_said = found.group("a").lower()
            amount = float(_A_FEW[amount_said]) if amount_said in _A_FEW else _said_number(amount_said)
            if unit == "dozen":
                amount, unit = amount * 12, ""
            args = {"crop": found.group("c").strip(), "amount": amount, "unit": unit,
                    "where": (found.group("w") or "").strip()}
            if (found.group("day") or "").lower() in ("yesterday", "last night"):
                return None  # a day it doesn't log: the model asks
            return actions.execute(context, "log_harvest", args)
        found = _HENS_ADDED.match(said)
        if found and has("hens_added") and list(getattr(getattr(context, "flock", None), "flocks", []) or []):
            if "got" in said.lower() and not (found.group("w2") or re.search(r"\bnew\b|to the flock", said, re.I)):
                found = None  # "we got 12 hens" is often what he has: only a source, "new" or "to the flock" adds
            if found is not None:
                return actions.execute(context, "hens_added", {
                    "count": int(_said_number(found.group("n") or found.group("n2"))),
                    "where": (found.group("w") or found.group("w2") or "").strip()})
        found = _CHICKS_CAME.match(said)
        if found and has("start_broilers") and getattr(context, "missions", None) is not None:
            from core.broiler_batch import breed_of

            return actions.execute(context, "start_broilers", {"birds": int(found.group("n")),
                                                               "breed": breed_of(found.group("b")) or "cornish cross"})
        owes = _IOU_SAID.match(said)
        if owes and has("add_iou"):  # "Mike owes me $50 for the saw": kept, undoable (DEC-0301)
            who = owes.group("who") or owes.group("who2")
            return actions.execute(context, "add_iou", {"who": who[:1].upper() + who[1:], "what": owes.group("what") or "",
                                                         "amount": float(owes.group("n").replace(",", ""))})
        repaid = _IOU_PAID.match(said)
        book = getattr(context, "ious", None)
        if repaid and has("iou_paid") and book is not None and book.owed_by(repaid.group("who")):
            # only someone who owes him: an order's payment isn't this; "the $20 back" pays $20, not all of it
            amount = repaid.group("n") or repaid.group("n2") or repaid.group("n3")
            return actions.execute(context, "iou_paid", {"who": repaid.group("who"), "what": repaid.group("what") or "",
                                                          "amount": float(amount.replace(",", "")) if amount else ""})
        pocket = _POCKET_SWITCH.match(said)
        if pocket and has("pocket_access"):  # "turn on MIA Pocket": a card for his press, never switched by her
            on = (pocket.group("on") or pocket.group("on2") or "on").lower() == "on"
            return actions.execute(context, "pocket_access", {"on": on})
        pairing = _POCKET_PAIR.match(said)
        if pairing and has("pair_device"):  # "pair the device 482915": the code read off the 3DS's own screen
            if not pairing.group("code"):
                return ("Open MIA Pocket on the 3DS and press Pair with MIA: it shows a 6-digit code. Then tell me "
                        "\"pair the device\" and that code, and press Approve.")
            return actions.execute(context, "pair_device", {"code": pairing.group("code").replace(" ", "")})
        used = _USED_MATERIAL.match(said)
        materials = getattr(context, "materials", None)
        if used and materials is not None and has("adjust_material_quantity"):
            words = {w.rstrip("s") for w in re.findall(r"[a-z0-9]+", used.group("what").lower())}
            said_unit = _unit_one(used.group("unit") or "")
            mine = [m for m in materials.all_materials()
                    if words - _UNIT_WORDS and words <= {w.rstrip("s") for w in re.findall(r"[a-z0-9]+", m.name.lower())}
                    # a unit said must be the stock's own (the review: "2 screws" off boxes, boards off board feet)
                    and (said_unit == _unit_one(getattr(m, "unit", "")) if said_unit else
                         # none said: the stock is counted in pieces, or in the thing itself ("screw" for "2 screws")
                         _unit_one(getattr(m, "unit", "")) in ("", "piece", "each", "pc", "ea")
                         or _unit_one(getattr(m, "unit", "")) in words)]
            amount = used.group("n").lower()
            n = (float(amount) if re.fullmatch(r"\d+(?:\.\d+)?", amount) else 0.5 if "half" in amount else
                 {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}.get(amount, 0))
            if len(mine) == 1 and n > 0:  # one material of his, its name's words said (a sweep, 2026-12-03)
                return actions.execute(context, "adjust_material_quantity", {"name": mine[0].name, "delta": -n})
        made = _MADE_PRODUCT.match(said)
        if made and has("adjust_product_stock"):  # "I made 2 birdhouses today": his stock, undoable (a sweep, 2026-12-03)
            from core.assistant_business_voice_actions import _COUNTS, product_exactly

            product = product_exactly(context, made.group("what"))
            said_words = {w.rstrip("s") for w in re.findall(r"[a-z]+", made.group("what").lower())} - {"more"}
            if product is not None and said_words != {w.rstrip("s") for w in re.findall(r"[a-z]+", product.name.lower())}:
                product = None  # only the product's own name: "for Mike", "as gifts", "an order", "a cake" are the model's
            count = made.group("n").lower()
            n = int(count) if count.isdigit() else _COUNTS.get(count, 0)
            if product is not None and 1 <= n <= 500:
                return actions.execute(context, "adjust_product_stock", {"name": product.name, "delta": n})
        found = _EGGS_LAID.match(said)
        if found and has("log_eggs"):
            return actions.execute(context, "log_eggs", {"count": int(found.group("n") or found.group("n2")
                                                                      or found.group("n3") or found.group("n4"))})
        found = _HEN_LOST.match(said)
        if found and re.search(r"\b(?:died|passed|dead|killed|taken|lost|got|took)\b", said, re.I):
            if not has("hen_lost"):
                return None
            # through the tool, so "undo that" takes it back (the review: run_as_tool alone left no undo)
            return actions.execute(context, "hen_lost", {"by": found.group("by") or found.group("by2") or ""})
        found = _SOLD_ONE.match(said)
        if found:
            from core.assistant_tools import by_name

            name, qty, amount = found.group("n").strip(), _said_number(found.group("q")), float(found.group("a"))
            egg = re.fullmatch(r"(?:dozen (?:of )?)?(?:(?P<k>[a-z]+) )?eggs?|dozen", name, re.I)
            if egg and (egg.group("k") or "").lower() not in ("chocolate", "easter", "plastic", "deviled", "scotch"):
                if name.lower() != "dozen" or list(getattr(getattr(context, "flock", None), "flocks", None) or []):
                    return _eggs_sold(context, actions, has, qty * 12 if "dozen" in name.lower() else qty, amount,
                                      (egg.group("k") or "").lower(), (found.group("who") or "").strip())
            products = getattr(context, "products", None)
            product = by_name(products.all_products(), name) if products is not None else None
            if product is not None and has("record_sale"):  # its own name: "shelves" is the Shelf
                done = actions.execute(context, "record_sale", {"product_name": product.name, "quantity": qty,
                                                                "amount": amount})
                who = (found.group("who") or "").strip()
                if who and str(done).startswith("Recorded"):  # a product sale keeps no buyer: said, never dropped unsaid
                    done += (f" Who bought it isn't kept with a product sale: add {who.title()} in Business, Customers, "
                             "to follow their orders.")
                return done
            book = getattr(context, "craft_recipes", None)
            recipe = by_name(book.all_recipes(), name) if book is not None else None
            if recipe is not None and has("sell_goods"):
                return actions.execute(context, "sell_goods", {"item": recipe.name, "quantity": qty, "amount": amount})
            if re.fullmatch(r"(?:dozen (?:of )?)?(?:farm |fresh )?eggs?|dozen", name, re.I):
                    return None
        found = _GOT_PAID.match(said)
        if found and has("add_income") and getattr(context, "budget", None) is not None:
            for_what = (found.group("f") or "").strip()
            wage = not for_what or bool(_PAY_PERIOD.match(for_what))
            paid = float(found.group("a").replace(",", ""))
            if wage and has("mark_income_received"):  # his tracked paycheck, by its amount: marked, never twice
                sources = [src for src in context.budget.all_income_sources()
                           if not getattr(src, "entity_id", "") and getattr(src, "expected_amount", 0)
                           and abs(float(src.expected_amount) - paid) <= 0.01 * float(src.expected_amount)]
                if len(sources) == 1:
                    return actions.execute(context, "mark_income_received", {"name": sources[0].name, "amount": paid})
            eggs = bool(re.search(r"\beggs?\b", for_what, re.I))
            args = {"amount": paid, "category": "Salary" if wage else "Other",
                    "description": "Egg sales" if eggs else "Paid" if wage else for_what[:1].upper() + for_what[1:]}
            if "yesterday" in ((found.group("d") or "") + (found.group("d2") or "")).lower():
                args["date"] = "yesterday"
            return actions.execute(context, "add_income", args)
        found = _CORDS_CUT.match(said)
        if found and getattr(context, "inventory", None) is not None:
            cords = int(_said_number(found.group("n")))
            from core.firewood import cords_on_hand

            before, _unread = cords_on_hand(context.inventory.all_items())
            # his record counted by the cord with no amount in its name ("Firewood (cords)", "Firewood, cords")
            mine = [i for i in context.inventory.all_items()
                    if re.fullmatch(r"(?:fire ?wood|cord ?wood|split wood)\W*\(?cords?\)?", i.name.strip(), re.I)]
            if len(mine) == 1 and has("adjust_inventory_quantity"):
                said_back = actions.execute(context, "adjust_inventory_quantity", {"name": mine[0].name, "delta": cords})
            elif not mine and has("add_inventory_item"):
                said_back = actions.execute(context, "add_inventory_item", {"name": "Firewood (cords)", "quantity": cords})
            else:
                return None  # two such records, or no tool: the model asks
            total, _unread = cords_on_hand(context.inventory.all_items())
            if total == before:
                return said_back  # refused or held: its own words
            return (f"Added {cords} cord{'s' if cords != 1 else ''} of firewood: {total:g} on hand now. Ask \"do I "
                    "have enough firewood?\" for it against your winter.")
        burned = _CORDS_BURNED.match(said)
        if burned and getattr(context, "inventory", None) is not None and has("adjust_inventory_quantity"):
            cords = int(_said_number(burned.group("n")))
            from core.firewood import cords_on_hand

            mine = [i for i in context.inventory.all_items()
                    if re.fullmatch(r"(?:fire ?wood|cord ?wood|split wood)\W*\(?cords?\)?", i.name.strip(), re.I)]
            if len(mine) != 1:
                return None  # no woodpile counted by the cord, or two: the model asks
            before, _unread = cords_on_hand(context.inventory.all_items())
            said_back = actions.execute(context, "adjust_inventory_quantity", {"name": mine[0].name, "delta": -cords})
            total, _unread = cords_on_hand(context.inventory.all_items())
            if total == before:
                return said_back  # refused or held: its own words
            short = "" if before - total == cords else f" (only {before - total:g} was counted, so it's at zero)"
            return (f"Took {cords} cord{'s' if cords != 1 else ''} off your firewood{short}: {total:g} on hand now. "
                    "Ask \"do I have enough firewood?\" for it against the rest of your winter.")
    except Exception:
        log.exception("Couldn't keep what he told me")
        return None
    return None


def _kept_said_reply(context, prompt: str):
    """What he says he put in the freezer (`_FREEZER_ADD`: add_pantry_item, filed as Meat for meat
    (core/kitchen_manager.is_meat), else Frozen, in the unit he says, added to what's already there in that unit) and
    a business drive (`_BUSINESS_DRIVE`: log_business_use in miles, only "for the business" or "for a client", never
    "for work", which may be his commute; for whom when he says, in the vehicle he names); None otherwise or when the
    tool isn't there."""
    actions = getattr(context, "assistant_actions", None)
    if actions is None:
        return None
    said = prompt.replace("’", "'")
    found = _FREEZER_ADD.match(said)
    if found and "add_pantry_item" in getattr(actions, "_actions", {"add_pantry_item": 1}):
        from core.kitchen_manager import is_meat

        name = found.group("n").strip()
        unit = (found.group("u") or "").lower()
        unit = {"lbs": "lb", "pound": "lb", "pounds": "lb", "ounce": "oz", "ounces": "oz", "kilo": "kg", "kilos": "kg",
                "kilogram": "kg", "kilograms": "kg"}.get(unit, unit)
        quantity = float(found.group("q"))
        kitchen = getattr(context, "kitchen", None)  # "add" adds to what's there in the same unit, never replaces it
        have = next((p for p in (kitchen.all_pantry_items() if kitchen is not None else [])
                     if p.name.lower() == name.lower() and (p.unit or "").lower() == unit), None)
        if have is not None:
            quantity += float(have.quantity or 0)
        try:
            return actions.execute(context, "add_pantry_item", {
                "name": name, "quantity": quantity, "unit": unit,
                "category": "Meat" if is_meat(name) else "Frozen", "question": prompt})
        except Exception:
            log.exception("Couldn't keep what went in the freezer")
            return None
    found = _BUSINESS_DRIVE.match(said)
    if found and "log_business_use" in getattr(actions, "_actions", {"log_business_use": 1}):
        try:
            return actions.execute(context, "log_business_use", {
                "miles": float(found.group("m")), "for_whom": (found.group("w") or "").strip(),
                "tool": (found.group("v") or "").strip(), "purpose": "business"})
        except Exception:
            log.exception("Couldn't log the business drive")
            return None
    return None


def _load_watts_reply(context, prompt: str):
    """"My freezer uses 150 watts" (and "for 8 hours a day"), kept as one of his essential loads through
    set_power_load (the live sweep, 2026-11-25: the pantry's tools were offered and nothing was kept); a car, a
    phone or a light bulb's watts are the model's. And "my battery is 10 kWh" (`_BATTERY_SIZE`), kept through
    set_preparedness and answered with how long it carries his essentials, "my battery is lead acid" (`_BATTERY_TYPE`),
    its chemistry kept the same way, and "the battery bank is at 60%"
    (`_BATTERY_CHARGE`, `_battery_charge_kept`), logged as its charge; and what he put in the freezer or a business
    drive (`_kept_said_reply`); and eggs collected, a hen lost, a product sold, firewood cut (`_told_reply`). None
    otherwise.
    Only what a load uses or draws: never a solar panel, a generator, a battery or a number like a total or a
    budget, and never 0 watts."""
    kept = _kept_said_reply(context, prompt)  # the freezer and a business drive (the seventh sweep)
    if kept is None:
        kept = _told_reply(context, prompt)  # eggs, a hen lost, a sale, firewood (the eighth sweep)
    if kept is not None:
        return kept
    size = _BATTERY_SIZE.match(prompt.replace("’", "'"))
    if size and 0 < float(size.group("k")) <= 500 and "set_preparedness" in getattr(
            getattr(context, "assistant_actions", None), "_actions", {"set_preparedness": 1}):
        try:  # "my battery is 10 kWh" kept for the power picture and the battery's hours (the second sweep: the model
            context.assistant_actions.execute(context, "set_preparedness",  # asked for the size it was just given)
                                              {"battery_kwh": float(size.group("k"))})
            from core import power_picture

            return f"Kept: your battery holds {float(size.group('k')):g} kWh. " + power_picture.say_battery_hours(context)
        except Exception:
            log.exception("Couldn't keep the battery's size")
            return None
    chemistry = _BATTERY_TYPE.match(prompt.replace("’", "'"))
    if chemistry and "set_preparedness" in getattr(getattr(context, "assistant_actions", None), "_actions",
                                                   {"set_preparedness": 1}):
        try:  # "my battery is lead acid" kept for when to start the generator (core/power_picture.run_generator)
            return context.assistant_actions.execute(context, "set_preparedness",
                                                     {"battery_type": chemistry.group("kind")})
        except Exception:
            log.exception("Couldn't keep the battery's type")
            return None
    charge = _BATTERY_CHARGE.match(prompt.replace("’", "'"))
    if charge and 0 <= float(charge.group("p")) <= 100:
        return _battery_charge_kept(context, float(charge.group("p")))
    found = _LOAD_WATTS.match(prompt.replace("’", "'"))
    if not found or re.search(r"\b(?:bulbs?|phones?|laptops?|chargers?|car|truck|tv|solar|panels?|generator|inverter|"
                              r"batter(?:y|ies)|answer|budget|limit|total|capacity|max(?:imum)?)\b", found.group("load"),
                              re.I) or float(found.group("w").replace(",", "")) <= 0:
        return None  # a source of power, a number or a nothing is never a load (the Fable review)
    args = {"load": found.group("load").strip(), "watts": float(found.group("w").replace(",", "")), "question": prompt}
    if found.group("h"):
        args["hours"] = float(found.group("h"))
    try:
        return context.assistant_actions.execute(context, "set_power_load", args)
    except Exception:
        log.exception("Couldn't keep the load")
        return None


# the homestead map's areas as he names them, for "make the animals a mission" (core/self_reliance.area_named)
_AREA_WORDS = (r"grow(?:ing)? food|garden(?:ing)?|greenhouse|aquaponics|animals|chickens|flock|preserving|canning|"
               r"carpentry|building|woodworking|water and power|power|crafts|make and sell|business|wild skills|"
               r"bushcraft|fishing")  # "make building a mission" is the Build area's, no longer create_mission's
# his homestead's own answers, which the model passed over (the live sweep, 2026-11-25): each read-only tool by the
# words that are its whole question
# livestock words for the routes below: a count said ("2", "1,000", "ten", "a dozen", "my", "the") and the animal
_COUNTED = (r"(?:an?|one|my|our|the|\d[\d,]{0,7}|two|three|four|five|six|seven|eight|nine|ten|twelve|twenty|a dozen|"
            r"a couple of|a few)")
_BEASTS = (r"(?:cows?|cattle|steers?|heifers?|horses?|pon(?:y|ies)|donkeys?|goats?|sheep|pigs?|hogs?|chickens?|hens?|"
           r"layers?)")
_HERD = rf"(?:{_COUNTED} )?{_BEASTS}"
_LAND = r"(?:half an? acre|an? acre|one acre|acre|\d+(?:\.\d+)? acres?)(?: of (?:pasture|land))?"

_OWN_TOOLS = (
    # first: "what should I build next for the homestead?" is a structure, never a course (homestead_next's words
    # would take it too: the second live sweep)
    ("build_next", re.compile(r"^\s*(?:hey mia,? )?(?:what should (?:i|we) build next\b.*|what should (?:i|we) build "
                              r"(?:this|next) (?:winter|spring|summer|fall|autumn|month|year)\s*[?.!]*\s*)$", re.I), False),
    # livestock facts (core/animal_facts; a sweep of animal care, 2026-12-01): before the flock's own routes, since
    # "how old do pullets start laying?" had reached "why aren't my hens laying?"
    # the flock's everyday care (a chicken sweep, 2026-12-11: 20 of 40 went to the model); animal_facts.HENS decides
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"what (?:do|should) (?:chickens|hens|my flock|my birds|layers) eat|what (?:should|do) (?:i|we) feed (?:my )?(?:chickens|hens|my flock|my birds|layers)"
                                r"|what (?:scraps|treats|leftovers) (?:can|should) (?:i|we) (?:feed|give) (?:my )?(?:chickens|hens|my flock|my birds|layers)"
                                r"|what(?:'s| is) bumble ?foot(?: in chickens)?|how (?:do|can|should) (?:i|we|you) treat bumble ?foot"
                                r"|how (?:do|can|should) (?:i|we|you) (?:stop|keep) (?:my )?(?:chickens|hens|my flock|my birds|layers) (?:from )?eating (?:their )?eggs"
                                r"|do (?:chickens|hens|my flock|my birds|layers) need (?:a )?heat lamps?(?: in (?:the )?winter)?"
                                r"|how (?:do|can|should) (?:i|we|you) keep (?:my )?(?:chickens|hens|my flock|my birds|layers) cool(?: in (?:the )?summer)?"
                                r"|how (?:do|can|should) (?:i|we|you) (?:integrate|introduce|add) (?:new )?(?:chickens|hens|birds)(?: (?:to|into) (?:my |the )?flock)?"
                                r"|when can (?:my )?chicks go (?:outside|out|in the coop)"
                                r"|how (?:do|can|should) (?:i|we|you) tell if (?:a |my )?chick is a (?:rooster|hen|boy|girl)|how (?:do|can|should) (?:i|we|you) tell (?:a )?rooster from (?:a )?hen"
                                r"|how (?:do|can|should) (?:i|we|you) candle (?:chicken )?eggs"
                                r"|what humidity (?:for|when) (?:incubating|hatching) (?:chicken )?eggs|what (?:temperature|temp) and humidity (?:for|to) (?:incubate|hatch) (?:chicken )?eggs"
                                r"|do (?:i|you) need a rooster (?:for|to get) eggs"
                                r"|how (?:do|can|should) (?:i|we|you) clean (?:a |my |the )?(?:chicken )?coop|what(?:'s| is) the deep litter method"
                                r"|do (?:i|you) (?:need|have) to wash (?:fresh |farm )?eggs|should (?:i|you) wash (?:fresh |farm )?eggs"
                                r"|how (?:do|can|should) (?:i|we|you) (?:add|use) (?:a )?(?:light|lights|lighting) for (?:winter )?laying"
                                r"|what(?:'s| is) pasty butt|how (?:do|can|should) (?:i|we|you) treat pasty butt"
                                r"|how (?:do|can|should) (?:i|we|you) (?:give|feed) (?:my )?(?:chickens|hens|my flock|my birds|layers) grit|do (?:chickens|hens|my flock|my birds|layers) need grit"
                                r"|do (?:chickens|hens|my flock|my birds|layers) need oyster shells?"
                                r"|how (?:do|can|should) (?:i|we|you) clip (?:a |my )?(?:chicken'?s?|hen'?s?) wings?"
                                r")\s*[?.!]*\s*$", re.I), True),
    ("animal_facts", re.compile(
        r"^\s*(?:hey mia,? )?(?:"
        # what the animals can eat (a livestock sweep, 2026-12-10), answered only for a food and animal its table has
        r"(?:can|could|should|do|will) (?:i |we )?(?:my |the |our )?[a-z]+(?: and [a-z]+)? (?:eat|have|be fed) [^?]{2,40}|"
        # a broody hen (a livestock sweep, 2026-12-10)
        r"how (?:do|can) (?:i|you|we) (?:tell|know) if (?:a|my|the|our) (?:hen|chicken) is broody|"
        r"(?:how (?:do|can) (?:i|we) )?(?:break|stop) (?:a|my|the|our) broody hen|(?:my|a|the|our) hen is broody[^?]{0,30}|"
        r"(?:can|should) (?:i|we) (?:feed|give) [^?]{2,40}? to (?:my |the |our )?[a-z]+|"
        r"(?:can|should) (?:i|we) (?:feed|give) (?:my |the |our )?[a-z]+ [^?]{2,40}|"
        r"(?:is|are) [^?]{2,40}? (?:safe|ok(?:ay)?|bad|toxic|poisonous|harmful) (?:for|to) (?:my |the |our )?[a-z]+|"
        # a sweep of homestead trouble, 2026-12-10: eggs still good, bees swarming
        r"how (?:do|can) (?:i|you|we) (?:tell|know) if (?:my |the |an? )?eggs? (?:is |are )?(?:still good|bad|fresh|rotten)|"
        r"(?:is|are) (?:my |the |these |this )?eggs? (?:still good|bad|fresh|rotten|ok(?:ay)? to eat)|"
        r"(?:my |the |our )?bees (?:are|is|just) swarm\w*|(?:there(?:'s| is) )?a swarm of bees(?: [^?]{0,40})?|"
        # a survival sweep, 2026-12-10: hens without food or water
        r"how long (?:can|will|do|does|could) (?:my |the |our )?(?:chickens|hens|chicken|hen|flock) (?:go|last|survive|"
        r"be left|live)(?: for)? without (?:any )?(?:food|feed|water)(?: (?:or|and) (?:food|feed|water))?|"
        # a whole-turn sweep, 2026-12-03: these went to the model
        r"how many (?:rabbits|kits|bunnies|fryers|litters) (?:does|do|can|will) (?:a|one|my|each|the) (?:doe|"
        r"rabbit|female rabbit|rabbit doe) (?:have|raise|give|produce|make)(?: (?:a|per|each|in a) year)?|how many "
        r"litters (?:a|per|each) year (?:does|do|can) (?:a|one|my|each) (?:doe|rabbit)s? (?:have|raise)|"
        r"how long (?:are|is|do|does) (?:a |an |my |the |our )?(?:goats?|sheep|ewes?|pigs?|sows?|gilts?|rabbits?|cows?|"
        r"heifers?|horses?|mares?|dogs?|cats?|does) (?:pregnant|in kid|carry(?: (?:their|her) young)?|gestate)|"
        r"(?:what(?:'s| is) (?:the )?)?gestation(?: period)? (?:of|for) (?:a |an )?[a-z]{3,10}|"
        # bred and asked when she's due, never a vet bill due beside a breeding (the review)
        r"(?=[^?]*\bbred\b)(?=[^?]*\bwhen (?:is|will|would|should) (?:she|her|they|it|my [a-z]+|the [a-z]+|our [a-z]+) "
        r"(?:be )?due\b)(?![^?]*\b(?:bill|vet|visit|rent|payment|appointment|invoice|taxes)\b)[^?]{5,100}?|"
        r"when (?:can|should|do) (?:i|we) (?:first )?breed (?:my|a|the|our) (?:doe|goat|ewe|sheep|gilt|sow|pig|rabbit|"
        r"heifer|cow|mare)s?|how old (?:should|does|do|must) (?:a|an|my|the) [a-z]{3,10} be (?:to breed|to be bred|before "
        r"(?:breeding|i breed (?:her|them)))|"
        r"how many (?:kits|piglets|kids|lambs|calves|puppies|kittens|babies|young) (?:are )?(?:in (?:a|one|each) litter|"
        r"(?:does|do|will) (?:a |an |my )?[a-z]{3,10} (?:have|has))|how many (?:rabbits|pigs|goats|baby [a-z]+) (?:are )?in "
        r"a litter|(?:what(?:'s| is) )?(?:a |the )?(?:rabbit|pig|goat|sow|doe)'?s? (?:average )?litter size|"
        r"how long (?:do|does|will|can) (?:a |an |my |the |our )?(?:chickens?|hens?|ducks?|goats?|sheep|pigs?|rabbits?|"
        r"cows?|horses?|turkeys?|geese|goose) live|"
        r"how many hens (?:per|for|to) (?:a |one |each )?rooster|how many hens (?:does|can|should) (?:a|one) rooster "
        r"(?:have|need|handle|cover)|"
        r"(?:how old|what age|when) (?:do|does|will|should|are|is) (?:my |the |our )?(?:pullets?|hens?|chickens?|chicks?|"
        r"pullet) (?:start|begin|when they start) (?:laying|to lay)|"
        r"how long (?:until|till|before) (?:my |the |our )?(?:pullets?|hens?|chickens?|chicks?) (?:start|begin) (?:laying|to lay)|"
        # the rest of the sweep (2026-12-01): worming, the coop's cleaning, a pig's feed, weaning, a weight, the space
        r"(?:when|how often) (?:should|do|can) (?:i|we) (?:de)?worm (?:my |the |our )?(?:goats?|sheep)|"
        r"how (?:often|do|should|can)(?: should| do| can)? (?:i|we) clean (?:out )?(?:the|my|our) (?:chicken )?coop|"
        r"how much (?:feed )?(?:do|does|will|should) (?:a |my |the |our )?(?:pigs?|hogs?|feeder pigs?) eat(?: (?:a|per|"
        r"each) day| to (?:butcher|slaughter|market)(?: weight)?)?|"
        r"how (?:do|can|should) (?:i|we) keep (?:my |the |our )?(?:chickens'?|hens'?|flock'?s?|coop'?s?) water(?:ers?)? "
        r"from freezing|(?:my |our |the )?(?:chickens'?|hens'?|flock'?s?) water(?:ers?)? (?:keeps |is |are )?(?:freezing|"
        r"frozen)(?:,? what (?:do|should|can) (?:i|we) do)?|(?:when|what month) (?:should|do|can) (?:i|we) (?:order|buy|"
        r"get) (?:my |our |the |baby |new |meat |laying )*chicks|"
        r"how (?:do|should|can) (?:i|we) (?:winterize|get) (?:my |the |our )?(?:bees|hives?|beehives?)(?: ready)?(?: for "
        r"winter)?|when (?:should|do) (?:i|we) put (?:my |the |our )?bees to bed(?: for (?:the )?winter)?|"
        r"how many (?:meat )?(?:rabbits|kits|fryers) (?:can|will|would|do|could) (?:i|we|they) (?:raise|get|produce|have)"
        r"(?: (?:a|per|each) year)? (?:from|with|out of) (?:\d{1,3}|one|two|three|four|five|six|ten|a|my) (?:\w+ )?does?"
        r"(?: (?:a|per|each) year)?|"
        r"how much (?:feed )?(?:do|does|will|should) (?:a |my |the |our |\d{1,3} )?(?:chickens?|hens?|layers?|laying hens?|flock) "
        r"eat(?: (?:a|per|each) (?:day|week|month|year))?|how long (?:do|does|will|can) (?:a |my |the |our )?(?:dairy )?goats? "
        r"(?:give milk|milk|stay in milk|lactate)|"
        r"(?:when|how old|at what age) (?:do|should|can|are|is) (?:i |we )?(?:wean )?(?:my |the |our )?(?:kids|kits|piglets|"
        r"lambs|calves|calf|goats?|pigs?|rabbits?)(?: be)?(?: weaned)?|when (?:do|should|can) (?:i|we) wean (?:my |the |our )?"
        r"[a-z]{3,10}|how long (?:does it take )?(?:for )?(?:a |the )?(?:calf|calves|kids?|piglets?|lambs?|kits?) (?:to )?"
        r"wean|"
        r"how much (?:does|do) (?:a |an |my |the )?(?:goats?|sheep|pigs?|rabbits?|cows?|chickens?|hens?) weigh|"
        r"how much (?:space|room) (?:do|does) (?:a |my |the |our )?(?:rabbits?|goats?|pigs?|sheep|ducks?) need|"
        # how cold or hot is too much (a sweep, 2026-12-02: it went to the model)
        r"how (?:cold|hot) is too (?:cold|hot) for (?:my |the |our |baby )?(?:chickens?|hens?|chicks|ducks?|goats?|goat kids|"
        r"sheep|lambs|pigs?|piglets|rabbits?|cows?|cattle|calves)|is it too (?:cold|hot) (?:out(?:side)? )?for (?:my |the |our )?"
        r"(?:chickens?|hens?|ducks?|goats?|sheep|pigs?|rabbits?|cows?|cattle)(?: (?:today|tonight|now))?|"
        # the square feet a bird or beast (a sweep, 2026-12-02: it went to the model)
        r"how many (?:square feet|sq\.? ?ft) (?:per|a|for each|for a|does a|do|does) (?:chickens?|hens?|ducks?|"
        r"rabbits?|goats?|pigs?|sheep)(?: need)?(?: in (?:the|a|my) (?:coop|run|pen|barn|hutch))?|how big "
        r"(?:a|of a) (?:cage|hutch) (?:does|do) (?:a |my )?rabbits? need|"
        # which animal to get (a sweep of decisions, 2026-12-01): side by side, and what to start with
        r"should (?:i|we) (?:get|raise|keep|buy|start(?: with)?) (?:some |a |an |meat |dairy |laying |a family )?"
        r"(?:chickens?|hens|layers|ducks?|rabbits?|pigs?|hogs?|goats?|cows?)(?: or (?:some |a |an |meat |dairy |laying )?"
        r"(?:chickens?|hens|layers|ducks?|rabbits?|pigs?|hogs?|goats?|cows?))?(?: first)?|(?:what|which) (?:animals?|"
        r"livestock) should (?:i|we) (?:start with|get first|begin with|start|get)(?: first)?|(?:are|is) (?:chickens|"
        r"ducks|rabbits|pigs|goats) or (?:chickens|ducks|rabbits|pigs|goats) better(?: for (?:me|us|a beginner))?"
        r")\s*[?.!]*\s*$", re.I), True),
    # the self-reliance map (core/self_reliance): how far along, and what next on the homestead (a bare "what should
    # I work on next?" stays the progress plan's and her course's)
    ("my_homestead", re.compile(r"^\s*(?:hey mia,? )?(?:how self[- ]?(?:sufficient|reliant) (?:am i|are we)|(?:show "
                                r"(?:me )?|what'?s |what is )?my (?:homestead|self[- ]?(?:sufficiency|reliance)) "
                                r"(?:progress|map|level)|"
                                r"how (?:developed|far along) is my homestead|how far along am i on (?:the|my) "
                                r"homestead|how close (?:am i|are we) to (?:being )?self[- ]?(?:sufficient|reliant)|"
                                # said bare (a whole-turn sweep, 2026-12-03: it went to the model)
                                r"what(?:'s| is) (?:my|our) (?:food )?self[- ]?(?:sufficiency|reliance)(?: (?:level|"
                                r"score|at|like))?|how (?:food )?self[- ]?(?:sufficient|reliant) (?:is (?:my|our) "
                                r"(?:homestead|place|family)|am i (?:now|so far)))\s*[?.!]*\s*$", re.I), False),
    # an area named (never "make the house build a mission", the house build's, or a framing sim's "make it a mission")
    ("homestead_mission", re.compile(r"^\s*(?:hey mia,? )?(?:make (?:my |the )?(?:" + _AREA_WORDS + r") (?:area )?"
                                     r"(?:into )?a (?:homestead )?mission|(?:give|set) me a mission for (?:my |the )?(?:"
                                     + _AREA_WORDS + r"))\s*[?.!]*\s*$", re.I), True),
    # an adventure (core/adventures.py): "today I'm building a bench" (said with today, never a passing "I'm
    # building..."), "make the chicken coop an adventure", "any adventures today?"
    ("make_adventure", re.compile(r"^\s*(?:hey mia,? )?(?:" + _adventures.ROUTE_DOING + r"|(?:make|turn) .+? "
                                  r"(?:into )?an adventure|(?:any|what(?:'s| is| are)?(?: my| the)?) adventures?"
                                  r"(?: in view)? (?:for )?today|give me an adventure)\s*[?.!]*\s*$", re.I), True),
    # "make this month a mission" (core/self_reliance.month); "what should I be doing this month?" stays homestead_year's
    ("homestead_month", re.compile(r"^\s*(?:hey mia,? )?(?:make|turn) this month(?:'s homestead work)? (?:into )?a "
                                   r"mission\s*[?.!]*\s*$", re.I), True),
    ("homestead_next", re.compile(r"^\s*(?:hey mia,? )?(?:what should i (?:work on|focus on|do|learn|build) next (?:on|"
                                  r"for|at) (?:the|my) homestead|what(?:'s| is) next (?:on|for) (?:the|my) homestead|"
                                  r"how (?:do|can) i (?:become|be|get) more self[- ]?(?:sufficient|reliant)|what "
                                  r"homestead skill should i learn next|what(?:'s| is) (?:the|my) next step (?:to|toward|"
                                  r"towards) (?:being )?self[- ]?(?:sufficient|sufficiency|reliant|reliance)|"
                                  # a first project (a whole-turn sweep, 2026-12-03: it went to the model)
                                  r"what(?:'s| is| would be) (?:a |the )?(?:good |best )?first (?:homestead(?:ing)? "
                                  r"project|project (?:for|on) (?:a |the |my )?homestead)|where (?:should|do) (?:i|we) start "
                                  r"(?:on (?:the|my|our) homestead|homesteading))"
                                  r"\s*[?.!]*\s*$", re.I), False),
    ("offgrid_next", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:the|my) next step (?:to (?:get|go)|(?:toward|towards) "
                                r"(?:getting|going)) off(?: the)? grid|how (?:do|can) (?:i|we) (?:get|go) off(?: the)? "
                                r"grid(?: from here)?|what(?:'s| is) the (?:best|most useful|one) thing (?:i|we) (?:can|could|"
                                r"should) do (?:this week|this month|today|now|next) to (?:get closer to|move toward|work "
                                r"toward|get to) (?:living |being |going )?off(?: the)? grid|what should (?:i|we) do (?:this "
                                r"week|this month|next) to (?:get|go|live|be) off(?: the)? grid)\s*[?.!]*\s*$", re.I),
     False),
    # the business's morning page (core/business_morning): what came in, what's waiting; never "my business plan" or a
    # neighbour's business
    # (a bare "what came in yesterday?" may be the mail or the eggs: the business is named; the Fable review)
    ("business_morning", re.compile(r"^\s*(?:hey mia,? )?(?:how(?:'s| is| are) (?:my |the |our )?business(?:es)?(?: "
                                    r"doing| going| looking)?(?: (?:this morning|today))?|how did (?:my |the |our )?"
                                    r"business do(?: yesterday| today)?|(?:give me |what's |what is )?(?:an? |any |my |the "
                                    r"|our )?business (?:updates?|briefing|rundown|this morning)|any business updates?|what "
                                    r"came in(?:to| to| for) (?:my |the |our )?business(?: yesterday)?|what'?s waiting on "
                                    r"me in the business)\s*[?.!]*\s*$", re.I), False),
    # his own flock not laying (never "laying so much", a neighbour's hens or the sheep lying down: the Fable review)
    ("why_hens_not_laying", re.compile(r"^(?!.*\b(?:neighbou?r'?s?|book|video|sheep|cows?|goats?|so much|more)\b)(?:.*\b(?:why|"
                                       r"how come)\b.{0,40}\b(?:hens?|chickens?|flock|girls)\b.{0,30}\b(?:not|aren'?t|isn'?t|"
                                       r"stopped|stop|quit|haven'?t been) laying\b|.*\b(?:my|our|the) (?:hens?|chickens?|flock)\b"
                                       r".{0,15}\b(?:stopped|quit) laying\b|.*\bwhy (?:am|are) (?:i|we) not getting (?:any |"
                                       r"many )?eggs\b|.*\bwhy (?:aren'?t|isn'?t|haven'?t) (?:my|the|our) (?:hens?|chickens?|"
                                       r"flock|girls)\b.{0,20}\blaying\b)", re.I), False),
    # the garden's water only, never paint, the dog or the horses
    ("should_i_water", re.compile(r"^\s*(?:should|do) i (?:water|need to water) (?:the |my )?(?:garden|beds|plants|tomatoes|"
                                  r"vegetables|lawn|seedlings|peppers|squash|flowers)\b|^\s*should i water(?: today| this "
                                  r"week| tomorrow)?\s*\??\s*$|\b(?:does|do) (?:the |my )?(?:garden|beds|plants|tomatoes|"
                                  r"peppers|seedlings) need (?:water|watering)\b|^\s*is it time to water\b", re.I), False),
    # the flock's feed only: never the dog's or the pigs', a what-if, or last week's (the Fable review)
    ("get_eggs", re.compile(r"^(?!.*\b(?:dogs?|cats?|pigs?|goats?|horses?|cattle|cows?|rabbits?|if|last week|yesterday)\b)(?:.*"
                            r"\bhow (?:much|many)\b.{0,15}\b(?:chicken |layer )?feed\b.{0,10}\b(?:do (?:i|we) have|have (?:i|"
                            r"we) got)\b|.*\bhow long will (?:the |my |our )?(?:chicken |layer |hens'? )?feed last\b|"
                            r".*\bdo (?:i|we) have enough (?:chicken |layer )?feed\b)", re.I), True),
    # do the eggs pay for the feed: the flock's own numbers (get_eggs has the feed cost a dozen), never the spending
    # pace's "I need two months of your spending" (the egg conversation check, 2026-11-26)
    ("get_eggs", re.compile(r"^(?!.*\b(?:if|last week|this month|last month|yesterday)\b)\s*(?:hey mia,? )?(?:are|do|does|is) "
                            r"(?:the |my |our )?(?:eggs|hens|chickens|flock|girls) "
                            r"(?:paying|pay|covering|cover|earning|earn)(?: for)? (?:the |their |its )?(?:feed|"
                            r"themselves|keep)\b.{0,20}[?.!]*\s*$|"
                            # his flock's money said plainly (a whole-turn sweep, 2026-12-03)
                            r"^\s*(?:hey mia,? )?(?:am i|are we) (?:making|losing) money (?:on|from|with) (?:the |my |our )?"
                            r"(?:chickens|hens|eggs|flock|layers)\s*[?.!]*\s*$|^\s*(?:hey mia,? )?(?:what do|how much do) (?:the |my )?"
                            r"(?:eggs|hens|chickens) cost (?:me|us)(?: a dozen| per dozen)?\s*[?.!]*\s*$", re.I), True),
    # what she may do herself is her grants' (list_grants); the model had made up a browser and the Classroom
    # tools a question plan had answered instead, from a sheet without their records (the live sweep, 2026-11-26)
    ("best_customers", re.compile(r"^\s*(?:hey mia,? )?(?:who (?:are|is) (?:my|our) (?:best|top|biggest|repeat|regular) "
                                  r"(?:customers?|clients?|buyers?)|(?:show me |list )?(?:my|our) (?:best|top|biggest) "
                                  r"(?:customers?|clients?)|who (?:buys|spends|orders) the most(?: from me| with me| from "
                                  r"us| with us)?)\s*[?.!]*\s*$", re.I), False),
    # and from his pantry (the eighteenth sweep: the products plan had "what can I make with what's in my pantry?")
    ("suggest_recipes", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:should|can|could) (?:i|we) (?:make|cook|have|eat|fix) "
                                   r"(?:for )?(?:dinner|supper|lunch|breakfast|tonight)(?: tonight)?|what'?s for (?:dinner|"
                                   r"supper)(?: tonight)?|(?:any )?(?:dinner|supper) ideas|what (?:can|could|should) (?:i|we) "
                                   r"(?:make|cook|fix) (?:with|from) (?:what (?:i|we) (?:have|got)(?: on hand)?|what(?:'s| is) "
                                   r"in (?:my|our|the) (?:pantry|kitchen|fridge)|(?:my|our|the) pantry))\s*[?.!]*\s*$",
                                   re.I), False),
    # an exercise's reps over a period (assistant_life_actions.exercise_total; a whole-turn sweep, 2026-12-03)
    ("get_workout_summary", re.compile(r"^\s*(?:hey mia,? )?how many (?:push[- ]?ups|pull[- ]?ups|sit[- ]?ups|squats|lunges|"
                                       r"burpees|curls|crunches|dips|reps) (?:did|have) (?:i|we) (?:do|done|did|get in)"
                                       r"(?: (?:today|yesterday|this week|last week|this month))?\s*[?.!]*\s*$", re.I), True),
    # foods named: his recipes that use them (assistant_domain_actions.recipes_with; a whole-turn sweep, 2026-12-03),
    # gated to his saved recipes in _own_tool_for
    ("suggest_recipes", re.compile(r"^\s*(?:hey mia,? )?what (?:can|could|should) (?:i|we) (?:make|cook|fix) (?:for dinner |"
                                   r"tonight )?with (?!what\b)(?![^?]*\b(?:wood|lumber|scraps?|plywood|pallets?|metal|"
                                   r"steel|fabric|yarn|leather|clay|wax|tools?|parts|filament|resin)\b)(?:some |the |my |"
                                   r"our )?[a-z' ,-]{3,60}?\s*[?.!]*\s*$", re.I),
     True),
    # his own prices and hourly earnings (a question plan had answered from a sheet without them, 2026-11-26)
    ("check_my_prices", re.compile(r"^\s*(?:hey mia,? )?(?:should i (?:raise|up|increase) my prices|am i charging enough|"
                                   r"are my prices (?:too low|right|ok|okay)|check my prices)\s*[?.!]*\s*$", re.I), False),
    ("earnings_per_hour", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                     # a whole-turn sweep, 2026-12-03: it went to the "where your time goes" plan
                                     r"(?:how much|what) is my time worth|what(?:'s| is) my time worth(?: an hour)?|"
                                     r"what(?:'s| is) my (?:hourly rate|hourly|rate per hour) on "
                                     r"(?:my )?(?:builds|jobs|the shop|the workshop)|how much do i (?:really )?make (?:an|per) "
                                     r"hour (?:on|from) (?:my )?(?:builds|jobs|the shop|the workshop))\s*[?.!]*\s*$", re.I),
     True),
    # "do I have enough firewood?": her own check's words, never rephrased into a question (brainstorm round 19)
    # firewood or the woodpile, or wood for the winter: never "how much wood do I have" (his lumber, the Fable review)
    ("firewood_check", re.compile(r"^(?!.*\b(?:if|neighbou?r'?s?)\b)\s*(?:hey mia,? )?(?:do (?:i|we) have enough (?:firewood|"
                                  r"wood(?= for (?:the |this )?winter))(?: for (?:the |this )?winter)?|how much firewood do "
                                  r"(?:i|we) have(?: left)?|how many cords(?: of (?:fire)?wood)? do (?:i|we) have"
                                  r"(?: left)?|is (?:my|our|the) (?:firewood|woodpile) enough|will (?:my|our|the) "
                                  r"(?:firewood|woodpile) last(?: the winter)?|how long (?:will|is|would) (?:my|our|the) "
                                  r"(?:firewood|woodpile|wood ?pile|wood ?shed|cords?(?: of wood)?) (?:going to )?last|"
                                  # the winter's need (a whole-turn sweep, 2026-12-03: it went to the model): his own
                                  # burn against what he has, or the usual range and the ask
                                  # ("how much wood do I need?" after a shed is lumber's: the review)
                                  r"how (?:many cords(?: of (?:fire)?wood)?|much firewood) (?:will|do|would|should) "
                                  r"(?:i|we) need(?: (?:this|for the|for this|for a|a|each|every) winter)?|how much wood "
                                  r"(?:will|do|would|should) (?:i|we) need (?:this|for the|for this|for a|a|each|every) "
                                  r"winter)\s*[?.!]*\s*$",
                                  re.I), False),
    # "is it a good day to work outside?": her forecast's own words (or her ask for his town, which a bare town answers:
    # core/her_asks), never the model's "can you tell me your city or zip code?"
    ("work_outside_wind_chill_heat_index", re.compile(
        r"^(?!.*\bif\b)\s*(?:hey mia,? )?(?:is (?:it|today|tomorrow) (?:a )?good (?:day|time|weather) (?:to|for) "
        r"(?:work(?:ing)? outside|outside work)|(?:can|should) i work outside|is it (?:too hot|too cold|safe) to work "
        r"outside|"
        # a weather sweep, 2026-12-10: the wind chill, the heat index, how hot or cold is too much to work in
        r"how (?:hot|cold) is too (?:hot|cold) to work outside|what(?:'s| is) the (?:wind ?chill|heat index|feels like "
        r"temperature)|will (?:it|tomorrow) be (?:a )?good (?:day )?(?:to|for) work(?:ing)? outside)(?: today| tomorrow)?"
        r"\s*[?.!]*\s*$", re.I), True),
    # "what time is sunset?": her sun and moon for his town, never a waypoint search (the weather conversation check)
    ("get_sun_moon_info", re.compile(r"^\s*(?:hey mia,? )?(?:what time is|when is|when's|what time's) (?:the )?(?:sunset|sunrise|sun ?up|"
                                     r"sun ?down)(?: today| tonight)?\s*[?.!]*\s*$|^\s*(?:hey mia,? )?(?:when|what "
                                     r"time) (?:does|will) the sun (?:set|rise|go down|come up)(?: today| tonight)?\s*[?.!]*\s*$|"
                                     r"^\s*(?:hey mia,? )?how much (?:day)?light (?:is |do i have )?left(?: today)?\s*[?.!]*\s*$|"
                                     r"^\s*(?:hey mia,? )?when (?:does|will) it get (?:dark|light)(?: today| tonight| out)?\s*[?.!]*\s*$",
                                     re.I), True),
    ("list_grants", re.compile(r"^\s*what (?:can|may|do|will) you do (?:on your own|by yourself|without (?:asking(?: me)?|"
                               r"me asking))\s*\??\s*$|^\s*what are you allowed to do (?:on your own|by yourself)\s*\??\s*$",
                               re.I), False),
    # canning only with a food or a canning word: never "how do I can afford a truck" (the Fable review)
    # the altitude rule itself (core/canning_times.ALTITUDE; a whole-turn sweep, 2026-12-03: it went to the model)
    ("canning_time", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is| are) the (?:altitude|elevation) adjustments? (?:for|in|"
                                r"when) (?:home )?canning|how (?:does|do) (?:altitude|elevation) (?:change|affect) "
                                r"(?:home )?canning|how (?:do|should) (?:i|we|you) adjust (?:canning|processing) (?:times? )?"
                                r"for (?:altitude|elevation)|do (?:i|we) (?:need to )?adjust (?:canning|processing) (?:times? )?"
                                r"for (?:altitude|elevation)|what (?:altitude|elevation) adjustments? (?:do|should) (?:i|we) "
                                r"(?:need|make|use) for (?:home )?canning|how (?:do|can) (?:i|we) make applesauce (?:for|to) can(?:ning)?)"
                                r"\s*[?.!]*\s*$", re.I), True),
    ("canning_time", re.compile(r"^(?!.*\b(?:cheesecake|sous vide|custard|creme brulee|flan)\b)(?=.*\b(?:jars?|pints?|quarts?|pressure|water[- ]?bath|canner|canning|beans|corn|tomatoes|peaches|"
                                r"pickles|salsa|jam|jelly|sauce|carrots|beets|peppers|meat|chicken|venison|soup|stock|broth|"
                                r"applesauce|pears|apples)\b)(?:\s*how (?:do|should|would) (?:i|you|we) (?:pressure |water[- ]bath"
                                r" )?can\b|\s*how long (?:do|should) (?:i|you) (?:pressure |water[- ]bath )?(?:can|process)\b|"
                                # a kitchen sweep, 2026-12-02: "how long to water bath tomatoes?" reached the model
                                r"\s*how long (?:do|should) (?:i|you|we) (?:pressure can|water[- ]?bath)\b|\s*how long (?:to|"
                                r"does it take to) (?:pressure can|water[- ]?bath|process|can)\b|"
                                # a sweep, 2026-12-02: a water bath asked of a food, and the pressure at an altitude
                                r"\s*(?:can|could|should|is it safe to) (?:(?:i|you|we) )?water[- ]?bath\b|\s*(?:is it safe "
                                r"to )?water[- ]?bath (?:can )?\w+|\s*what (?:pressure|psi)\b[^?]*\b(?:canning|canner|to can|pressure can)\b|"
                                r"\s*how (?:many pounds of pressure|much pressure)\b[^?]*\b(?:canning|canner|to can|pressure "
                                r"can)\b|\s*(?:what|how much|how many pounds of) (?:pressure|psi) (?:do|should) (?:i|you|we) "
                                r"can [a-z ]{2,25}? at|\s*what psi for canned [a-z ]{2,25}?|"
                                # the same safety question said other ways (the review)
                                r"\s*(?:can|could|should) (?:i|you|we) can [a-z ]{2,30}? in (?:a )?(?:water[- ]?bath|boiling "
                                r"water)|\s*(?:can|could|should) (?:i|you|we) (?:use|do) (?:a )?water[- ]?bath (?:for|with|on) "
                                r"|\s*(?:can|could|should) (?:i|you|we) (?:process|can) [a-z ]{2,30}? in boiling water|"
                                r"\s*(?:can|could|should) (?:i|you|we) (?:just )?boil the jars(?! to steril))",
                                re.I), True),
    # the homestead OS (2026-12-01, a live check: "how should I rotate my beds next year?" got the model's own made-up
    # advice, and other ways of asking reached nothing): next year's beds, a year's food, what was made, an invention
    # "how much solar do I need?": the sizing in code, never the model's "not enough information" (a live check)
    # the homestead's money (a live check: "is the homestead paying for itself?" got its water use, "how do I make
    # more money from the homestead?" three courses to start)
    # a second live sweep (2026-12-01): "what should I build next" got courses, "help me plan my week" a learning path,
    # "what's using the most power?" a rental property's heating, and starting off-grid "I'm not something you start"
    ("homestead_start", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can|would|should) (?:i|we) (?:start|get started (?:with|on)|"
                                   r"begin)(?: an?)? (?:off[- ]?grid|self[- ]?(?:sufficient|reliant)|homestead)\w*\b.*$",
                                   re.I), False),
    # "how long will my batteries last?" in an outage got the outage's checklist, not the hours (the second sweep)
    # the hours to charge his bank (core/power_picture.charge_time; a sweep, 2026-12-01: the model had it)
    ("battery_charge_time", re.compile(r"^(?!.*\b(?:phone|laptop|car|truck|drill|watch|tablet|ipad|airpods|e-?bike|mower|"
                                       r"golf cart|tools?|flashlight|camera|aa|aaa|9v|starter|generator battery|"
                                       r"generator's battery)\b)\s*(?:hey mia,? )?how (?:long|many hours) "
                                       r"(?:will|would|does|do) (?:it take (?:(?:my |the |our |a )?(?:generator|charger|"
                                       r"solar|sun) )?to |(?:i|we) (?:need|have) "
                                       r"to run (?:my |the |our )?generator to )?(?:charge|recharge|fill|top up|top off) "
                                       r"(?:my |the |our )?[^?]{0,80}?(?:batter(?:y|ies)|battery bank|bank|power ?wall)"
                                       r"[^?]{0,100}?\s*[?.!]*\s*$|^(?!.*\b(?:phone|laptop|car|truck|drill|watch|tablet|"
                                       r"ipad|airpods|e-?bike|mower|golf cart|tools?|flashlight|camera|aa|aaa|9v|starter|"
                                       r"generator battery|generator's battery)\b)\s*(?:hey mia,? )?"
                                       r"how long (?:to|does it take to) "
                                       r"(?:charge|recharge) (?:my |the |our |a )?[^?]{0,40}?(?:batter(?:y|ies)|battery "
                                       r"bank|power ?wall)[^?]{0,100}?\s*[?.!]*\s*$", re.I), True),
    # his own power and projects asked plainly (a whole-turn sweep, 2026-12-03: these went to the model): the
    # homestead's battery bank, never a phone's, a laptop's or a vehicle's
    # the bank's wording only: "my battery" alone may be this device's (get_power_status: the review)
    ("battery_level", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:full|charged) (?:is|are) (?:my|the|our) (?:homestead |solar |"
                                 r"house )?(?:battery bank|batteries|battery banks|power ?wall|solar batter(?:y|ies)|house "
                                 r"batter(?:y|ies))|what(?:'s| is| are) (?:my|the|our) (?:homestead |solar |house )?"
                                 r"(?:battery bank|batteries|power ?wall|solar batter(?:y|ies)|house batter(?:y|ies)) (?:at|"
                                 r"charge|charged to|level|percentage|state of charge))\s*[?.!]*\s*$", re.I), False),
    # solar's own words, never a generator's or all power (the review)
    ("solar_made", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:solar|solar power|power|energy) (?:did|have) (?:my "
                              r"panels|the panels|the solar|my solar|my array|the array) (?:make|made|produce|produced|"
                              r"generate|generated)(?: (?:today|this week|this month|lately))?|how much solar (?:did|have) "
                              r"(?:i|we) (?:make|made|produce|produced|generate|generated)(?: (?:today|this week|this month|"
                              r"lately))?|how(?:'s| is) (?:my|our) solar(?: doing| looking)?)\s*[?.!]*\s*$", re.I), False),
    # "what am I working on" is core/activity_watch's (the review): only projects asked by name
    ("list_projects", re.compile(r"^\s*(?:hey mia,? )?(?:what projects am i (?:currently )?working on|what are my "
                                 r"(?:current |active |open )?projects|what projects do i have(?: going)?|list my projects)"
                                 r"\s*[?.!]*\s*$", re.I), False),
    ("battery_hours", re.compile(r"^\s*(?:hey mia,? )?how (?:long|many hours) (?:will|would|can|does|do) (?:my |the |our )?"
                                 r"(?:batter(?:y|ies)|battery bank|power ?wall)(?: bank)? (?:last|run|carry|hold)"
                                 r"(?: (?:us|me|the house|the essentials))?(?: (?:tonight|without sun|with no sun|"
                                 r"in (?:the|this) outage))?\s*[?.!]*\s*$", re.I), False),
    # the third live sweep (2026-12-01): "how many rabbits for meat for a family of 4?" got "2-3 rabbits", and "how
    # much water should I store?" said it needed his living costs
    # only with a meat word, never eggs, a past count or someone else's (the review, 2026-12-01: "how many chickens
    # died this year" got 52 broilers)
    # rabbits without "meat" only as raising them to feed his people (the review: "how many rabbits can I feed with a
    # bale of hay?", "how many rabbits eat my lettuce" aren't this)
    # a meat bird's feed and weeks to butcher (a sweep, 2026-12-02: these went to the model)
    ("meat_animals", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:feed )?(?:does|do|will|would) (?:a|one|\d{1,4}|my|"
                                r"the|our) (?:meat chickens?|meat birds?|broilers?|cornish cross(?:es)?)(?: chickens?)? "
                                r"(?:eat|need)(?: to (?:butcher|get to butcher weight|slaughter))?|how long (?:does it take )?"
                                r"to raise (?:meat chickens|meat birds|broilers|cornish cross(?:es)?)|how long (?:do|does|"
                                r"until|till|before) (?:meat chickens|meat birds|broilers|cornish cross(?:es)?) "
                                r"(?:take|are ready|grow|are butcher weight)(?: to (?:grow|raise|butcher))?)\s*[?.!]*\s*$",
                                re.I), True),
    ("meat_animals", re.compile(r"^(?=.*\b(?:meat|broilers?|cornish)\b|\s*(?:hey mia,? )?how many rabbits (?:do|would|will|"
                                r"should) (?:i|we) (?:need|raise|keep|have) (?:to feed|for) (?:my|our|the|a) (?:family|"
                                r"household|people|kids|\d+ people)\b)(?!.*\b(?:eggs?|lay|laid|laying|hens?|did|died|"
                                r"does|has|have|neighbou?r'?s?|bag|feeder|sold|ate)\b)\s*(?:hey mia,? )?how many (?:meat )?"
                                r"(?:rabbits|chickens|broilers|meat birds|cornish cross)\b.*$", re.I), True),
    # selling only: "what can I print on my printer?" is the catalog's
    ("print_to_sell", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:can|could|should) (?:i|we) (?:make|(?:3d )?print)(?: (?:and|to) "
                                 r"sell| to make money)(?: (?:with|from|on) (?:my|the|our) (?:3d |3-d )?printer)?|what "
                                 r"(?:can|could|should) (?:i|we) make (?:with|on|from) (?:my|the|our) (?:3d |3-d )?printer "
                                 r"(?:and|to) sell(?: it)?|what (?:can|could) (?:i|we) sell from (?:my|the|our) (?:3d |3-d )?"
                                 r"printer|what (?:3d )?prints sell(?: (?:well|best))?)\s*[?.!]*\s*$", re.I), False),
    ("cut_electric_bill", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:can|do|could|should) (?:i|we) (?:cut(?: down)?|lower|reduce|"
                                     r"bring down|save (?:money )?on) (?:my |our |the )?(?:electric(?:ity)?|power|energy|"
                                     r"light) (?:bill|costs?|use|usage)|how (?:can|do) (?:i|we) (?:use less|save(?: on)?) "
                                     r"(?:electricity|power|energy)|ways to (?:cut|lower|reduce) (?:my |our |the )?"
                                     r"(?:electric(?:ity)?|power|energy) (?:bill|costs?|use))\s*[?.!]*\s*$", re.I), False),
    ("homestead_spent", re.compile(r"^\s*(?:hey mia,? )?(?:what|how much) (?:did|have) (?:i|we) spen[dt] on (?:the |my |our )?"
                                   r"(?:homestead|farm|land)(?: (?:this|last|so far this) (?:year|month)| so far)?"
                                   r"\s*[?.!]*\s*$|^\s*(?:hey mia,? )?(?:what|how much) (?:has|did) (?:the |my |our )?"
                                   r"(?:homestead|farm) cost(?: me| us)?(?: (?:this|last) (?:year|month)| so far)?"
                                   r"\s*[?.!]*\s*$", re.I), True),
    # "put away" only with a season: "how much should I put away?" is savings
    ("what_to_preserve", re.compile(r"^\s*(?:hey mia,? )?(?:what|how much) (?:should|do) (?:i|we) (?:(?:preserve|can|put (?:by|up))"
                                    r"(?: (?:this|for the) (?:fall|year|winter|season)| for (?:a|the) (?:year|winter)| "
                                    r"for (?:my|our) family| for a family of \w+| for \w+ people)?|put away (?:this|for "
                                    r"the) (?:fall|winter))\s*[?.!]*\s*$|^\s*(?:hey mia,? )?how (?:many (?:jars|quarts|"
                                    r"pints) of (?:[a-z]+ )?[a-z]+ (?:do|should|would) (?:i|we) (?:need(?: to (?:can|put "
                                    r"(?:up|by)|freeze))?|can|put (?:up|by)|freeze)|much (?:[a-z]+ )?[a-z]+ (?:do|should|"
                                    r"would) (?:i|we) (?:need to )?(?:can|put (?:up|by)|freeze)) (?:for (?:a|the|one) "
                                    r"(?:year|winter)|to (?:last|get through) (?:a|the) (?:year|winter))(?: for (?:my|our) "
                                    r"family| for a family of \w+| for \w+ people)?\s*[?.!]*\s*$", re.I), True),
    # (the second form, one crop's year put by, a sweep 2026-12-01: "how many jars of tomatoes do I need for a year?")
    # water stored long term and bleach for water (a sweep, 2026-12-03: these went to the model)
    ("water_to_store", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|should|can) (?:i|we) store (?:drinking )?water(?: long[- ]"
                                  r"term| for (?:emergencies|years|an emergency))?)\s*[?.!]*\s*$", re.I), True),
    ("bleach_for_water", re.compile(r"^\s*(?:hey mia,? )?(?:how much bleach (?:to|do (?:i|we) (?:need to|use to)|should (?:i|we) "
                                    r"use to) (?:purify|treat|disinfect|clean) (?:drinking )?water|"
                                    # into a tank or an amount, or a gallon's (a water sweep, 2026-12-10)
                                    r"how much bleach (?:do (?:i|we) |should (?:i|we) |to )?(?:put|add|use|need)?\s*(?:in|into|"
                                    r"for|per) (?:a |an |my |the |each |every )?(?:\d[\d,.]* ?(?:-?gallons?|gal|liters?|litres?)"
                                    r"(?: of water)?(?: (?:water )?(?:tank|barrel|drum|tote|cistern|jug))?|(?:water )?(?:tank|"
                                    r"barrel|drum|tote|cistern)|gallon of water|gallon)(?: of water)?(?: to make it (?:safe|"
                                    r"drinkable)(?: to drink)?)?|how (?:long|old) (?:does|"
                                    r"can|will) (?:a (?:gallon|bottle|jug) of )?(?:household |liquid )?bleach (?:last|keep|"
                                    r"stay good)(?: for (?:treating|"
                                    r"purifying) water)?|does bleach (?:expire|go bad|lose (?:its )?strength))\s*[?.!]*\s*$",
                                    re.I), True),
    # people's water only: never the chickens', the garden's or what a tank or barrel holds
    ("water_to_store", re.compile(r"^(?!.*\b(?:chickens?|hens|animals|livestock|goats?|garden|plants?|tomatoes|trees|tanks?|"
                                  r"barrels?|drums?|cistern|totes?|right now|in the)\b)\s*(?:hey mia,? )?how much "
                                  r"(?:drinking )?water (?:should|do|would) (?:i|we) (?:store|keep|stock|need to store|put "
                                  r"away)\b(?:(?! if\b| when\b| and\b).)*$", re.I), True),
    # the fourth live sweep (2026-12-01): meat birds "ready after they start laying", goats' hay in "cuttings", the
    # feed's cost from a library article, "how many cords do I have left?" answered with what he burns
    # the fourth live sweep (2026-12-01): meat birds "ready after they start laying", goats' hay in "cuttings", the
    # feed's cost from a library article, "how many cords do I have left?" answered with what he burns. Meat birds or
    # rabbits as the subject, the question whole (the review: "process the deer meat", "if one is sick" aren't this)
    ("when_to_butcher", re.compile(r"^\s*(?:hey mia,? )?(?:when (?:should|do|can) (?:i|we) (?:butcher|process|slaughter|harvest) "
                                   r"(?:(?:my|the|our) )?(?:\w+ )?(?:meat (?:chickens|birds|rabbits)|broilers|cornish(?: cross| rocks?)?|(?:freedom |red )?rangers|meat rabbits|fryers|rabbits)|when (?:to|should you) (?:butcher|process) (?:(?:my|the|our) )?(?:\w+ )?(?:meat (?:chickens|birds|rabbits)|broilers|cornish(?: cross| rocks?)?|(?:freedom |red )?rangers|meat rabbits|fryers|rabbits)|how old "
                                   r"(?:should|do) (?:(?:my|the|our) )?(?:\w+ )?(?:meat (?:chickens|birds|rabbits)|broilers|cornish(?: cross| rocks?)?|(?:freedom |red )?rangers|meat rabbits|fryers|rabbits) (?:be|need to be) (?:to|for|before) (?:butcher|process)\w*"
                                   r"|(?:at )?what age (?:do|should) (?:i|we|you) (?:butcher|process) (?:(?:my|the|our) )?(?:\w+ )?(?:meat (?:chickens|birds|rabbits)|broilers|cornish(?: cross| rocks?)?|(?:freedom |red )?rangers|meat rabbits|fryers|rabbits)|when "
                                   r"(?:are|will) (?:(?:my|the|our) )?(?:\w+ )?(?:meat (?:chickens|birds|rabbits)|broilers|cornish(?: cross| rocks?)?|(?:freedom |red )?rangers|meat rabbits|fryers|rabbits) be ready(?: to (?:butcher|process))?|when are (?:(?:my|the|our) )?(?:\w+ )?(?:meat (?:chickens|birds|rabbits)|broilers|cornish(?: cross| rocks?)?|(?:freedom |red )?rangers|meat rabbits|fryers|rabbits) ready(?: to (?:butcher|process))?)\s*[?.!]*\s*$", re.I), True),
    # an animal named, never hay to sell, mulch or bedding
    ("hay_needed", re.compile(r"^(?=.*\b(?:goats?|sheep|horses?|pon(?:y|ies)|cows?|cattle|steers?|alpacas?|llamas?|donkeys?|"
                              r"rabbits?|head)\b)(?!.*\b(?:did|left|have i|do i have|sell|sale|mulch|garden|nest|bedding|"
                              r"cut)\b)\s*(?:hey mia,? )?(?:"
                              # a grazer's feed cost (homestead_sums.feed_cost; a whole-turn sweep, 2026-12-03)
                              r"(?:how much (?:does|do|will|would) it cost|what does it cost) (?:me |us )?to feed (?:an? |my |"
                              r"the |one |our |\d+ (?:head of )?)?(?:goats?|sheep|horses?|pon(?:y|ies)|cows?|cattle|steers?|alpacas?|llamas?|"
                              r"donkeys?)(?: (?:a|per|each|for a|for the) (?:day|month|year|winter))?\s*[?.!]*\s*$|"
                              # a grazer's day without "hay" said (a whole-turn sweep, 2026-12-03: it went to the model)
                              r"how much (?:does|do|will|would) (?:an? |my |the |one |\d+ )?(?:goats?|sheep|horses?|"
                              r"pon(?:y|ies)|cows?|cattle|steers?|alpacas?|llamas?|donkeys?) eat (?:a|per|each|in a) "
                              r"day\s*[?.!]*\s*$|"
                              r"how (?:(?:much|many (?:bales of|bales)) hay|many (?:hay )?bales) "
                              r"(?:(?:do|will|would|should) (?:i|we) need\b|(?:does|do|will|would) (?:an? |my |the |one |\d+ )?"
                              r"\w+ (?:eat|need|go through)\b|for (?:an? |my |the |one |\d+ )?\w+\b)).*$", re.I), True),
    # "what's my feed cost per dozen" stays the eggs' own answer (get_eggs)
    ("feed_cost", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:does|do|is) it cost (?:me )?to feed (?:my|the|our) "
                             r"(?:chickens|hens|flock|birds)|(?:what|how much) (?:does|do) (?:my|the|our) (?:chickens|hens|"
                             r"flock|layers) cost(?: (?:me|us|to feed|to keep))?(?: (?:a|per|each) (?:month|week|year))?)"
                             r"\s*[?.!]*\s*$", re.I), False),
    # his own fuel price, said plainly, for the heat comparison ("propane is at 60%" stays a tank reading)
    ("set_heat_price", re.compile(r"^\s*(?:hey mia,? )?(?:(?:the )?(?:propane|heating oil|fuel oil|natural gas|firewood|wood|"
                                  r"pellets|electricity|power|a cord(?: of (?:fire)?wood)?|a ton of pellets) (?:is|are|"
                                  r"costs?|runs?|goes for|go for)|i pay|we pay|i'?m paying) (?:about |around )?\$\s?\d+"
                                  r"(?:\.\d+)?\s*(?:a|per|/)\s*(?:gallon|gal|therm|cord|ton|kwh)(?: for (?:propane|heating "
                                  r"oil|fuel oil|firewood|wood|pellets|electricity|power|natural gas))?(?: (?:here|now|"
                                  r"around here|delivered))?\s*[.!]?\s*$|^\s*(?:hey mia,? )?(?:a|one) (?:gallon of (?:propane|heating oil)|cord of "
                                  r"(?:fire)?wood|ton of pellets|therm of natural gas) (?:is|costs?|runs?|goes for) "
                                  r"(?:about |around )?\$\s?\d+(?:\.\d+)?(?: (?:here|now|around here|delivered))?"
                                  r"\s*[.!]?\s*$", re.I), True),
    ("heat_cost", re.compile(r"^\s*(?:hey mia,? )?(?:(?:what(?:'s| is) )?(?:the )?cheapest (?:way to heat|heat(?:ing)?(?: fuel)?)"
                             r"(?: (?:my|the|our|a) (?:house|home|place|cabin))?(?: in (?:the )?winter)?|what(?:'s| is) the "
                             r"cheapest (?:fuel|way) to heat (?:with|my (?:house|home))|compare (?:heating|heat) "
                             r"(?:costs|fuels)|how much (?:does|will) it cost to heat (?:my|the|our) (?:house|home)|"
                             r"which is cheaper,? (?:propane|wood|firewood|pellets|electric(?:ity)?|a heat pump|heating "
                             r"oil|natural gas) or (?:propane|wood|firewood|pellets|electric(?:ity)?|a heat pump|heating "
                             r"oil|natural gas)|is (?:a heat pump|wood|propane|pellets|electric heat) cheaper than "
                             r"(?:propane|wood|pellets|electric(?:ity| heat)?|heating oil|natural gas|a heat pump))"
                             r"\s*[?.!]*\s*$", re.I), False),
    # "how do I price my jam?" from his own recipe (the fourth sweep): a thing of his, never "my time", "my house", a
    # build (price_build's) or eggs (no recipe)
    ("price_my_goods", re.compile(r"^(?!.*\b(?:time|house|home|labou?r|services?|hourly|truck|car|build|job|quote|work|"
                                  r"eggs?|lawn|rental|apartment|resume)\b)\s*(?:hey mia,? )?(?:how (?:do|should) (?:i|we) "
                                  r"price(?: (?:my|our))?|what should (?:i|we) charge for(?: (?:my|our))?|how much should "
                                  r"(?:i|we) (?:sell|charge for)(?: (?:my|our))?|how much can (?:i|we) sell (?:my|our)|"
                                  r"what(?:'s| is) a (?:good|fair) price for (?:my|our)|what price should (?:i|we) put on "
                                  r"(?:my|our)) [a-z][\w' -]{1,30}?(?: for)?(?: (?:for|at|on) (?:the )?(?:market|farmers "
                                  r"market|etsy))?\s*[?.!]*\s*$", re.I), True),
    # self-sufficiency for his household; never land for a pond, a house, or to feed livestock
    ("land_needed", re.compile(r"^(?!.*\b(?:house|lot|mortgage|cost|price|buy|tax|pond|horses?|cattle|cows?|sheep|goats?|"
                               r"livestock|pigs?)\b)\s*(?:hey mia,? )?(?:how (?:many acres|much land)(?= to feed\b)|"
                               r"how (?:many acres|much land) (?:do|would|will|does)"
                               r" (?:i|we|it take|a family(?: of \w+)?)(?: (?:need|take))?|how (?:many acres|much land) (?:for|"
                               r"to be))(?: to (?:be|become|live) (?:self[- ]?(?:sufficient|reliant)|off (?:the )?grid)| "
                               r"self[- ]?(?:sufficient|sufficiency|reliant|reliance)| to homestead| for a homestead| to "
                               r"(?:feed(?: (?:a family(?: of \w+)?|\w+ people|my family|us|me|ourselves|myself))?|grow (?:all )?(?:our|my) "
                               r"(?:own )?food)(?: for [\w ]{1,30})?)?(?: for (?:a family "
                               r"of \w+|\w+ people|my family|us|me(?: and my \w+)?))?\s*[?.!]*\s*$", re.I), True),
    # quitting his job, from his own money (the fourth sweep: "The Dungeon (your job) doesn't have a pay rate")
    ("quit_runway", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:money )?(?:do|would|should) (?:i|we) need(?: to have)?(?: to "
                               r"save| saved)? (?:to|before (?:i|we)) (?:quit|leave) (?:my|the|our) (?:jobs?|day jobs?|"
                               r"work)|can (?:i|we) afford to (?:quit|leave) (?:my|the|our) (?:jobs?|day jobs?)(?: yet)?|"
                               r"can (?:i|we) afford to go full[- ]time on the (?:homestead|farm|business)|when can (?:i|"
                               r"we) (?:quit|leave) (?:my|our) (?:jobs?|day jobs?)|how long (?:could|can) (?:i|we) "
                               r"(?:last|live|go|survive) (?:without|if i quit) (?:my|the|a) (?:job|paycheck)|how many "
                               r"months (?:could|can) (?:i|we) live on (?:my|our) savings|how much runway do (?:i|we) "
                               r"have|"
                               # a whole-turn sweep, 2026-12-03: these went to the model
                               r"how long (?:will|would|could) (?:my|our) (?:savings|money|cash) last(?: (?:if (?:i|we) "
                               r"(?:quit|lost) (?:my|our|the) (?:jobs?|day jobs?|paycheck)|without (?:my|a|the) (?:job|"
                               r"paycheck)))?)\s*[?.!]*\s*$|^\s*(?:hey mia,? )?(?:i|we)(?: have|'ve got| have got|'ve) (?:about "
                               r"|around )?\$?\s?\d[\d,]*(?:\.\d+)?\s*(?:k|grand)? (?:dollars )?(?:saved(?: up)?|in "
                               r"savings)\s*[.!]?\s*$", re.I), True),
    # the fifth live sweep (2026-12-01): a hive "up to 50 kg a year", fruit trees "a mix of 3-5", compost a page of
    # unrelated facts, a fish pond "I don't have a trip called 'pond'"
    ("fruit_trees", re.compile(r"^\s*(?:hey mia,? )?how many fruit trees (?:should|do|would|will|does) (?:i|we|a family) "
                               r"(?:plant|need)(?: (?:for|to feed) (?:a family of \w+|\w+ people|the \w+ of us|my family|our family|us|me|a family))?\s*[?.!]*\s*$|^\s*(?:hey mia,? )?how many fruit trees "
                               r"(?:to feed|for) (?:a family of \w+|\w+ people|the \w+ of us|my family)\s*[?.!]*\s*$|"
                               # an acre's orchard (a sweep, 2026-12-02)
                               r"^(?=[^?]*\b(?:fruit|apple|peach|pear|plum|cherry|orchard)\b)\s*(?:hey mia,? )?how many "
                               r"(?:fruit |apple |peach |pear |plum |cherry |orchard )?trees (?:can (?:i|we) "
                               r"(?:plant|fit|put) |should (?:i|we) plant |do (?:i|we) plant |fit )?(?:per|an|on an|in an|to "
                               r"an|on one|in one) acre(?: (?:for|of|in) (?:an |my |the )?orchard)?\s*[?.!]*\s*$",
                               re.I), True),
    ("manure_made", re.compile(r"^(?!.*\b(?:sell|buy|price|cost|spread(?:er)?|did)\b)\s*(?:hey mia,? )?how much (?:manure|poop|"
                               r"dung|waste) (?:does|do|will|would) (?:an? |my |the |one |our )?(?:\d+ |two |three |four |five "
                               r"|six |ten |twelve |twenty |a dozen |dozen )?"
                               r"(?:cows?|cattle|steers?|horses?|pigs?|hogs?|goats?|sheep|chickens?|hens?|rabbits?|ducks?|"
                               r"turkeys?) (?:make|produce|put out|give|create)(?: (?:a|per|each) (?:day|year|week))?"
                               r"\s*[?.!]*\s*$", re.I), True),
    ("fence_for_acres", re.compile(r"^\s*(?:hey mia,? )?how (?:much|many (?:feet|rolls) of) (?:fence|fencing|woven wire|"
                                   r"field fence|barbed wire)(?: (?:do|will|would) (?:i|we) need)? (?:for|to fence|to go "
                                   r"around|around) (?:a |an |my |the )?(?:\d+\s+1/2|\d+/\d+|\d+(?:\.\d+)?|an|a|one|two|three|"
                                   r"four|five|ten|half an|half|quarter|three quarters?)(?: of an?)? acres?(?: (?:pasture|field|lot|property|place|with barbed wire))?"
                                   r"\s*[?.!]*\s*$", re.I), True),
    # what starting takes, a harvest and hives an acre (a sweep, 2026-12-02: these went to the model)
    ("hives_for_honey", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:do|would|will) (?:i|we) need (?:to|for) (?:start|get "
                                   r"started (?:with|in)|get into) (?:beekeeping|keeping bees|bees|a bee ?hive|bee ?hives)|"
                                   r"how much honey (?:can|will|could|should) (?:i|we) (?:harvest|get|take|expect)(?: (?:from|"
                                   r"off) (?:a|one|each|my) (?:bee ?)?hive)?(?: (?:a|each|the first) year)?|how many (?:bee ?)?"
                                   r"hives (?:per|an|can (?:i|we) (?:keep|put) on (?:an?|one|my|\d+)) acres?)\s*[?.!]*\s*$",
                                   re.I), True),
    ("hives_for_honey", re.compile(r"^(?!.*\b(?:did|have i|do i have|died|lost|pollinat\w*)\b)\s*(?:hey mia,? )?(?:how many "
                                   r"(?:bee ?hives|hives|bees|colonies) (?:(?:do|should|would) (?:i|we) (?:need|get|have|"
                                   r"keep)(?: to get)? ?)?(?:for )?(?:(?:\d[\d,]*|(?:a|one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty)(?: hundred)?) (?:lb|lbs|pounds) of )?(?:honey)?"
                                   r"(?: a year)?|how much honey (?:does|will|can|do|would) (?:a|one|each|my|the) "
                                   r"(?:bee ?)?hive (?:make|produce|give|yield)(?: a year| in a year| each year)?|"
                                   # from one hive, and the bees in one (a sweep, 2026-12-02: it went to the model)
                                   r"how much honey (?:can|will|should|might) (?:i|we) (?:get|take|harvest)(?: (?:this|a|"
                                   r"next) year)?\s*[?.!]*\s*$|"
                                   r"how much honey (?:can|will|do|would) (?:i|we|you) (?:get|take|harvest) (?:from|off|out "
                                   r"of) (?:a|one|each|my|the) (?:bee ?)?hive(?: a year| in a year| each year)?|how many "
                                   r"bees (?:are )?(?:in|live in) (?:a|one|the|my) (?:bee ?)?(?:hive|colony)|"
                                   # starting bees (a sweep, 2026-12-01: it went to the model)
                                   r"how much (?:does|do|would|will) (?:it cost to )?(?:start|get into|get started (?:in|"
                                   r"with)) (?:beekeeping|bees|a (?:bee ?)?hive)(?: cost)?|how much (?:does|do|would|will) "
                                   r"(?:a |an |one |two |\d+ )?(?:bee ?hives?|hives? of bees|beekeeping) cost(?: to start| "
                                   r"to get started| to set up)?)"
                                   r"\s*[?.!]*\s*$", re.I), True),
    # the beds or garden only, never per hole, a lawn, potting mix or the neighbor's (the review)
    # lime by the acre is core/land_rules' (a sweep, 2026-12-02: it went to the model)
    # the herd's care (a livestock sweep, 2026-12-11: 22 of 40 went to the model); core/animal_facts.stock_answer decides
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"what (?:do|should) (?:i|we) do (?:when|if) (?:my|the|our|a) (?:goat|doe|ewe|cow|heifer|sheep) (?:is )?(?:in labou?r|kidding|calving|lambing|giving birth)"
                                r"|(?:my|the|our) (?:goat|doe|ewe|cow|heifer) is (?:in labou?r|kidding|calving|lambing)(?:,? what (?:do|should) (?:i|we) do)?"
                                r"|how (?:do|can|should|would) (?:i|we|you) (?:hand )?milk (?:a |my |the |our )?(?:goat|cow|doe)"
                                r"|how (?:do|can|should|would) (?:i|we|you) (?:disbud|dehorn) (?:a |my |the |our )?(?:goat )?(?:kids?|goats?|calf|calves)"
                                r"|what(?:'s| is) (?:the |a )?famacha(?: score| chart| card)?"
                                r"|how (?:do|can|should|would) (?:i|we|you) (?:check|test) (?:a |my |the |our )?(?:goats?|sheep|lambs?) for worms|how (?:do|can) (?:i|we|you) (?:tell|know) if (?:my |a |the )?(?:goats?|sheep) (?:has|have) worms"
                                r"|how (?:do|can|should|would) (?:i|we|you) (?:halter[- ]?(?:train|break)|break) (?:a |my |the )?(?:calf|steer|heifer)(?: to lead)?"
                                r"|what (?:do|should) (?:i|we) do (?:if|when) (?:a |my |the )?cow (?:has|gets|is down with) milk fever|how (?:do|can|should|would) (?:i|we|you) (?:treat|prevent) milk fever"
                                r"|how (?:do|can|should|would) (?:i|we|you) pasteuri[sz]e (?:raw |goat |cow )?milk(?: at home)?"
                                r"|how much (?:feed )?(?:does|will) (?:a |my )?pig eat (?:before|until|to) (?:butcher\w*|slaughter|market)(?: weight)?"
                                r"|how long (?:does it take|will it take|do i need) to (?:raise|grow) (?:a )?pigs? to (?:butcher|market|slaughter) weight"
                                r"|how (?:big|large) (?:should|does|do) (?:a |my |the )?pig (?:pen|run|shelter) (?:be|need to be)"
                                r"|how (?:do|can|should|would) (?:i|we|you) (?:keep|stop) (?:my |the )?pigs (?:from )?rooting(?: up)?(?: everything| the pasture| the yard)?"
                                r"|when (?:should|do) (?:i|we|you) castrate (?:a |my |the )?(?:piglets?|pigs?|boars?|lambs?|calf|calves|bull calves)"
                                r"|how (?:do|can|should|would) (?:i|we|you) shear (?:a |my |the )?sheep|how often (?:do|does|should) (?:a )?sheep (?:need|get|be) (?:shearing|shorn|sheared)"
                                r"|how (?:do|can) (?:i|we|you) (?:tell|know) if (?:a |my |the )?(?:sheep|goat|lamb) is (?:sick|ill|unwell)"
                                r"|how (?:do|can|should|would) (?:i|we|you) breed rabbits|why (?:did|does|would) (?:my |a |the )?(?:rabbit|doe) (?:eat|kill) (?:her |its )?(?:babies|kits|young|litter)"
                                r"|how (?:do|can|should|would) (?:i|we|you) (?:raise|keep|start (?:raising|keeping)) ducks?(?:lings)?|do ducks need (?:a )?(?:pond|pool)|how many eggs do ducks lay(?: a year)?"
                                r"|how (?:do|can|should|would) (?:i|we|you) (?:keep|get) (?:a |my |the )?duck (?:house|coop|pen) clean|how (?:do|can|should|would) (?:i|we|you) clean (?:a |my |the )?duck (?:house|coop|pen)"
                                r"|how (?:do|can|should|would) (?:i|we|you) (?:raise|keep|start raising) turkeys"
                                r")\s*[?.!]*\s*$", re.I), True),
    # keeping bees and the orchard's care (a bee and orchard sweep, 2026-12-11: 30 of 40 went to the model); the tables
    # decide (core/animal_facts.bee_answer, core/land_rules), the routes need the subject's own words
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"how (?:do|can|should|would) (?:i|we|you) (?:start|get started (?:with|in)|get into) (?:bee ?keeping|keeping bees|bees)|how (?:do|can) (?:i|we) become a beekeeper"
                                r"|how much honey (?:should|do) (?:i|we) leave(?: (?:for|in) (?:the )?(?:bees|hive))?(?: for (?:the )?winter)?"
                                r"|how (?:do|can|should|would) (?:i|we|you) (?:treat|treat (?:my )?(?:bees|hives?) for|get rid of|control|check for) (?:varroa )?mites(?: (?:in|on) (?:my |the )?(?:bees|hives?))?|how (?:do|can|should|would) (?:i|we|you) treat for varroa(?: mites)?"
                                r"|how (?:do|can|should|would) (?:i|we|you) do (?:a |an )?(?:mite count|alcohol wash|sugar roll)|how (?:do|can|should|would) (?:i|we|you) count (?:varroa )?mites"
                                r"|how (?:do|can|should|would) (?:i|we|you) catch (?:a |the )?swarm(?: of (?:honey ?)?bees)?|why (?:are|do|did|is) (?:my |the )?(?:honey ?)?(?:bees|hive) (?:keep )?swarm(?:ing|ed)?"
                                r"|how (?:do|can) (?:i|we|you) (?:know|tell) if (?:my |a |the )?(?:hive|colony|bees) (?:is|are) queen ?less|is my hive queen ?less"
                                r"|how (?:do|can|should|would) (?:i|we|you) feed (?:my |the )?(?:honey ?)?bees(?: sugar (?:water|syrup))?|what (?:ratio|mix) (?:of )?sugar (?:water|syrup) (?:for|do) (?:i give )?(?:my )?bees"
                                r"|how (?:do|can|should|would) (?:i|we|you) winteri[sz]e (?:a |my |the )?(?:bee ?)?hives?"
                                r"|how (?:do|can|should|would) (?:i|we|you) (?:extract|get|harvest) honey without (?:an? )?extractor"
                                r"|how (?:do|can|should|would) (?:i|we|you) (?:render|melt|clean) (?:bees ?wax|wax cappings|cappings)"
                                r"|what (?:plants|flowers|trees) (?:are good for|attract|feed|should i plant for) (?:honey ?)?bees"
                                r"|how far (?:do|will|can) (?:honey ?)?bees (?:fly|travel|go|forage)(?: for food| to forage)?"
                                r"|how many (?:bee ?)?hives can (?:i|we) (?:have|keep|put) (?:on|per) (?:an|one|my|a) (?:acre|property|lot)"
                                r"|how (?:do|can|should|would) (?:i|we|you) (?:keep|protect) (?:my )?(?:bee ?hives|hives|bees) (?:from|safe from) bears|how (?:do|can|should|would) (?:i|we|you) keep bears (?:away from|out of) (?:my )?(?:bee ?hives|hives|bees)"
                                r"|what(?:'s| is) the difference between (?:a )?langstroth and (?:a )?top ?bar(?: hive)?|(?:langstroth|top ?bar) (?:or|vs\.?) (?:langstroth|top ?bar)(?: hive)?"
                                r"|how (?:do|can|should|would) (?:i|we|you) (?:make|do) (?:a )?split(?: (?:a|my) (?:bee ?)?hive)?|how (?:do|can|should|would) (?:i|we|you) split (?:a |my )?(?:bee ?)?hive"
                                r")\s*[?.!]*\s*$", re.I), True),
    # the orchard, a second round (an orchard sweep two, 2026-12-11: 25 of 40 went to the model); land_rules decides
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"how (?:do|can|should) (?:i|we|you) plant (?:a |my )?(?:fruit|apple|peach|pear|plum|cherry) tree"
                             r"|why are my (?:apples|pears|peaches|plums|fruit) (?:falling|dropping)(?: off)?(?: early| too early)?"
                             r"|what rootstock should (?:i|we) (?:use|get|buy|choose)|which rootstock is best"
                             r"|how (?:do|can|should) (?:i|we|you) (?:keep|stop) (?:rabbits|voles|mice) (?:from )?(?:chewing|eating|girdling) (?:my )?(?:fruit )?trees"
                             r"|how (?:do|can|should) (?:i|we|you) spray (?:my )?fruit trees(?: organically)?"
                             r"|what is dormant (?:oil|spray)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:deal with|treat|get rid of|prevent) apple scab"
                             r"|how (?:do|can|should) (?:i|we|you) prune (?:my )?blueberr(?:y bushes|ies)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:grow|plant) (?:grapes|grape ?vines|elderberries|figs|fig trees|pears|pear trees|cherries|cherry trees)"
                             r"|how (?:do|can|should) (?:i|we|you) prune (?:my )?grape(?:s| ?vines)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:build|make) a grape (?:trellis|arbor)"
                             r"|when (?:do|should) (?:i|we) (?:pick|harvest) pears"
                             r"|how (?:do|can|should) (?:i|we|you) (?:keep|stop) birds (?:off|from eating) (?:my )?(?:berries|blueberries|cherries|strawberries|fruit|grapes)"
                             r"|how (?:do|can|should) (?:i|we|you) water (?:a )?(?:new|young|newly planted) trees?|how much should (?:i|we) water (?:my )?fruit trees"
                             r"|how (?:do|can|should) (?:i|we|you) (?:fertilize|feed) (?:my )?fruit trees"
                             r"|how (?:do|can|should) (?:i|we|you) (?:start|plan|plant) (?:an |a |my )?(?:home |small )?orchard"
                             r"|how (?:do|can|should) (?:i|we|you) (?:grow|keep) a (?:meyer )?(?:lemon|lime|citrus) tree (?:indoors|inside)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:propagate|root) (?:a )?figs?(?: tree)?|how (?:do|can|should) (?:i|we|you) take (?:a )?fig cuttings?"
                             r"|how (?:do|can|should) (?:i|we|you) take cuttings (?:from|of) (?:a )?(?:currant|gooseberry)(?: bush)?"
                             r")\s*[?.!]*\s*$", re.I), True),
    ("grow_rule", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can|should) (?:i|we|you) (?:lower|acidify) (?:the )?soil ph(?: for (?:my )?blueberries)?\s*[?.!]*\s*$", re.I), True),
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"why (?:is|isn'?t|won'?t|doesn'?t) (?:my |the |our )?(?:apple|pear|peach|plum|cherry|apricot|fruit) trees? (?:not )?(?:producing|bearing|fruiting|blooming|flowering)(?: (?:any )?(?:fruit|apples|pears|peaches))?"
                             r"|my (?:apple|pear|peach|plum|cherry|apricot|fruit) trees? (?:isn'?t|won'?t|doesn'?t|never) (?:producing|bearing|fruiting|produce|bear|fruit)(?: (?:any )?fruit)?"
                             r"|when (?:do|should) (?:i|we|you) spray (?:my |the )?(?:apple|pear|peach|plum|cherry|apricot|fruit) trees?|what(?:'s| is) the spray (?:schedule|calendar) for (?:apple|pear|peach|plum|cherry|apricot|fruit) trees?"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:protect|keep) (?:my |the |young )?(?:apple|pear|peach|plum|cherry|apricot|fruit) trees? (?:from|safe from) deer|how (?:do|can|should|would) (?:i|we|you) keep deer (?:off|away from|out of) (?:my )?(?:apple|pear|peach|plum|cherry|apricot|fruit) trees?"
                             r"|how (?:do|can|should|would) (?:i|we|you) thin (?:my )?(?:apples|pears|peaches|plums|fruit)(?: on (?:the|my) trees?)?"
                             r"|what (?:fruit trees|fruit) (?:grow|will grow|do well|can i grow) in zone \d+"
                             r"|do (?:apple|pear|cherry|plum) trees need (?:a )?(?:pollinator|another tree|two trees|cross[- ]pollination)"
                             r"|how (?:do|can|should|would) (?:i|we|you) plant (?:a )?bare[- ]?root (?:fruit )?trees?"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:fix|treat|stop|get rid of|deal with) fire ?blight|what (?:do i do about|is) fire ?blight"
                             r"|why (?:are|is) (?:my )?(?:peaches|plums|cherries|nectarines|apricots) rotting(?: on the tree)?"
                             r"|how (?:do|can|should|would) (?:i|we|you) make (?:apple )?cider|how (?:do|can|should|would) (?:i|we|you) press (?:apples|cider)"
                             r"|how (?:do|can|should|would) (?:i|we|you) propagate grape(?:s|vines?)?|how (?:do|can|should|would) (?:i|we|you) (?:root|start|grow) grape(?:s|vines?)? from cuttings"
                             r")\s*[?.!]*\s*$", re.I), True),
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:how deep (?:should|does|do|must) (?:a|my|the|our) root ?cellar "
                             r"(?:be|go)|what depth (?:should|for) (?:a|my|the) root ?cellar(?: be)?)\s*[?.!]*\s*$", re.I),
     True),
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?how much (?:ag |agricultural |garden )?lime (?:do (?:i|we) need )?(?:per|"
                             r"an?|for (?:a|an|one|my|the|our)) (?:acre|lawn|garden|field|pasture|yard)\s*[?.!]*\s*$", re.I),
     True),
    # the land's sums (core/land_sums, a sweep 2026-12-02: these went to the model)
    ("land_sum", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:much|many square feet) (?:does|will) (?:a|one) (?:cubic )?yard of "
                            r"mulch cover|how many (?:bags|yards|cubic yards) of mulch (?:do|would|will) (?:i|we) need(?: for "
                            r"[^?]{3,40})?|how much mulch (?:do|would|will) (?:i|we) need for (?:a |an |my |the )?\d[^?]{2,40}|"
                            r"how much (?:grass |lawn |pasture )?seed (?:do (?:i|we) need )?(?:per|an?|for (?:a|an|one|my|the|"
                            r"\d+)) (?:acre|1,?000 (?:sq(?:uare)? ?(?:ft|feet)))s?|how much (?:grass |lawn )?seed (?:for|to "
                            r"(?:seed|plant|overseed)) (?:a |my |the )?(?:lawn|yard|pasture)[^?]{0,30}|when should (?:i|we) "
                            r"overseed(?: (?:my|the|our) (?:lawn|yard|grass))?|how much fertili[sz]er (?:per|an?|for (?:a|an|"
                            r"one|my|the)) (?:acre|lawn|garden|field|pasture|hay field)|how many (?:hay )?bales (?:per|an?|"
                            r"from (?:a|an|one|\d+(?:\.\d+)?)) acres?(?: of hay)?|how much is (?:an?|one|\d+(?:\.\d+)?) "
                            r"acres? of hay worth|how much (?:does|would) it cost to clear (?:an?|one|\d+(?:\.\d+)?) acres?"
                            r"(?: of [a-z ]{3,20})?|how much (?:does|is) (?:land|farmland|pasture|acreage) (?:cost|go for|"
                            r"worth)(?: (?:per|an?) acre)?|what(?:'s| is) (?:land|farmland) (?:going for|worth) (?:per|an?) "
                            r"acre)\s*[?.!]*\s*$", re.I), True),
    ("compost_needed", re.compile(r"^\s*(?:hey mia,? )?(?:how much compost (?:(?:do|should|would|will) (?:i|we) need(?: to buy)?|"
                                  r"does (?:a|my|the|our) (?:garden|beds?) need)|how many (?:cubic )?yards of compost (?:do|"
                                  r"should|would|will) (?:i|we) need|how much compost)(?: for (?:my|the|our) (?:garden|"
                                  r"beds|raised beds|vegetable garden)| for (?:an? )?\d+(?:\.\d+)?'? ?(?:x|by) ?\d+(?:\.\d+)?'?"
                                  # a raised bed, its depth said (a sweep, 2026-12-02: it went to the model)
                                  r" (?:raised )?(?:garden|bed|plot)(?:,? \d+(?:\.\d+)? ?(?:inches|inch|in) deep)?| for \d+ "
                                  r"(?:raised )?beds(?: (?:that are |of )?\d+ ?(?:x|by) "
                                  r"?\d+)?| for \d[\d,]* (?:square feet|sq\.? ?ft\.?|sqft))?(?: a year| this year)?"
                                  r"\s*[?.!]*\s*$|"
                                  # mulch for the beds (a sweep, 2026-12-01: "how much straw for a 4x8 bed?" went to
                                  # the model)
                                  r"^\s*(?:hey mia,? )?(?:how (?:much |many (?:bales of )?)(?:straw|mulch|wood ?chips|leaves)(?: mulch)? (?:(?:do|"
                                  r"should|would|will) (?:i|we) need )?(?:for|to (?:cover|mulch)) (?:my |the |our |an? )?"
                                  r"(?:\d+(?:\.\d+)?'? ?(?:x|by) ?\d+(?:\.\d+)?'? ?(?:garden|beds?|plot)|\d+ (?:raised )?beds"
                                  r"(?: (?:that are |of )?\d+ ?(?:x|by) ?\d+)?|\d[\d,]* (?:square feet|sq\.? ?ft\.?|sqft)(?: "
                                  r"of (?:garden|beds?))?|garden|beds|raised beds|vegetable garden)|"
                                  # bales for the garden, straw's (a sweep, 2026-12-02: it went to the model)
                                  r"how many bales (?:(?:do|should|would|will) (?:i|we) need )?(?:for|to (?:cover|mulch)) "
                                  r"(?:my |the |our |an? )?(?:\d+(?:\.\d+)?'? ?(?:x|by) ?\d+(?:\.\d+)?'? )?(?:garden|beds?|raised "
                                  r"beds?|vegetable garden)|"
                                  # soil to fill a raised bed (a garden sweep, 2026-12-01)
                                  r"how much (?:soil|dirt|garden soil|topsoil|fill|raised bed mix) (?:(?:do|will|would) (?:i|"
                                  r"we) need )?(?:for|to fill) (?:a |an |my |the |our )?\d+(?:\.\d+)?'? ?(?:x|by) ?\d+(?:\.\d+)?"
                                  r"'?(?: ?(?:x|by) ?\d+(?:\.\d+)?)? (?:raised )?(?:garden )?beds?(?: \d+ (?:inches|inch|in) "
                                  r"deep)?)\s*[?.!]*\s*$", re.I), True),
    # fish only, never ducks, swimming or irrigation (the review)
    ("fish_pond", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:big|large) (?:of )?an? (?:fish )?pond (?:do|would|should) (?:i|we) "
                             r"(?:need|dig)|what size (?:fish )?pond (?:do|would|should) (?:i|we) need|how (?:big|large) "
                             r"should (?:my|our|a|the) fish pond be|how (?:big|large) (?:of )?an? (?:fish )?pond)(?: for "
                             r"(?:fish|(?:\d[\d,]*|(?:a|one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty)(?: hundred)?) (?:lb|lbs|pounds) of fish)| to (?:raise|grow) fish)?(?: a year)?"
                             r"\s*[?.!]*\s*$", re.I), True),
    # an aquaponics tank's gallons, fish and grow bed (a sweep, 2026-12-02: each went to the model)
    ("fish_pond", re.compile(r"^\s*(?:hey mia,? )?(?:(?=[^?]*\b(?:fish|aquaponics?|\d+(?:\.\d+)?\s*'?\s*(?:x|by)\s*\d+))"
                             r"(?![^?]*\b(?:propane|gas|fuel|oil|diesel|septic|cistern|rain|stock tank|trough)\b)how "
                             r"many gallons (?:is|are|"
                             r"in|does|will) (?:a |an |my |the )?[^?]{0,30}?\btanks?\b[^?]{0,30}?(?: hold)?|how many (?:tilapia|fish|catfish|perch|bluegill|trout) "
                             r"(?:per|a|for (?:a|an|my|the|each)) (?:\d[\d,]* ?)?(?:gallons?|gal\b|tank|aquaponics "
                             r"(?:tank|system))[^?]{0,20}?|(?=[^?]*\b(?:fish|tank|gallons?|aquaponics?)\b)how (?:big|large) "
                             r"(?:should|does|do|would) (?:my|the|a|our) grow ?beds? (?:be|need to be)[^?]{0,40}?)"
                             r"\s*[?.!]*\s*$", re.I), True),
    # "how much rainwater can I collect?" off his own roof, at his own yearly rain (the fifth sweep: an inch a month
    # assumed); and his yearly rain said, kept
    ("rain_catchment", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                  # a whole-turn sweep, 2026-12-03: it went to the model
                                  r"how (?:many gallons|much water) (?:does|will|would) (?:a|an|one|1) (?:inch|1 inch|"
                                  r"one inch|1\" ?|inch of) ?(?:of )?rain(?:fall)? (?:put|give|drop|make) (?:on|off|from) (?:my|"
                                  r"the|our|a) (?:roof|barn roof|shed roof|metal roof|house)|"
                                  # a sweep, 2026-12-02: a roof's gallons from an inch, said this way, went to the model
                                  r"how many gallons (?:of water )?(?:(?:can|could|will|would) (?:i|we) (?:get|catch|"
                                  r"collect) )?(?:off|from) (?:a|an|my|our|the) \d[\d,]* ?(?:sq\.? ?ft\.?|square[- ]f(?:oo|"
                                  r"ee)t|sqft) (?:roof|barn roof|shed roof|metal roof)(?: (?:in|from|with|for) (?:an|one|"
                                  r"each|1) inch(?: of rain(?:fall)?)?)?|how much (?:rain ?water|rain|water) (?:can|could|would|will) (?:i|we) "
                                  r"(?:collect|catch|harvest|save)(?: (?:off|from) (?:a|an|my|our|the) (?:\d[\d,]* ?(?:sq\.? ?"
                                  r"ft\.?|square[- ]f(?:oo|ee)t|sqft) )?(?:roof|barn roof|shed roof|metal roof))?(?: (?:a|each|per) "
                                  r"(?:year|month))?|how much (?:rain ?water|rain|water) (?:can|could|would|will) (?:my|our|the|a|an) (?:\d[\d,]* ?(?:sq\.? ?"
                                  r"ft\.?|square[- ]f(?:oo|ee)t|sqft) )?(?:roof|barn roof|shed roof|metal roof|house) (?:catch|"
                                  r"collect|give|shed)(?: (?:a|each|per|in a) (?:year|month))?|"
                                  r"(?:we|i) get (?:about |around )?\d+(?:\.\d+)? (?:inches|in) of rain"
                                  r"(?:fall)? (?:a|per|each) year(?: here)?|"
                                  # a roof's size said (a sweep, 2026-12-01: "how many gallons does a 1000 sq ft roof
                                  # collect?" went to the model)
                                  r"how (?:many gallons(?: of (?:rain ?)?water)?|much (?:rain ?)?water) (?:does|will|would|"
                                  r"can|could) (?:a|an|my|our|the) (?:\d[\d,]* ?(?:sq\.? ?ft\.?|square[- ]f(?:oo|ee)t|sqft) |"
                                  r"\d+ ?(?:x|by) ?\d+ )?(?:roof|barn roof|shed roof|metal roof)(?: of \d[\d,]* ?(?:sq\.? ?ft"
                                  r"\.?|square feet))? (?:collect|catch|give|yield|get|shed|make)(?: (?:a|each|per) (?:year|"
                                  r"month|inch of rain))?)\s*[?.!]*\s*$", re.I), True),
    # the sixth live sweep (2026-12-01): canning plants asked "which asset?", a generator's size asked for fuel, battery
    # storage had no answer, a pig got the pricing template; each question whole
    ("plants_for_canning", re.compile(r"^\s*(?:hey mia,? )?how many (?:tomato|paste tomato|roma|bean|green bean|cucumber|pickling "
                                      r"cucumber) plants? (?:(?:do|should|would) (?:i|we) (?:need|plant|grow) )?(?:for|to) "
                                      r"(?:canning|can|put up|pickles|pickling|make (?:sauce|pickles))(?: (?:\d+ (?:quarts|jars)|a "
                                      r"year))?(?: for (?:a family of \w+|\w+ people|the \w+ of us|my family|our family|us|me))?\s*[?.!]*\s*$", re.I), True),
    ("generator_size", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                  # a generator running a load, asked (a whole-turn sweep, 2026-12-03)
                                  r"(?:can|will|would) (?:my|a|the|our) (?:\d[\d,]* ?(?:watt|w) )?(?:portable |inverter )?"
                                  r"generator (?:run|handle|power|start) (?:the |my |our |a )?(?:well pump|freezer|fridge|"
                                  r"refrigerator|furnace|sump pump|water heater|air conditioner|house|whole house)\s*[?.!]*\s*$|(?:what size|how big (?:of )?an?|how many watts?(?: of)?|how much) "
                                  r"generator (?:do|would|should) (?:i|we) (?:need|get|buy)(?: (?:for|to run) (?:the |my |our )?(?:house|home|"
                                  r"essentials|well pump|freezer|homestead))?|"
                                  # a generator's own watts: will it run a load, how long (a sweep, 2026-12-02)
                                  # its fuel's hours are generator_runtime's: "run on a gallon" (the review)
                                  r"(?![^?]*\bon (?:a|one|the|my|half a|\d+) (?:gallon|tank|full tank|liter|litre|can)s?\b)"
                                  r"(?:can|will|would) (?:a|an|my|the|our) \d[\d,]* ?-?(?:watts?|w) (?:inverter |portable )?"
                                  r"generator (?:run|handle|power|start) (?:the |my |our |a |an )?(?:\d+ ?v(?:olt)? )?[a-z ]{3,30}?|"
                                  r"(?![^?]*\bon (?:a|one|the|my|half a|\d+) (?:gallon|tank|full tank|liter|litre|can)s?\b)"
                                  r"how long (?:will|can|would|does) (?:a|an|my|the|our) \d[\d,]* ?-?(?:watts?|w) (?:inverter |"
                                  r"portable )?generator run (?:the |my |our |a |an )?(?:\d+ ?v(?:olt)? )?[a-z ]{3,30}?)"
                                  r"\s*[?.!]*\s*$", re.I), True),
    # a panel to charge a battery (core/power_sums, a sweep 2026-12-02: it went to the model or the house's panels)
    ("panel_for_battery", re.compile(r"^\s*(?:hey mia,? )?(?:what size|how big (?:of )?an?|how many watts? of|how many) "
                                     r"(?:solar )?panels? (?:do (?:i|we) need )?(?:to charge|for|to keep up|to top up) (?:an? |my |"
                                     r"the |our )?(?:\d+(?:\.\d+)? ?-?(?:ah|amp ?hours?) )?(?:\d+ ?v(?:olt)? )?(?:\d+(?:\.\d+)? ?-?"
                                     r"(?:ah|amp ?hours?) )?(?:lithium |lead[- ]acid |agm |deep[- ]cycle )?(?:battery|batteries)"
                                     r"\s*[?.!]*\s*$", re.I), True),
    ("battery_size", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                # one appliance's battery (a sweep, 2026-12-02: these went to the model)
                                r"(?:how big (?:a |of a )?|what size (?:of )?|how many )batter(?:y|ies)(?: bank)? "
                                r"(?:do (?:i|we) need |would (?:i|we) need |should (?:i|we) get )?(?:for|to run|to "
                                r"power|to keep) (?:a |an |my |the |our )?(?:chest |upright |deep |small |mini )?(?:freezer|fridge|refrigerator|well pump|cpap|incubator|heat lamp|sump pump|fish tank heater|(?:electric )?fence charger|aquaponics pumps?)(?: (?:running|going|on))?(?: for (?:a|one|\d+|two|three) "
                                r"(?:days?|nights?))?|"
                                r"(?:how much (?:solar )?battery(?: storage| capacity| bank)?|how big "
                                r"(?:of )?an? battery(?: bank)?|how many kwh of batter(?:y|ies)|how many batteries) (?:do|"
                                r"would|should) (?:i|we) need(?: for (?:\d+ days?|the house|my essentials|off grid|backup|"
                                r"(?:my|the|our) solar|solar))?|how many batteries for (?:my|the|our) (?:solar|house|essentials|"
                                r"cabin|off grid(?: setup)?)|"
                                # a sweep, 2026-12-02: "how big a battery bank for a cabin?" went to the model
                                r"how big (?:of )?an? battery(?: bank)? (?:for|do (?:i|we) need for) (?:a|an|my|the|our) "
                                r"(?:house|home|homestead|off grid (?:home|house|setup)))\s*[?.!]*\s*$", re.I),
     True),
    # a generator's hours on his fuel, and how long stored fuel keeps (a sweep, 2026-12-01: both went to the model)
    # the freezer on the generator (homestead_sums.FREEZER_ON_GENERATOR; a whole-turn sweep, 2026-12-03)
    ("generator_runtime", re.compile(r"^\s*(?:hey mia,? )?(?:how long (?:can|should|do|will) (?:i|we) (?:need to )?run (?:the |my )?"
                                     r"(?:freezer|fridge|refrigerator)s? on (?:the |my |a )?generator|how (?:long|often) (?:should|"
                                     r"do) (?:i|we) run (?:the |my )?generator (?:for|to keep) (?:the |my )?(?:freezer|fridge|"
                                     r"refrigerator|food)(?: cold| frozen)?|how long will (?:the |my |a )?generator run (?:the |my "
                                     r")?(?:freezer|fridge|refrigerator)|how long (?:will|does|can|would) (?:a|one|my|the) (?:full )?"
                                     r"tank(?: of (?:gas|fuel|gasoline))? (?:run|last|power) (?:my|the|a|our) generator|how long (?:will|"
                                     r"does|can) (?:my|the|a|our) generator run on (?:a|one|its|a full) tank(?: of (?:gas|fuel))?)"
                                     r"\s*[?.!]*\s*$", re.I), True),
    ("generator_runtime", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                     # the fuel first (a whole-turn sweep, 2026-12-03: it went to the model)
                                     r"how long (?:does|will|would|can) (?:a|one|\d+(?:\.\d+)?|two|three|five) (?:gallons?|gal|"
                                     r"lbs?|pounds?) of (?:gas|gasoline|propane|fuel|diesel) (?:run|last|power) (?:a|my|the|"
                                     r"our) (?:\d[\d,]* ?-?(?:watts?|w) )?(?:inverter |portable )?generator|"
                                     # its fuel an hour and its cost (a sweep, 2026-12-02: these went to the model)
                                     r"how much (?:does|would|will) (?:it|a|my) (?:cost to run|cost running) (?:a |my |the |"
                                     r"our )?(?:\d[\d,]* ?-?(?:watts?|w) )?(?:inverter |portable )?generator(?: (?:an|a|per) "
                                     r"(?:hour|day))?|how much (?:does|would) (?:a|my|the|our) "
                                     r"(?:\d[\d,]* ?-?(?:watts?|w) )?(?:inverter |portable )?generator cost to run(?: (?:an|a|"
                                     r"per) (?:hour|day))?|how much (?:gas|gasoline|fuel|propane) (?:does|will|would) "
                                     r"(?:a|my|the|our) (?:\d[\d,]* ?-?(?:watts?|w) )?(?:inverter |portable )?generator "
                                     r"(?:use|burn)(?: (?:an|a|per) (?:hour|day))?|how long (?:will|would|does|can|could) (?:my|the|our|a) "
                                     # "a 2000 watt generator ... on a gallon" (a sweep, 2026-12-02: it went to the model)
                                     r"(?:\d[\d,]* ?-?(?:watts?|w) )?(?:inverter |portable )?generator run(?: (?:on|with|for) "
                                     r"[^?]{2,40}?)?|how (?:do|should|can) (?:i|we) store "
                                     r"(?:gas|gasoline|diesel|fuel|propane)(?: long[- ]term| for (?:a long time|years|"
                                     r"emergencies))?|how much (?:gas|gasoline|fuel|diesel|propane) should (?:i|we) (?:keep|have|"
                                     r"store)(?: on hand)?(?: (?:around|for (?:emergencies|the generator|an outage)))?|how long "
                                     r"(?:will|would|does|can) (?:my|the|our|a) (?:propane|dual[- ]fuel|gas|diesel) generator run(?: "
                                     r"(?:on|with|for) [^?]{2,40}?)?|how long (?:does|do|will|can) (?:stored "
                                     r"|my |the )?(?:gas|gasoline|diesel|fuel|petrol)(?: in (?:a|the) (?:can|tank))? "
                                     r"(?:last|keep|stay good|go bad)(?: in storage| in (?:a|the) can| stored)?)"
                                     r"\s*[?.!]*\s*$", re.I), True),
    ("water_to_store", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:drinking )?water (?:does|do) (?:a|my|our|the) "
                                  r"(?:family|household|person|people)(?: of \d+)? need (?:a|per|each|every) day|"
                                  # a person said last (a whole-turn sweep, 2026-12-03: it went to the model)
                                  r"how much (?:drinking )?water (?:do|does|should) (?:i|we|you) (?:need|store|keep) "
                                  r"(?:per|a|for each|for every|for one) person(?: (?:a|per) day)?)\s*[?.!]*\s*$", re.I),
     True),
    ("cords_a_winter", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                  # a sweep, 2026-12-02: it went to the model
                                  r"how many cords(?: of (?:fire ?)?wood)? (?:does|will) (?:a|the) winter take|"
                                  r"how much (?:fire)?wood (?:does|will) (?:a|my|the) wood ?stove burn"
                                  r"(?: (?:a|in a|per) (?:winter|year))?|how many cords (?:of (?:fire)?wood )?(?:does it "
                                  r"take|do (?:i|we) need|will (?:i|we) (?:need|burn)) to heat (?:a|my|our|the) "
                                  r"(?:house|home)(?: (?:for )?(?:a|the) winter)?|how (?:much (?:fire)?wood|many cords(?: of (?:fire)?wood)?) "
                                  r"(?:do|will|would) (?:i|we) need (?:for|to get through) (?:the |a )?winter|how many cords(?: of "
                                  r"(?:fire ?)?wood)? (?:for|to get through) (?:the |a )?winter|"
                                  # a house's size, and a cord's weeks (a sweep, 2026-12-01: both went to the model)
                                  r"how (?:much (?:fire ?)?wood|many cords(?: of (?:fire ?)?wood)?) (?:(?:do|would|will) "
                                  r"(?:i|we) need |does it take |would it take |will it take )?to heat (?:a|an|my|our|the) "
                                  r"(?:\d[\d,]* ?(?:sq\.? ?ft\.?|square[- ]f(?:oo|ee)t|sqft) )?(?:house|home|cabin)"
                                  r"(?: (?:for |through )?(?:a|the) winter)?|how long (?:does|will|would) (?:a|one|\d+"
                                  r"(?:\.\d+)?) (?:full |face )?cords? (?:of (?:fire ?)?wood )?last(?: me| us)?(?: in (?:a|"
                                  r"the|my) (?:wood ?stove|winter))?)\s*[?.!]*\s*$", re.I), True),
    ("propane_tank", re.compile(r"^\s*(?:hey mia,? )?how long (?:will|does|would) (?:a|my|our|the) (?:full )?(?:\d+ ?(?:gallon|"
                                r"gal|lb|pound) )?(?:propane tank|tank of propane|propane)(?: of propane)? last"
                                r"\s*[?.!]*\s*$", re.I), True),
    ("winter_eggs", re.compile(r"^\s*(?:hey mia,? )?(?:how many eggs (?:will|would|do|should) (?:my|our|the|\d+) (?:hens|"
                               r"chickens) (?:lay|give)(?: (?:me|us))? (?:this |in (?:the )?)?winter|how (?:do|can|could) "
                               r"(?:i|we) (?:get|keep) (?:more )?(?:eggs|(?:my|the|our) (?:hens|chickens) laying)(?: (?:in|"
                               r"through|over) (?:the )?winter| this winter)|how much "
                               r"light do (?:my |the |our )?(?:hens|chickens|layers) need(?: in (?:the )?winter)?)"
                               r"\s*[?.!]*\s*$", re.I), True),
    ("pig_cost", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:does it|would it|will it) cost to raise (?:a|one|two) (?:pig|hog|"
                            r"feeder pig)s?|how much (?:does|do) (?:a pig|pigs|hogs) cost to raise|what does (?:it|a "
                            r"pig) cost to raise(?: a pig)?|is (?:raising (?:a pig|pigs) worth it|it worth (?:it )?(?:to )?"
                            r"rais(?:e|ing) (?:a|my own) pig))(?: (?:if|when) feed is \$\s?\d+(?:\.\d+)? (?:a|per) "
                            r"(?:lb|pound))?\s*[?.!]*\s*$", re.I), True),
    ("well_cost", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:does|would|will) (?:a|it) (?:\d+ ?(?:ft|foot|feet) )?(?:new )?well "
                             r"cost(?: to drill)?|how much (?:does|would|will) it cost to (?:drill|put in) a (?:\d+ ?(?:ft|"
                             r"foot|feet) )?well|what does (?:a|it) (?:cost to drill a )?well cost|"
                             # a buried water line's depth (a sweep, 2026-12-01: it went to the model)
                             r"how deep (?:should|do|does|must|to|can) (?:i |we |you )?(?:bury|put|lay|run|trench) (?:a |the "
                             r"|my |our )?(?:water ?(?:line|pipe)|well (?:line|pipe)|(?:pex|poly|plastic) (?:water )?(?:line|"
                             r"pipe))(?: to (?:the |my |our )?(?:barn|coop|house|shop|garden|hydrant))?|how deep (?:does|"
                             r"should|do|must) (?:a |the |my |our )?(?:water ?(?:line|pipe)|well (?:line|pipe))s? (?:need to "
                             r"|have to )?(?:be|go)(?: buried)?)\s*[?.!]*\s*$", re.I),
     True),
    ("chickens_an_acre", re.compile(r"^\s*(?:hey mia,? )?how many chickens (?:(?:can|could|should) (?:i|we|you) (?:keep|raise|"
                                    r"have|run) )?(?:on|per) (?:(?:an?|one|1) )?acre\s*[?.!]*\s*$", re.I), False),
    # the seventh live sweep (2026-12-01): customers "The business I don't have...", taxes "check with a professional",
    # the freezer's running cost "I don't have anything about a freezer", the garden's water in no gallons
    ("customers_this_month", re.compile(r"^\s*(?:hey mia,? )?how many (?:new )?(?:customers|orders|buyers) (?:did|have|do) "
                                        r"(?:i|we) (?:had|have|get|got|gotten)(?: this month| so far this month)?"
                                        r"\s*[?.!]*\s*$", re.I), False),
    ("tax_set_aside", re.compile(r"^\s*(?:hey mia,? )?how much (?:do|will|would|should) (?:i|we) (?:owe|pay) (?:in|for) "
                                 r"(?:taxes|tax)(?: on (?:my|the) (?:business|shop|side business|profit))?(?: (?:this|"
                                 r"next|for the) (?:quarter|year))?\s*[?.!]*\s*$", re.I), False),
    # only for one of his loads (the gate in _own_tool_for): never the car, the business or an ad
    ("load_cost", re.compile(r"^\s*(?:hey mia,? )?(?:(?:how much|what) (?:does|do|will) it cost to run (?:my|the|our|a|an) "
                             r"[a-z ]{2,30}|what does (?:my|the|our|a) [a-z ]{2,30} cost to run|how much (?:does|do) (?:my|"
                             r"the|our|a) [a-z ]{2,30} cost to run|how many (?:watts|amps|kwh|kilowatt hours) (?:does|"
                             r"do|will) (?:my|the|our|a|an) [a-z ]{2,30} (?:use|draw|pull|take|need)|how much (?:power|"
                             r"electricity) (?:does|do|will) (?:my|the|our|a|an) [a-z ]{2,30} (?:use|draw|pull|take))"
                             r"(?: (?:a|per|each) (?:month|year|day))?\s*[?.!]*\s*$", re.I), True),
    # (a sweep, 2026-12-01: "how many watts does my well pump use?" went to the model; the load's answer has its watts)
    ("garden_water", re.compile(r"^\s*(?:hey mia,? )?(?:how much water|how many gallons(?: of water)?) (?:does|do|will) "
                                r"(?:my|the|our|a) (?:\d+(?:\.\d+)? ?(?:ft |feet )?(?:by|x) ?\d+(?:\.\d+)? ?(?:ft |feet )?)?"
                                r"(?:garden|beds|vegetable garden|raised beds) need(?: a week| each week| a day)?"
                                r"\s*[?.!]*\s*$|^\s*(?:hey mia,? )?(?:how much should (?:i|we) water (?:my|the|our) garden|"
                                # a sweep, 2026-12-02: these went to the model
                                r"how many gallons(?: of water)? (?:to water|for|do (?:i|we) need (?:for|to water)) (?:a|my|"
                                r"the|our) (?:\d+(?:\.\d+)? ?(?:ft |feet )?(?:by|x) ?\d+(?:\.\d+)? ?(?:ft |feet |foot )?)?"
                                r"(?:garden|beds|vegetable garden|raised beds)(?: a week| each week| a day)?|how much (?:rain|"
                                r"water) (?:does|do) (?:my|the|our|a) (?:garden|vegetable garden|beds) need (?:a|each|per) week|"
                                r"how long (?:should|do) (?:i|we) (?:run|leave) (?:the |a |my )?sprinkler(?: on)?(?: for "
                                r"(?:an|one|1) inch(?: of water)?)?|how long (?:to|does it take to) (?:run|water with) (?:the |"
                                r"a |my )?sprinkler (?:for|to (?:get|put down)) (?:an|one|1) inch(?: of water)?)"
                                r"\s*[?.!]*\s*$", re.I), True),
    ("business_miles", re.compile(r"^\s*(?:hey mia,? )?how many (?:business )?miles (?:did|have) (?:i|we) (?:driven|drive|"
                                  r"drove|logged|put on)(?: for (?:the |my )?(?:business|shop))?(?: this year| last year| "
                                  r"in 20\d\d| so far)?\s*[?.!]*\s*$|^\s*(?:hey mia,? )?(?:what are|how many are) my "
                                  r"business miles(?: this year| last year| in 20\d\d)?\s*[?.!]*\s*$", re.I), True),
    ("whats_in_the_freezer", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:meat|food|venison|beef|pork|chicken) (?:do|have) "
                                        r"(?:i|we) (?:have|got) (?:left )?in (?:the|my|our) (?:chest |deep )?freezer|"
                                        # sweep 165: "how much meat is in the freezer?" went to the model
                                        r"how much (?:meat|food|venison|beef|pork|chicken) (?:is|(?:do|have) we got) (?:there )?"
                                        r"(?:left )?in (?:the|my|our) (?:chest |deep )?freezer|what(?:'s| "
                                        r"is) in (?:the|my|our) (?:chest |deep )?freezer)\s*[?.!]*\s*$", re.I), True),
    # the tenth live sweep (2026-12-01): "where am I losing money?" got an overdue bill, "my biggest waste of money" a
    # guess at his materials, "what should I stop doing?" "you can't say for sure"
    ("money_leaks", re.compile(r"^\s*(?:hey mia,? )?(?:where am i (?:losing|wasting|leaking) money|what(?:'s| is| are) my "
                               r"(?:biggest )?(?:waste of money|money leaks?)|what (?:am i|are we) wasting money on)"
                               r"\s*[?.!]*\s*$", re.I), False),
    # "how close am I to being debt free?" in code (the thirteenth sweep: the model called the months saved the months left)
    ("debt_free", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:close|far) am i (?:to|from) (?:being )?debt[- ]free|when (?:will|can) "
                             r"(?:i|we) be debt[- ]free|how long (?:until|till|before) (?:i'?m|we'?re|i am|we are) "
                             r"debt[- ]free|how long will it take (?:me |us )?to pay off (?:my|our|all (?:my|our)) "
                             r"debts?|"
                             # one debt (a whole-turn sweep, 2026-12-03: it went to the model): the tool says that one
                             r"when(?: will| is|'s) (?:my|our|the) [a-z][a-z' ]{1,30}? (?:be )?paid off|how long (?:until|"
                             r"till|before) (?:my|our|the) [a-z][a-z' ]{1,30}? (?:is |gets )?paid off|how long (?:will it "
                             r"take )?to pay off (?:my|our|the) [a-z][a-z' ]{1,30}?|when (?:do|will) "
                             r"(?:i|we) (?:have|get) (?:my|our|the) [a-z][a-z' ]{1,30}? paid off)\s*[?.!]*\s*$", re.I), True),
    # the sixteenth live sweep (2026-12-01): his upkeep, his week and his tomorrow, in code
    ("maintenance_last_done", re.compile(r"^\s*(?:hey mia,? )?(?:when (?:did|have) (?:i|we) last (?:change|changed|do|did|replace|"
                                         r"replaced|service|serviced|clean|cleaned|check|checked|rotate|rotated|"
                                         r"sharpen|sharpened|flush|flushed) .{3,40}|when was (?:the|my|our) .{3,40} "
                                         r"last (?:done|changed|replaced|serviced|cleaned|checked))\s*[?.!]*\s*$",
                                         re.I), True),
    # what's left in his tank, from his own readings (a sweep, 2026-12-01: "how much propane do I have left?" went to
    # the model); how long a tank lasts is propane_tank's
    ("get_energy", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:propane|lp|heating oil|fuel oil) (?:do (?:i|we) have(?: "
                              r"left)?|is (?:left|in the tank)|(?:have|has) (?:i|we) got(?: left)?)|what(?:'s| is) (?:the|my|"
                              r"our) (?:propane|lp|heating oil) (?:level|tank (?:at|level|reading)|at|reading)|how full is "
                              r"(?:the|my|our) (?:propane|lp|heating oil|fuel oil) tank)\s*[?.!]*\s*$", re.I), True),
    ("maintenance_due", re.compile(r"^\s*(?:hey mia,? )?what (?:needs|still needs) (?:fixing|fixed|repair(?:ing)?|"
                                   r"to be fixed|work)(?: (?:around here|around the (?:place|house|homestead|farm)|on the "
                                   r"(?:place|homestead|farm)))?\s*[?.!]*\s*$|"
                                   r"^\s*(?:hey mia,? )?what (?:maintenance|upkeep|maintenance work) is (?:due|coming up|"
                                   r"overdue)(?: (?:this|next) (?:week|month))?\s*[?.!]*\s*$|^\s*(?:hey mia,? )?(?:is "
                                   r"any|what) maintenance (?:due|overdue)\s*[?.!]*\s*$", re.I), False),
    # the seventeenth live sweep (2026-12-01): his weight goal, his calories and his weight's trend, in code
    ("set_weight_goal", re.compile(r"^\s*(?:hey mia,? )?(?:(?:i|we) (?:want|need|would like|'d like|wanna|hope|plan|"
                                   r"am trying|'m trying|am going|'m going|gotta|have) to |i'?m (?:trying|going|aiming) to |i'd (?:like|love) to "
                                   r"|my goal is to |help me |i should )(?:(?:lose|drop|shed|gain|put on|get down to|weigh) (?:about |around |"
                                   r"another )?\d{1,3}(?:\.\d)? ?(?:lbs?|pounds?|kgs?|kilos?|kilograms?)?|(?:get (?:up )?"
                                   r"to|be|reach|hit) (?:about |around )?\d{2,3}(?:\.\d)? ?(?:lbs?|pounds?|kgs?|kilos?|"
                                   r"kilograms?))(?: (?:by|before) [\w ]{2,25})?\s*[.!]?\s*$|"
                                   r"^\s*(?:hey mia,? )?(?:(?:my (?:goal|target) weight is|my weight goal is|set my (?:goal|"
                                   r"target) weight (?:to|at)) \d{2,3}(?:\.\d)? ?(?:lbs?|pounds?|kgs?|kilos?)?|my goal is "
                                   r"(?:to weigh )?\d{2,3}(?:\.\d)? ?(?:lbs?|pounds?|kgs?|kilos?))\s*[.!]?\s*$", re.I), True),
    ("set_fitness_target", re.compile(r"^\s*(?:hey mia,? )?(?:set|change|make|put) my (?:daily )?(?:calorie|calories|kcal|"
                                      r"protein)(?: (?:target|goal|limit))? (?:(?:to|at) )?(?:about )?\d[\d,]{1,5} ?(?:calories|"
                                      r"kcal|cals?|g|grams?)?(?: (?:a|per) day)?\s*[.!]?\s*$|^\s*(?:hey mia,? )?my (?:daily "
                                      r")?(?:calorie|protein) (?:target|goal) is \d[\d,]{1,5} ?(?:calories|kcal|g|grams?)?"
                                      r"(?: (?:a|per) day)?\s*[.!]?\s*$", re.I), True),
    # protein from his plan or his weight (a sweep, 2026-12-01: it went to the model)
    ("protein_to_eat", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:much|many grams of) protein (?:should|do|can) (?:i|we) "
                                  r"(?:eat|have|need|get|be eating)(?: (?:a|per|each) day)?(?: to (?:build|gain|keep) "
                                  r"muscle| to lose (?:weight|fat))?|what(?:'s| is) my protein (?:target|goal)|am i "
                                  r"(?:eating|getting) enough protein)\s*[?.!]*\s*$", re.I), False),
    ("calories_to_eat", re.compile(r"^\s*(?:hey mia,? )?(?:how many calories (?:(?:should|can) (?:i|we) (?:eat|have|need|"
                                   r"be eating|get)|do (?:i|we) need|do i eat)(?: (?:a|per) day| each day)?(?: to (?:lose|drop|cut|gain) "
                                   r"(?:weight|fat|\d{1,3} ?(?:lbs?|pounds?|kgs?)))?|what should my calories be|"
                                   r"what(?:'s| is) my calorie (?:target|goal|limit)|how many calories (?:a|per) day "
                                   r"should i (?:eat|have))\s*[?.!]*\s*$", re.I), False),
    # his habits and routines' streaks (a whole-turn sweep, 2026-12-03: it went to the model)
    ("list_household_routines", re.compile(r"^\s*(?:hey mia,? )?(?:how am i doing (?:on|with) (?:my )?(?:habits|routines|streaks)|"
                                           r"how are my (?:habits|routines|streaks)(?: going| doing)?|what are my "
                                           r"(?:habits|routines|streaks)|(?:show me |check )?my (?:habit|routine)s? "
                                           r"(?:streaks?|progress))\s*[?.!]*\s*$", re.I), False),
    # his weight said back (a whole-turn sweep, 2026-12-03: it went to the model)
    ("weight_trend", re.compile(r"^\s*(?:hey mia,? )?(?:how much do i weigh(?: now)?|what(?:'s| is| was) my (?:last |latest "
                                r"|current )?weight|what did i weigh(?: last)?)\s*[?.!]*\s*$", re.I), False),
    ("weight_trend", re.compile(r"^\s*(?:hey mia,? )?(?:how(?:'s| is) my weight (?:going|doing|trending|looking)|am i "
                                r"(?:losing|gaining) (?:any )?weight|how much (?:weight )?have i (?:lost|gained)(?: so "
                                r"far)?|what(?:'s| is) my weight(?: trend| doing| at)?|what do i weigh(?: now)?|how am i "
                                r"doing on my (?:weight|goal weight)(?: goal)?)\s*[?.!]*\s*$", re.I), False),
    # what he ate, said (logged by name; calories only as said or from his recipe), and his day of food
    ("log_meal_eaten", re.compile(r"^\s*(?:hey mia,? )?(?:(?:i |we )?(?:just )?(?:had|ate|have had|'ve had) [^?]{2,60}? for "
                                  r"(?:breakfast|lunch|dinner|supper|a snack|snack)|for (?:breakfast|lunch|dinner|supper)"
                                  r",? (?:i |we )?(?:just )?(?:had|ate) [^?]{2,60}?)(?:[,;]?\s*(?:that'?s |it was |was )?"
                                  r"(?:about |around |maybe |roughly |like )?\d{2,4}\s*(?:calories|kcal|cals))?(?:[,;]?\s*"
                                  r"(?:and\s*)?(?:about |around )?\d{1,3}\s*(?:g|grams)\s*(?:of\s*)?protein)?\s*[.!]?\s*$",
                                  re.I), True),
    ("food_today", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:have|did) i (?:eaten|eat|had|have)(?: (?:today|so far|so far "
                              r"today|yesterday))?|how many calories (?:have|did) i (?:had|have|eaten|eat)(?: (?:today|so "
                              r"far|so far today|yesterday))?|how much protein (?:have|did) i (?:had|have|eaten|eat|got|"
                              r"get)(?: (?:today|so far|so far today|yesterday))?)\s*[?.!]*\s*$", re.I), True),
    # when to cut hay, by the forecast's dry days in the haying months (a sweep, 2026-12-01: the model had it)
    ("hay_cut", re.compile(r"^\s*(?:hey mia,? )?(?:when (?:should|do|can|is (?:a )?good (?:time|day) to) (?:(?:i|we) )?(?:cut|"
                           r"mow|make|bale|put up) (?:my |our |the )?hay|is (?:it|this week|now) (?:a )?good (?:time|"
                           r"week|day) to (?:cut|mow|make|bale) (?:my |our |the )?hay|when(?:'s| is) (?:my |the |a )?(?:good )?"
                           r"(?:hay|haying) (?:window|weather|time))(?: this (?:week|year|summer))?\s*[?.!]*\s*$", re.I),
     False),
    # what to do with extra eggs, and the egg business's sums (a sweep, 2026-12-01: the "next dollar" plan and the model)
    ("extra_eggs", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:should|can|do) (?:i|we) do with (?:all (?:of )?)?(?:my |our |the |"
                              r"these )?(?:extra|surplus|spare|excess) eggs|what (?:should|can|do) (?:i|we) do with all "
                              r"(?:my |our |the |these )?eggs|(?:i|we) have (?:too many|so many|a lot of|way too many|tons "
                              r"of) eggs(?:,? what (?:should|can|do) (?:i|we) do(?: with them)?)?|how (?:do|can|should) "
                              r"(?:i|we) (?:use up|store|preserve|keep) (?:all )?(?:my |our |the )?(?:extra|surplus|spare|"
                              r"excess) eggs(?: long[- ]term| for winter)?|how (?:do|can|should) (?:i|we) (?:use up|preserve) "
                              r"(?:all )?(?:my |our |the )?eggs(?: long[- ]term| for winter)?)\s*[?.!]*\s*$", re.I), False),
    ("hens_for_profit", re.compile(r"^\s*(?:hey mia,? )?(?:how many (?:chickens|hens|layers|laying hens) (?:do|would|should) "
                                   r"(?:i|we) need to (?:make|earn) (?:money|a profit|\$?\s?[\d,]+(?: dollars)? (?:a|per) "
                                   r"(?:month|year|week))(?: (?:selling|from|with) eggs)?(?: at \$?\s?\d+(?:\.\d+)? (?:a|per) "
                                   r"dozen)?|how many (?:chickens|hens|layers) (?:do|would) (?:i|we) need to sell eggs (?:for "
                                   r"(?:a )?profit|to make money)|(?:can|could) (?:i|we) make (?:money|a living|a profit) "
                                   r"(?:selling|with|from) eggs|is (?:selling eggs|an egg business) (?:profitable|worth it)|"
                                   r"how much (?:money )?(?:can|could|does|do) (?:a|one|each) (?:hen|chicken|laying hen) "
                                   r"(?:make|earn|bring in)(?: (?:a|per) year)?)\s*[?.!]*\s*$", re.I), True),
    # the eighteenth live sweep (2026-12-01): starting to sell his eggs (it was "add eggs to the grocery list?"), and
    # the hens a number of eggs takes, which only the model could reach
    ("start_selling_eggs", re.compile(r"^\s*(?:hey mia,? )?(?:(?:i|we) (?:want|would like|'d like|wanna|plan|am going|'m "
                                      r"going|need|ought|should) to (?:start )?sell(?:ing)? (?:my |our |the |some |farm "
                                      r"|fresh )?eggs|i'?m (?:thinking (?:about|of)|planning on|going to start) "
                                      r"sell(?:ing)? (?:my |our |the |some )?eggs|how (?:do|would|can|should) (?:i|we) "
                                      r"(?:start |go about )?sell(?:ing)? (?:my |our |the |some |farm )?eggs|should (?:i|we) "
                                      r"(?:start )?sell(?:ing)? (?:my |our |the |some )?eggs|help me (?:start )?sell(?:ing)? "
                                      r"(?:my |our )?eggs)(?: (?:to (?:neighbou?rs|people|friends)|locally|from home|"
                                      r"at (?:the|a) (?:farm stand|market)))?\s*[?.!]*\s*$", re.I), False),
    ("hens_for_eggs", re.compile(r"^(?!.*\bhatch)\s*(?:hey mia,? )?how many (?:laying )?(?:hens|chickens|layers|birds) (?:do|would|will|"
                                 r"should|could) (?:i|we) need (?:to (?:get|have|sell|produce|make|lay|keep up with) |for |"
                                 r"if (?:i|we) want )?(?:about |around )?(?:\d+(?:\.\d+)?|a|one|two|three|half a) "
                                 r"(?:dozen|eggs)[\w ]{0,30}\s*[?.!]*\s*$|^\s*(?:hey mia,? )?how many (?:laying )?(?:hens|"
                                 r"chickens|layers) (?:for|to get|to sell) (?:about |around )?(?:\d+(?:\.\d+)?|a|one|two|"
                                 r"three|half a) (?:dozen|eggs)[\w ]{0,30}\s*[?.!]*\s*$", re.I), True),
    # everything he took in, household income and the shop (the business plan had said only the business's $0.00);
    # never "what did I make this month?", which may be what he built or cooked (tests/test_code_routes_corpus.py)
    ("money_made", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:money )?(?:did|have) (?:i|we) (?:make|made|earn|earned|"
                              r"bring in|brought in|take in|taken in)|what did (?:i|we) (?:earn|bring in|take in)|how "
                              r"much (?:money )?(?:came|has come) in|"
                              # the thing as the subject (a sweep, 2026-12-01): "how much did the eggs make this year?"
                              r"how much (?:money )?(?:did|have|has) (?:my|the|our) (?!(?:job|work|paycheck|truck|car|"
                              r"house|stocks?|investments?|savings|account|401k|ira|homestead|farm|place)\b)[a-z][a-z' -]"
                              r"{1,30}? (?:make|made|"
                              r"bring in|brought in|earn|earned|take in|taken in)(?: (?:me|us))?)(?: (?:selling|from selling|from|on|off) (?!(?:(?:my|"
                              r"the|our) )?(?:it|that|side|job|work|paycheck|salary|wages|average|total|top|of|hour|"
                              r"month|year|week)\b)(?:my |the |our )?[a-z][a-z' -]{1,30}?)?"
                              r"(?: (?:this|last) (?:month|week|year)| (?:so far )?this "
                              r"(?:month|week|year)| in (?:january|february|march|april|may|june|july|august|september|"
                              r"october|november|december)| today| so far)?\s*[?.!]*\s*$", re.I), True),
    # raising pigs: the feed, the weeks to butcher weight and the cost (the nineteenth sweep: the model had cited the
    # "USDA canning guide" for pig feed)
    ("pig_plan", re.compile(r"^\s*(?:hey mia,? )?(?:(?:i'?m|i am|we'?re|we are) (?:going|planning|thinking about|about) "
                            r"(?:to )?(?:rais(?:e|ing)|get(?:ting)?) (?:some |a couple of |a few |\d+ |two |three )?(?:feeder )?"
                            r"(?:pigs|hogs)|(?:i|we)(?: (?:want|would like|plan)|'d like|'d love) to (?:raise|get) (?:some |a couple of |"
                            r"a few |\d+ |two |three )?(?:feeder )?(?:pigs|hogs)|how much (?:feed )?(?:will|does|do|would) "
                            r"(?:a|one|two|three|four|\d+|my|the|our) (?:feeder )?(?:pigs?|hogs?) (?:eat|need)(?: in all| to (?:get to |reach |grow to )?"
                            r"(?:butcher|slaughter|market)(?: weight)?)?|how long "
                            r"(?:until|till|before|does it take for) (?:the |my |our )?(?:pigs?|hogs?) (?:are |is |to be )?"
                            r"(?:ready|butcher weight)|when (?:are|will) (?:the |my |our )?(?:pigs|hogs) (?:be )?ready(?: to "
                            r"butcher)?)\s*[?.!]*\s*$", re.I), True),
    # making maple syrup (the nineteenth sweep: the model had given an empty answer)
    ("maple_syrup", re.compile(r"^(?!.*\b(?:apple|cider|juice|fruit|nut|walnut|pecan)\b)\s*(?:hey mia,? )?(?:(?:i|we)(?: (?:want|would like|plan|am going|are going)|'d like|'d love|'m going|"
                               r"'re going) to (?:make|start making|try making) (?:some |our own |my own )?maple syrup(?: this "
                               r"(?:year|spring|winter))?(?: (?:from|with) (?:our|my|the) (?:own )?(?:maple )?trees)?|how (?:do|can|would) (?:i|we) make (?:my own |our own )?maple syrup|"
                               r"how long (?:does it take )?(?:to )?boil (?:down )?(?:the )?(?:maple )?sap|how long (?:does|do|will) "
                               r"(?:maple )?sap take to boil(?: down)?|"
                               r"how many (?:maple )?(?:trees|taps) (?:do|would|will) (?:i|we) need (?:for|to make) (?:a|one|"
                               r"two|three|half a|\d+(?:\.\d+)?) (?:gallons?|quarts?|pints?)(?: of (?:maple )?syrup)?|when "
                               r"(?:do|should|can) (?:i|we) tap (?:my |our |the )?(?:maple )?trees|how many gallons of "
                               r"sap (?:for|to make|does it take (?:for|to make)|do (?:i|we) need for) (?:a|one|\d+) "
                               r"(?:gallons?|quarts?)(?: of (?:maple )?syrup)?|how much sap (?:do|does|"
                               r"would) (?:i|we|it) (?:need|take) (?:for|to make) (?:a|one|\d+) (?:gallons?|quarts?)(?: of "
                               r"syrup)?|"
                               # a sweep, 2026-12-02 (the second): these went to the model
                               r"how many gallons of (?:maple )?sap (?:make|makes|does it take to make|for) (?:a|one) "
                               r"gallon of (?:maple )?syrup|how many (?:maple )?trees (?:do|would|should) (?:i|we) "
                               r"(?:need to )?tap|"
                               # a sweep, 2026-12-02: these went to the model
                               r"how much sap (?:to make|for|makes) (?:a|one|\d+) (?:gallons?|quarts?)(?: of (?:maple )?syrup)?|"
                               r"how many taps (?:per|on|in|for|can (?:i|we) put (?:in|on)) [^?]{0,25}?\btrees?\b[^?]{0,25}?)"
                               r"\s*[?.!]*\s*$", re.I), True),
    # a side business from what he has (the twentieth sweep: the business plan had asked what his skills were)
    # (with no money said, "what side business could I start?" is core/side_hustle's, which this builds on)
    ("side_business_start", re.compile(r"^\s*(?:hey mia,? )?(?:(?:i(?:'ve| have)?|we(?:'ve| have)?) (?:got )?(?:about |around )?"
                                       r"(?:\$\s?\d[\d,]*(?:\.\d+)?k?(?: dollars| bucks)?|\d[\d,]*(?:\.\d+)?k?(?: "
                                       r"dollars| bucks)) to (?:start|put into|spend on) (?:a |an )?(?:side (?:business|"
                                       r"hustle|gig)|small business|business)(?:,? what should (?:i|we) (?:do|start))?|"
                                       r"what (?:side )?(?:business|hustle) (?:can|could|should) (?:i|we) start with "
                                       r"\$\s?\d[\d,]*(?:\.\d+)?k?|how (?:can|do|could|should) (?:i|we) start a side "
                                       r"(?:business|hustle) with \$\s?\d[\d,]*(?:\.\d+)?k?)\s*[?.!]*\s*$", re.I), True),
    # his week fitted to his free hours (the twenty-first sweep: "I only have 10 hours free" had the model looking for a
    # recipe called breakfast)
    # only free time said as free: "only", "just", "free", "to spare" or "this week" (never "I have 40 hours a week",
    # his work; the review)
    ("week_fit", re.compile(r"^\s*(?:hey mia,? )?(?:(?:but |ok,? |well,? )?(?:i|we)(?:'ve| have)? (?:(?:only|just) (?:have |"
                            r"got )?(?:about )?(?:\d+(?:\.\d+)?|a couple of|a few|one|two|three|four|five|six|seven|eight|"
                            r"nine|ten|twelve|fifteen|twenty) (?:free )?(?:hours?|hrs?)(?: free| to spare| to work with)?(?: "
                            r"this week| this weekend)?|(?:have |got )?(?:about )?(?:\d+(?:\.\d+)?|a couple of|a few|one|two|"
                            r"three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty) (?:(?:free )(?:hours?|hrs?)"
                            r"(?: this week| this weekend)?|(?:hours?|hrs?) (?:free|to spare|to work with)(?: this week| this "
                            r"weekend)?|(?:hours?|hrs?) (?:this week|this weekend)))|(?:plan|fit) my week "
                            r"(?:in|into|around|with) (?:\d+(?:\.\d+)?|a few) (?:hours?|hrs?)|what can (?:i|we) "
                            r"(?:get done|do|finish) (?:in|with) (?:\d+(?:\.\d+)?|a few|a couple of) (?:hours?|hrs?)"
                            r"(?: (?:this|next) week)?)\s*[?.!]*\s*$", re.I), True),
    # livestock's land, water and a steer, in code (a stubbed sweep, 2026-12-01: each went to the model)
    ("livestock_land", re.compile(
        rf"^\s*(?:hey mia,? )?(?:how (?:many acres|much (?:land|pasture)) (?:do|does|would|will) (?:i|we|it take|{_HERD})"
        rf"(?: need)?(?: (?:for|to (?:keep|raise|run|graze)) {_HERD})?(?: need)?|how (?:many acres|much (?:land|pasture)) "
        rf"(?:for|per) {_HERD}|how many {_BEASTS} (?:(?:can|could|should|will) (?:i|we) (?:keep|raise|run|have|put|graze) )?"
        rf"(?:on|per) {_LAND}|(?:can|could) (?:i|we) (?:keep|raise|run|put|graze) {_HERD} on {_LAND})\s*[?.!]*\s*$",
        re.I), True),
    ("livestock_water", re.compile(
        rf"^\s*(?:hey mia,? )?how (?:much|many gallons of) water (?:does|do|will|would) (?:{_HERD}|(?:{_COUNTED} )?"
        rf"rabbits?) (?:drink|need|use)(?: (?:a|per|each|in a) (?:day|week|month))?(?: in (?:the )?(?:summer|winter))?"
        rf"\s*[?.!]*\s*$", re.I), True),
    ("steer_cost", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:does it|would it|will it) cost to raise (?:a|one|two|three|"
                              r"\d+) (?:steers?|beef (?:steers?|cows?)|calf|calves|cows? for beef)|how much (?:does|do) (?:a steer|"
                              r"steers|beef cattle) cost to raise|is (?:raising a steer|it worth (?:it )?(?:to )?rais(?:e|ing) "
                              r"(?:a|my own) (?:steer|beef))(?: worth it)?|"
                              # a dairy goat's or a family cow's year (a sweep, 2026-12-01: it went to the model)
                              r"how much (?:does|do|would|will) (?:a |an |one |two |\d+ )?(?:dairy goats?|milk(?:ing)? "
                              r"goats?|goats? for milk|family cows?|milk cows?|dairy cows?|jerseys?) cost(?: (?:me|us))? "
                              r"(?:to keep|to feed|a year|a month|per year|each year)|how much (?:does|would|will) it cost "
                              r"(?:me |us )?to keep (?:a |an |one |two |\d+ )?(?:dairy goats?|milk(?:ing)? goats?|family "
                              r"cows?|milk cows?|dairy cows?|jerseys?)(?: (?:a|per) (?:year|month))?)\s*[?.!]*\s*$", re.I), True),
    # planting depth, honey ready, canned food's life (a stubbed sweep, 2026-12-01: each went to the model)
    ("planting_depth", re.compile(r"^(?!.*\b(?:stakes?|cages?|bins?|posts?|trellis|fence|beds?|box(?:es)?|towers?|poles?|"
                                  r"hoops?|tunnels?|tubs?|pots?)\b)\s*(?:hey mia,? )?(?:how deep (?:should|do|can|would|to) "
                                  r"(?:i |we )?(?:plant|sow|put|set)"
                                  r"(?: (?:in|out))? (?:my |the |our )?[a-z ]{3,30}?(?: seeds?| sets?| starts?)?|"
                                  # the seeds a cell (a sweep, 2026-12-01: it went to the model)
                                  r"how many (?:[a-z]{3,15} )?seeds (?:should (?:i|we) (?:plant|sow|put) )?(?:per|a|in (?:a|each)"
                                  r"|for (?:a|each)) (?:cell|hole|hill|plug|seed cell)(?: (?:for|of) (?:my |the )?[a-z ]{3,20}?)?)\s*[?.!]*\s*$",
                                  re.I), True),
    ("honey_ready", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|can|will) (?:i|we) (?:know|tell) (?:when|if) (?:my |the |our )?"
                               r"honey is ready(?: to (?:harvest|pull|take))?|when (?:should|do|can) (?:i|we) (?:harvest|"
                               r"pull|take) (?:my |the |our )?honey|is (?:my |the |our )?honey ready(?: to harvest)?)"
                               r"\s*[?.!]*\s*$", re.I), False),
    ("canned_life", re.compile(r"^\s*(?:hey mia,? )?(?:how long (?:do|does|will|can) (?:my |the |our )?(?:home[- ]?)?(?:canned|"
                               r"jarred) (?:goods|foods?|vegetables|veggies|tomatoes|tomato sauce|salsa|meat|beef|venison|chicken|pork|beans|green beans|corn|peas|carrots|beets|potatoes|soup|stock|broth|chili|fruit|peaches|pears|apples|applesauce|jam|jelly|pickles|relish|peppers|pumpkin|squash) (?:last|keep|stay good|be good)(?: for)?|how long (?:do|does|will|can) (?:my |"
                               r"the |our )?(?:home[- ]?canned|canned) (?:goods|food|foods) (?:last|keep|stay good|be good)|how long "
                               r"(?:do|does|will|can) (?:my |the |our )?jars of (?:home[- ]?canned )?(?:goods|foods?|vegetables|veggies|tomatoes|tomato sauce|salsa|meat|beef|venison|chicken|pork|beans|green beans|corn|peas|carrots|beets|potatoes|soup|stock|broth|chili|fruit|peaches|pears|apples|applesauce|jam|jelly|pickles|relish|peppers|pumpkin|squash) (?:last|keep|stay "
                               r"good)|do canned (?:goods|foods?) (?:go bad|expire))\s*[?.!]*\s*$", re.I), True),
    # what to make and sell from wood (a stubbed sweep, 2026-12-01: it went to the model); never "what can I make with
    # scrap wood?", which is about using it up
    ("wood_to_sell", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:can|could|should) (?:i|we) (?:make|build) (?:and sell |to sell )"
                                r"(?:from|with|out of) (?:wood|lumber)|what (?:can|could|should) (?:i|we) (?:make|build) "
                                r"(?:from|with|out of) (?:wood|lumber) (?:to sell|and sell|that sells?)|what (?:wood|"
                                r"woodworking) (?:projects|things|items|goods) (?:sell|can i sell|make money|sell best)(?: "
                                r"locally| at a farmers market)?|"
                                # building said with no wood (a whole-turn sweep, 2026-12-03: it went to the model)
                                r"what (?:can|could|should) (?:i|we) build (?:and|to) sell(?: locally| at (?:a|the) "
                                r"(?:farmers )?market)?)\s*[?.!]*\s*$", re.I), False),
    # his status questions straight to their tools, no model in between (2026-12-01: with the model slow, a minute or
    # more for an answer a tool gives at once); "how many eggs this week?" and "how much do I owe on the truck?" stay
    # where they were (tests/test_code_routes_corpus.py)
    ("get_eggs", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:are|is|'s) (?:my|the|our) (?:hens|chickens|layers|flock|girls|"
                            r"birds)(?: doing| laying)?|how(?:'s| is) (?:the |my |our )?flock(?: doing)?)(?: today| lately| "
                            r"this week)?\s*[?.!]*\s*$|^\s*(?:hey mia,? )?how many (?:eggs|dozens?(?: of eggs)?|cartons(?: "
                            r"of eggs)?) (?:do|have) (?:i|we) (?:got|have)?\s*(?:on hand|left|in the fridge|to sell|"
                            r"stored|saved up|now|right now)?\s*[?.!]*\s*$", re.I), False),
    # (the second form: eggs on hand, loose and in cartons; a sweep, 2026-12-01: it went to the model)
    ("list_debts", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:do|does) (?:i|we) owe(?: in total| altogether| all told)?|"
                              r"what (?:do|does) (?:i|we) owe(?: in total| altogether)?|what are (?:my|our) debts|how much "
                              r"debt (?:do|does) (?:i|we) have|what(?:'s| is) my (?:total )?debt)\s*[?.!]*\s*$", re.I), False),
    ("get_paycheck_plan", re.compile(r"^\s*(?:hey mia,? )?(?:when(?:'s| is) (?:my |our )?next (?:payday|paycheck|pay day|check)|"
                                     r"when do (?:i|we) get paid(?: next)?|when(?:'s| is) payday)\s*[?.!]*\s*$", re.I), False),
    # a status report any time, the morning briefing's words (no plan or route answered these)
    ("status_report", re.compile(r"^\s*(?:hey mia,? )?(?:(?:give me|let'?s (?:have|get)|i (?:need|want)) (?:a |my |the |"
                                 r"your )?(?:status report|status update|sitrep|rundown|briefing|daily briefing)|(?:catch|"
                                 r"fill) me in|catch me up|brief me|what'?s new(?: with me| today)?|status report|what(?:'s| "
                                 r"is) the rundown)(?: (?:on|for) today| please)?\s*[?.!]*\s*$", re.I), False),
    # harvest timing, plants for his household, how often upkeep, a wood stove's size (a sweep with the plans checked,
    # 2026-12-01: each went to the model)
    # growing more from what he has: mushrooms indoors, sprouts, microgreens, grafting, cuttings and seeds (a propagation
    # sweep, 2026-12-12: 33 of 40 went to the model, "when do I harvest microgreens?" got "which crop?"), before the
    # harvest's routes; core/land_rules.PROPAGATE decides, core/making_facts the shiitake logs and bags and core/crop_growing growing microgreens, which they already had
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"(?:can|could) (?:i|we|you) grow (?:oyster )?mushrooms (?:on|in|with) (?:used )?coffee grounds"
                             r"|what(?:'s| is| are) (?:the|this|that) white (?:fuzz|stuff|mold|threads?) on (?:my |the )?mushroom (?:block|bag|logs?|jar|substrate)s?"
                             r"|how (?:do|can|should) (?:i|we|you) (?:make|build) (?:a )?still air box(?: for mushrooms)?"
                             r"|what (?:humidity|temperature and humidity|conditions) do (?:oyster )?mushrooms need(?: to fruit)?"
                             r"|how (?:do|can|should) (?:i|we|you) sprout (?:seeds|beans|lentils|alfalfa|broccoli seeds?) in a (?:mason )?jar"
                             r"|(?:which|what) seeds are (?:good|best|safe) (?:for|to) sprout(?:ing)?"
                             r"|how (?:do|can|should) (?:i|we|you) (?:keep|stop) (?:my )?sprouts (?:from )?(?:going |getting )?(?:moldy|molding|slimy)"
                             r"|are (?:raw )?(?:alfalfa |mung bean |bean |broccoli )?sprouts safe(?: to eat)?(?: raw)?"
                             r"|(?:what|which) microgreens (?:grow (?:the )?fastest|are (?:the )?(?:fastest|easiest|best))"
                             r"|why are (?:my )?microgreens (?:falling over|flopping|leggy|so tall|dying)"
                             r"|when (?:do|should) (?:i|we|you) (?:harvest|cut|pick) (?:my )?microgreens"
                             r"|what(?:'s| is) whip(?: and |-and-| & )tongue grafting"
                             r"|when is the (?:best )?time to graft (?:my )?(?:fruit|apple|pear) trees"
                             r"|how (?:do|can|should) (?:i|we|you) (?:collect|cut|take|store|keep) scion ?wood(?: until spring| over winter)?"
                             r"|how (?:do|can|should) (?:i|we|you) (?:bud ?graft|chip ?bud) (?:a |my )?(?:peach|plum|cherry|apple|pear)(?: trees?)?"
                             r"|what rootstock should (?:i|we) (?:use|get|buy|choose) for (?:a |my )?(?:small |dwarf )?(?:apple|pear|peach|cherry|fruit) tree"
                             r"|how (?:do|can|should) (?:i|we|you) take cuttings (?:from|of) (?:a |my )?fig(?: tree)?"
                             r"|how (?:do|can|should) (?:i|we|you) (?:root|propagate) (?:blueberr(?:y|ies)(?: cuttings| bushes)?|blueberry cuttings)"
                             r"|how (?:do|can|should) (?:i|we|you) propagate grapes(?: from cuttings)?"
                             r"|what(?:'s| is) air layering"
                             r"|how (?:do|can|should) (?:i|we|you) (?:divide|split) (?:my )?rhubarb"
                             r"|how (?:do|can|should) (?:i|we|you) propagate (?:my )?(?:raspberries|blackberries)"
                             r"|how (?:do|can|should) (?:i|we|you) root (?:a )?willow(?: cuttings?)?"
                             r"|can (?:i|we|you) use willow water (?:as|for) (?:a )?rooting hormone"
                             r"|how (?:do|can|should) (?:i|we|you) (?:start|grow) (?:a )?trees? from (?:a )?seeds?"
                             r"|do apple seeds grow true(?: to type)?"
                             r"|how (?:do|can|should) (?:i|we|you) (?:stratify|cold stratify) (?:tree |fruit tree |nut )?seeds"
                             r")\s*[?.!]*\s*$", re.I), True),
    ("grow_rule", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can|should) (?:i|we|you) grow microgreens (?:on a windowsill|in a window|indoors|inside|at home)\s*[?.!]*\s*$", re.I), True),
    ("making_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                               r"how (?:do|can|should) (?:i|we|you) inoculate (?:a |my )?logs?(?: with shiitake(?: plugs| spawn)?)?"
                               r"|what (?:kind of )?wood is best for (?:shiitake|mushroom) logs"
                               r"|how (?:do|can|should) (?:i|we|you) force(?: fruit)? (?:a |my )?shiitake logs?"
                               r"|why (?:are|is) (?:my )?mushroom (?:bags?|jars?|blocks?) turning green"
                               r"|how (?:do|can|should) (?:i|we|you) grow lion'?s mane(?: at home)?"
                               r")\s*[?.!]*\s*$", re.I), True),
    # keeping food cold and stored without power (a cold storage sweep, 2026-12-12: 21 of 40 went to the model; a root
    # cellar's vents, mice and onions got a course's drying page); core/offgrid_rules.COLD decides, land_rules the
    # apples beside potatoes it already had
    ("offgrid_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"how (?:do|can|should) (?:i|we|you) (?:build|make) (?:an |a )?ice ?house"
                                r"|how long (?:does|will|can) ice (?:last|keep) in (?:an |a )?ice ?house"
                                r"|how (?:do|can|should) (?:i|we|you) (?:harvest|cut) ice (?:from|on|off) (?:a |the |my |our )?(?:pond|lake)"
                                r"|how thick should (?:the )?(?:pond |lake )?ice be (?:to|for|before (?:i|we|you)) (?:cut|harvest)(?:ting|ing)?(?: it)?"
                                r"|what(?:'s| is) (?:a )?(?:zeer|pot[- ]in[- ]pot)(?: pot| cooler| fridge| refrigerator)?"
                                r"|how (?:do|can|should) (?:i|we|you) (?:make|build) (?:a |an )?(?:clay pot|zeer|pot[- ]in[- ]pot|evaporative) (?:fridge|refrigerator|cooler)(?: for food)?"
                                r"|how (?:do|can|should) (?:i|we|you) keep (?:a |my |the )?cooler cold(?: longer)?"
                                r"|how much dry ice (?:do|should|would) (?:i|we|you) (?:need|use)(?: for (?:a |my |the )?(?:freezer|fridge|cooler))?"
                                r"|can (?:i|we|you) use snow to keep (?:food|things|meat) (?:cold|cool|frozen)"
                                r"|how cold (?:is|does) (?:a )?spring ?house(?: stay| get)?"
                                r"|how (?:do|can|should) (?:i|we|you) vent (?:a |my |the )?root ?cellar"
                                r"|(?:which|what) (?:vegetables|veggies|produce|crops|foods?) (?:can|should|do) (?:i|we|you) (?:store|keep) in (?:a |my |the )?root ?cellar"
                                r"|how (?:do|can|should) (?:i|we|you) (?:keep|get) (?:mice|rats|rodents) out of (?:a |my |the )?root ?cellar"
                                r"|how (?:do|can|should) (?:i|we|you) (?:store|keep) (?:cabbages?|onions)(?: over (?:the )?winter| for (?:the )?winter)?"
                                r"|how (?:do|can|should) (?:i|we|you) (?:keep|store) (?:fresh )?eggs without (?:a )?(?:fridge|refrigeration|refrigerator)"
                                r"|how (?:do|can|should) (?:i|we|you) (?:keep|store) butter without (?:a )?(?:fridge|refrigeration|refrigerator)"
                                r"|how long (?:does|will|can) cheese (?:keep|last) (?:without|out of) (?:a )?(?:fridge|refrigeration|refrigerator)"
                                r"|how (?:do|can|should) (?:i|we|you) keep food (?:cool|cold) (?:when |while )?camping without ice"
                                r"|how (?:do|can|should) (?:i|we|you) store (?:garden )?(?:produce|vegetables|veggies) in (?:a |my |the )?basement"
                                r")\s*[?.!]*\s*$", re.I), True),
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?can (?:i|we|you) (?:store|keep) apples (?:and|with|beside|next to) potatoes(?: together)?\s*[?.!]*\s*$", re.I), True),
    # the herb garden (an herb garden sweep, 2026-12-12: 30 of 40 went to the model, harvesting chamomile, echinacea
    # and lavender got "which crop?" and fire cider the fire-making page), before the harvest's routes;
    # core/crop_growing.HERB_GARDEN decides, core/craft_rules the teas, tinctures and fire cider, core/woods_rules
    # raw elderberries, which they already had
    ("grow_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"how (?:do|can|should) (?:i|we|you) grow (?:chamomile|comfrey|yarrow|calendula|echinacea|coneflowers?|lavender|lemon ?balm|peppermint|spearmint|thyme|sage|rosemary)(?: for tea| (?:indoors|inside|in (?:a )?pots?))?"
                             r"|when (?:do|should) (?:i|we|you) (?:harvest|pick|cut|dig) (?:the |my )?(?:chamomile|comfrey|yarrow|calendula|echinacea|coneflowers?|lavender|lemon ?balm|peppermint|spearmint|thyme|sage|rosemary)(?: flowers| roots| leaves)?"
                             r"|how (?:do|can|should) (?:i|we|you) dry (?:chamomile|comfrey|yarrow|calendula|echinacea|coneflowers?|lavender|lemon ?balm|peppermint|spearmint|thyme|sage|rosemary)(?: flowers)?(?: for tea)?"
                             r"|is comfrey (?:tea )?safe to (?:drink|eat|take)(?: as (?:a )?tea)?"
                             r"|how (?:do|can|should) (?:i|we|you) make comfrey (?:tea|fertili[sz]er|liquid feed)(?: for (?:the |my )?(?:garden|plants))?"
                             r"|what(?:'s| is) yarrow (?:used for|good for)"
                             r"|how (?:do|can|should) (?:i|we|you) make calendula (?:oil|infused oil)"
                             r"|why (?:is|are) (?:my )?lavender(?: plants?)? (?:dying|turning (?:brown|grey|gray)|dead)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:grow|keep) mint (?:without it spreading|from spreading|contained|in check)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:identify|recogni[sz]e) plantain"
                             r"|how (?:do|can|should) (?:i|we|you) make (?:an? )?herb(?:al)?(?:[- ]infused)? vinegar"
                             r"|can rosemary (?:survive|live through|make it through) (?:the )?winter(?: outside| outdoors)?"
                             r"|how (?:do|can|should) (?:i|we|you) (?:start|plant|grow) (?:a )?(?:medicinal )?herb garden"
                             r"|(?:which|what) herbs (?:grow (?:well )?|do well |like )(?:in )?(?:the )?shade"
                             r"|how (?:do|can|should) (?:i|we|you) grow herbs (?:indoors|inside)(?: in (?:the )?winter)?"
                             r"|how (?:do|can|should) (?:i|we|you) grow garlic for (?:medicine|medicinal use|health)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:harvest|pick|cut) (?:my )?herbs so (?:they|it) keeps? (?:growing|coming back)"
                             r"|when is the best time(?: of day)? to (?:pick|harvest|cut) herbs"
                             r")\s*[?.!]*\s*$", re.I), True),
    ("craft_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                              r"how (?:do|can|should) (?:i|we|you) make (?:an? )?herbal (?:tea|tincture)s?(?: from (?:my )?(?:the )?garden)?"
                              r"|how long (?:does|do|will) (?:a |an )?(?:herbal )?tinctures? (?:last|keep)"
                              r")\s*[?.!]*\s*$", re.I), True),
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?(?:is|are) (?:raw )?elderberr(?:y|ies) safe to eat(?: raw)?\s*[?.!]*\s*$", re.I), True),
    # brewing and fermenting's troubles and times (a brewing sweep, 2026-12-12: 15 of 40 went to the model, "when do I
    # harvest hops?" got "which crop?"), before the harvest's routes; core/kitchen_making.BREW decides, making_facts
    # hard cider
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?(?:"
                               r"how long (?:does|will|do|should) (?:a |my )?mead (?:take|need)(?: to ferment)?"
                               r"|why (?:did|has|does|is) (?:my )?mead (?:stop(?:ped)? bubbling|stuck|not bubbling)"
                               r"|how (?:do|can|should) (?:i|we|you) (?:make|grow|start) (?:a )?(?:kombucha )?scoby(?: from scratch)?"
                               r"|why is (?:my )?(?:kombucha )?scoby (?:black|turning black|moldy|fuzzy|green)"
                               r"|how (?:do|can|should) (?:i|we|you) (?:make|get) (?:my )?kombucha (?:fizzy|fizzier|bubbly|carbonated)"
                               r"|what(?:'s| is) (?:a |the )?(?:vinegar mother|mother of vinegar)"
                               r"|(?:can|do|will) (?:homemade )?(?:soda|ginger ale|ginger beer|kombucha) bottles (?:explode|burst|blow up)"
                               r"|how (?:do|can|should) (?:i|we|you) grow hops"
                               r"|when (?:do|should) (?:i|we|you) (?:harvest|pick) (?:my )?hops"
                               r"|how (?:do|can|should) (?:i|we|you) make (?:wine|a wine) from (?:wild )?(?:berries|blackberries|elderberries|wild fruit)"
                               r"|how (?:do|can|should) (?:i|we|you) make dandelion wine"
                               r"|what(?:'s| is) an airlock(?: for)?"
                               r"|how long should (?:homemade )?wine (?:age|be aged)"
                               r"|why does (?:my )?(?:homemade )?wine taste (?:like vinegar|sour)"
                               r"|why is (?:my )?(?:homemade )?yogh?urt (?:runny|thin|watery|not setting)"
                               r"|why (?:is|isn'?t) (?:my )?(?:sourdough )?starter (?:not )?rising"
                               r"|is kahm yeast (?:dangerous|safe|bad|harmful|mold|okay|ok)"
                               r")\s*[?.!]*\s*$", re.I), True),
    ("making_rule", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can|should) (?:i|we|you) make hard cider from (?:store(?:-bought)? )?(?:apple )?juice\s*[?.!]*\s*$", re.I), True),
    # the perennial fruits, nuts and vegetables (a perennials sweep, 2026-12-12: 35 of 40 went to the model, harvesting
    # horseradish and hazelnuts got "which crop?" and walking onions got onions from seed), before the harvest's
    # routes; core/land_rules.PERENNIAL decides
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"how (?:do|can|should) (?:i|we|you) (?:grow|plant) (?:horseradish|globe artichokes?|artichokes?|ginger(?: root)?|cranberr(?:y|ies)(?: bushes| plants)?|hardy kiwis?|kiwis?(?: vines?)?|kiwiberr(?:y|ies)|pawpaws?(?: trees?)?|persimmons?(?: trees?)?|mulberr(?:y|ies)(?: trees?| bushes)?|hazelnuts?(?: trees?| bushes)?|filberts?|pecans?(?: trees?)?|chestnuts?(?: trees?)?|gooseberr(?:y|ies)(?: bushes)?|currants?(?: bushes)?|honeyberr(?:y|ies)|haskaps?|serviceberr(?:y|ies)|juneberr(?:y|ies)|saskatoons?|sea buckthorn|aronia(?: berries)?|chokeberr(?:y|ies)|sunchokes?|jerusalem artichokes?|walking onions?|egyptian onions?|elderberry bushes)"
                             r"|when (?:do|should) (?:i|we|you) (?:harvest|pick|dig|gather) (?:my |the )?(?:horseradish|globe artichokes?|artichokes?|ginger(?: root)?|cranberr(?:y|ies)(?: bushes| plants)?|hardy kiwis?|kiwis?(?: vines?)?|kiwiberr(?:y|ies)|pawpaws?(?: trees?)?|persimmons?(?: trees?)?|mulberr(?:y|ies)(?: trees?| bushes)?|hazelnuts?(?: trees?| bushes)?|filberts?|pecans?(?: trees?)?|chestnuts?(?: trees?)?|gooseberr(?:y|ies)(?: bushes)?|currants?(?: bushes)?|honeyberr(?:y|ies)|haskaps?|serviceberr(?:y|ies)|juneberr(?:y|ies)|saskatoons?|sea buckthorn|aronia(?: berries)?|chokeberr(?:y|ies)|sunchokes?|jerusalem artichokes?|walking onions?|egyptian onions?|elderberry bushes)"
                             r"|when (?:are|is) (?:my |the )?(?:pawpaws?|persimmons?) ripe"
                             r"|how (?:do|can|should) (?:i|we|you) renovate (?:a |my |the )?strawberry (?:bed|patch)"
                             r"|when (?:do|should) (?:i|we|you) plant asparagus(?: crowns)?"
                             r"|how long (?:until|till|before) (?:i|we|you) can (?:harvest|pick|cut) asparagus"
                             r"|how (?:do|can|should) (?:i|we|you) (?:harvest|pick|cut) asparagus"
                             r"|when (?:do|should) (?:i|we|you) stop (?:picking|harvesting|pulling) rhubarb"
                             r"|why is (?:my )?rhubarb (?:flowering|bolting|going to seed)"
                             r"|are rhubarb leaves (?:poisonous|toxic|safe(?: to eat)?)"
                             r"|why (?:is|isn'?t|won'?t) (?:my )?kiwi(?: vine)? (?:not )?(?:fruiting|producing|flowering|fruit)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:harvest|gather) black walnuts"
                             r"|why (?:won'?t|doesn'?t|can'?t) anything grow (?:under|near|around) (?:my |the |a )?(?:black )?walnut(?: tree)?"
                             r"|how long (?:until|till|before|does it take) (?:a |my )?pecan tree (?:to )?(?:produces?|bears?|makes?)(?: nuts)?"
                             r"|(?:what are|which are) (?:the )?(?:easiest|best) perennial (?:vegetables|veggies)(?: to grow)?"
                             r"|how (?:do|can|should) (?:i|we|you) (?:keep|stop) (?:my )?(?:sunchokes|jerusalem artichokes) (?:from )?spreading"
                             r"|how (?:do|can|should) (?:i|we|you) (?:plant|start|design) (?:a )?(?:food forest|forest garden)"
                             r")\s*[?.!]*\s*$", re.I), True),
    # grains, beans and nuts by hand (a grain sweep, 2026-12-12: 28 of 40 went to the model); core/kitchen_making.GRAIN
    # decides, land_rules and making_facts the threshing, small grains, grain stored, flour kept and sunflower seed
    # they already had
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?(?:"
                               r"how (?:do|can|should) (?:i|we|you) (?:hull|dehull) oats"
                               r"|how (?:do|can|should) (?:i|we|you) make (?:rolled|steel[- ]cut) oats"
                               r"|how (?:do|can|should) (?:i|we|you) grow rice(?: in (?:a|my|the) (?:backyard|garden|yard)| at home)?"
                               r"|how (?:do|can|should) (?:i|we|you) (?:nixtamali[sz]e|make nixtamal(?: from)?) (?:dried |dry |field )?corn"
                               r"|how (?:do|can|should) (?:i|we|you) make (?:masa|hominy)(?: from (?:dried|dry|field) corn)?"
                               r"|how (?:do|can|should) (?:i|we|you) dry (?:field |flint |dent )?corn on the cob"
                               r"|how (?:do|can|should) (?:i|we|you) (?:shell|thresh|store) (?:dry |dried |soup )?beans(?: long[- ]term)?"
                               r"|why (?:won'?t|don'?t|aren'?t) (?:my )?(?:old )?beans (?:soften|get soft|cook|softening)"
                               r"|(?:which|what) acorns are (?:the )?(?:best|good|safe) to eat"
                               r"|how (?:do|can|should) (?:i|we|you) (?:store|keep) nuts(?: so (?:they|it) (?:don'?t|won'?t) go rancid| from going rancid)?"
                               r"|how (?:do|can|should) (?:i|we|you) grow (?:quinoa|amaranth)(?: for grain)?"
                               r"|how (?:do|can|should) (?:i|we|you) (?:wash|rinse|get) (?:the )?saponins? off (?:the )?quinoa"
                               r"|how (?:do|can|should) (?:i|we|you) roast sunflower seeds"
                               r"|how (?:do|can|should) (?:i|we|you) sprout (?:grain|wheat|wheat berries) for flour"
                               r"|how (?:do|can|should) (?:i|we|you) (?:make|malt) (?:malt|barley|grain)(?: for (?:beer|brewing))?"
                               r"|how (?:do|can|should) (?:i|we|you) (?:make|grind) (?:flour|corn|wheat|cornmeal) without (?:a )?(?:grain )?(?:mill|electricity|power)"
                               r"|how (?:do|can|should) (?:i|we|you) grind (?:wheat|wheat berries|grain) into flour"
                               r"|how (?:do|can|should) (?:i|we|you) (?:kill|get rid of) weevils(?: in (?:my )?(?:flour|grain|rice|pantry))?"
                               r")\s*[?.!]*\s*$", re.I), True),
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"how (?:do|can|should) (?:i|we|you) thresh (?:wheat|oats|rye|grain)(?: by hand)?"
                             r"|how (?:do|can|should) (?:i|we|you) grow (?:wheat|oats|rye) for (?:food|flour|eating)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:store|keep|protect) grain (?:from|away from|safe from) (?:mice|rats|rodents)"
                             r")\s*[?.!]*\s*$", re.I), True),
    ("making_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                               r"how long (?:does|will) (?:whole wheat |fresh(?:ly)? ground |home ?ground )?flour (?:keep|last)"
                               r"|how (?:do|can|should) (?:i|we|you) harvest sunflower seeds"
                               r")\s*[?.!]*\s*$", re.I), True),
    # homemade mayonnaise's raw egg (a pantry staples sweep, 2026-12-12: it went to the model; plain recipes stay its
    # own); core/kitchen_making decides
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?(?:is|are) (?:homemade |home-made |my )?(?:mayo|mayonnaise|aioli|caesar dressing) (?:safe|ok|okay)(?: to eat)?\s*[?.!]*\s*$", re.I), True),
    # a homestead's rules and permits (a rules and permits sweep, 2026-12-12: 27 of 40 went to the model, and selling
    # honey and a septic's and solar's permits got "Compliance isn't kept"); core/money_rules.LOCAL decides
    ("money_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                              r"can (?:i|we) (?:keep|have|raise) (?:backyard )?chickens (?:in (?:town|the city)|in (?:my|the) backyard|in the suburbs|within city limits)"
                              r"|can (?:i|we) sell (?:my |our )?(?:own |farm |fresh )?eggs(?: from (?:my|our|the) (?:farm|homestead|house))?"
                              r"|can (?:i|we) sell (?:the )?(?:meat|beef|pork|lamb|poultry)(?: from (?:my|our) (?:own )?(?:animals|livestock|farm))?"
                              r"|can (?:i|we) sell (?:my |our )?(?:produce|vegetables|veggies) at (?:a|the) farmers'? market"
                              r"|do (?:i|we) need (?:liability )?insurance to sell at (?:a|the) (?:farmers'? market|craft (?:fair|show))"
                              r"|do (?:i|we) need a (?:permit|license) (?:to (?:drill|dig) a well|for (?:a |my )?(?:septic(?: system)?|solar(?: panels)?|pond)|to (?:build|dig) a pond|to burn brush)"
                              r"|do (?:i|we) need a license to sell (?:honey|plants)"
                              r"|can (?:i|we) (?:collect|catch|harvest) rain ?water(?: legally)?|is (?:collecting )?rain ?water (?:collection )?legal"
                              r"|can (?:i|we) live in (?:an? )?(?:rv|camper|travel trailer|motorhome) on (?:my|our) (?:own )?(?:land|property)"
                              r"|can (?:i|we) (?:build|put|live in) a tiny (?:house|home) on (?:my|our) (?:own )?(?:land|property)"
                              r"|what(?:'s| is) zoning"
                              r"|how (?:do|can) (?:i|we) (?:find out|check|tell) (?:how|what) (?:my|our) (?:land|property) is zoned"
                              r"|how (?:do|can) (?:i|we) find (?:my|our) property (?:lines|corners|boundaries)"
                              r"|do (?:i|we) need a survey before (?:building|putting up) a fence"
                              r"|what(?:'s| is) a right[- ]to[- ]farm law"
                              r"|can (?:my|a|the) neighbou?rs? complain about (?:my|our|a) rooster"
                              r"|how many (?:animals|livestock|chickens|goats|sheep|cows|horses) can (?:i|we) (?:keep|have|raise) (?:per|on an?|on one) acre"
                              r"|can (?:i|we) (?:butcher|slaughter|process) (?:my |our )?(?:own )?(?:animals|livestock|chickens|pigs) (?:on|at) (?:my|our|the) (?:farm|land|property|homestead)"
                              r"|can (?:i|we) sell (?:plants|seedlings|starts) from (?:my|our) garden"
                              r"|do (?:i|we) need a business license to sell (?:crafts|my crafts|things|goods)"
                              r"|do (?:i|we) (?:need to|have to) (?:collect|charge) sales tax at (?:a|the) (?:craft fair|craft show|farmers'? market|fair)"
                              r"|what records should (?:a |my |our )?(?:small )?farm keep"
                              r"|how (?:do|can) (?:i|we) register (?:a|my|our) farm with the usda"
                              r"|what(?:'s| is) (?:an? )?fsa farm number"
                              r"|what(?:'s| is) a farm (?:tax ?id|ein)(?: number)?"
                              r"|are there (?:any )?grants for (?:small )?(?:farms|farmers|homesteaders|homesteads)"
                              r")\s*[?.!]*\s*$", re.I), True),
    ("harvest_when", re.compile(r"^(?!.*\b(?:pie|soup|casserole|bread|cornbread|oven|stove|cake|sauce|stew|cookies?|"
                                r"muffins?|roast|store|grocery|market|kids?|up|dinner|supper|salsa|jam|chili from)\b)"
                                r"\s*(?:hey mia,? )?(?:when (?:do|should|can) (?:i|we) (?:harvest|pick|dig|pull)|how "
                                r"(?:do|can) (?:i|we) (?:tell|know) (?:when|if) (?:my |the |our )?)(?:my |the |our )?"
                                r"[a-z ]{3,30}?(?: (?:are|is) ready(?: to (?:harvest|pick|dig))?)?\s*[?.!]*\s*$", re.I), True),
    # a garden sweep (2026-12-01): a crop's days to harvest, its yield a plant, seed potatoes, how long seeds keep, a
    # raised bed's depth, his frost date; each went to the model
    # never pickles, a ferment or seeds sprouting (the review: "how long do pickled beets take to be ready?")
    ("harvest_when", re.compile(r"^(?!.*\b(?:pickl\w*|canned|ferment\w*|kraut|cured?|brew\w*|wine|bread|dough|seeds?|"
                                r"seedlings?|sprouts?|germinat\w*|dinner|supper|lunch|breakfast)\b)\s*(?:hey mia,? )?"
                                r"(?:how long (?:do|does|will|until|till|before) (?:my |the |our )?"
                                r"[a-z ]{3,25}? (?:take to (?:grow|mature|be ready|harvest)|(?:are|is|be) ready(?: to "
                                r"(?:harvest|pick|dig))?)|how many days (?:to|until|till) (?:harvest|maturity) (?:for|on) "
                                r"(?:my |the )?[a-z ]{3,25}?|how long (?:does it take )?(?:for )?(?:my |the )?[a-z ]{3,20}? "
                                r"to (?:grow|mature))\s*[?.!]*\s*$", re.I), True),
    ("garden_numbers", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                  # how long until his frost (a whole-turn sweep, 2026-12-03: it went to the model)
                                  r"how (?:many (?:more )?(?:days|weeks)|long)(?: (?:is it|left|are left|do (?:i|we) have"
                                  r"(?: left)?))? (?:until|till|to|before) (?:(?:my|the|our) )?(?:(?:last|first) )?(?:spring |"
                                  r"fall )?frost(?: date)?\s*[?.!]*\s*$|"
                                  r"how many [a-z ]{3,20}? (?:(?:do|does|will|can) (?:i|you|we) get )?"
                                  r"(?:from|off|per|on) (?:(?:one|a|each|1) )?(?:plant|vine|hill)|how much (?:do|does|will) "
                                  r"(?:a|one|each) [a-z ]{3,20}? plant (?:produce|yield|give|make)|how (?:much|many (?:lbs?|"
                                  r"pounds) of) seed potato(?:es)? (?:do|would|will|should) (?:i|we) (?:need|plant|buy)"
                                  r"(?: for [^?]{1,30}?)?|how many seed potatoes (?:do|for|should) [^?]{1,40}?|"
                                  # "per 100 feet" (a sweep, 2026-12-02: it went to the model)
                                  r"how (?:much|many (?:lbs?|pounds)(?: of)?) seed potato(?:es)? (?:per|for|in) (?:a |an )?"
                                  r"\d[\d,]* ?(?:feet|foot|ft)(?: of row| row)?|how long "
                                  r"(?:do|does|will|can) (?:garden |vegetable |my |old |the )?(?:[a-z]+ )?seeds? (?:last|keep|"
                                  r"stay good|stay viable|be good)|"
                                  # a sweep, 2026-12-02: these went to the model
                                  r"how long (?:can|should) (?:i|we|you) (?:store|keep|save) (?:garden |vegetable |my |old |"
                                  r"the )?(?:[a-z]+ )?seeds?|how long (?:are|is) (?:garden |vegetable |my |old |the )?(?:[a-z]+ )?"
                                  r"seeds? (?:good|viable)(?: for)?|(?:are|is) (?:my |these |the )?(?:(?:old|leftover|last "
                                  r"year'?s) (?:[a-z]+ )?seeds? (?:still )?|(?:my |these |the )?(?:[a-z]+ )?seeds? still )(?:good|"
                                  r"viable|ok|okay)|"
                                  r"how deep (?:should|does|do|must) (?:a|my|the|our) raised "
                                  r"(?:garden )?beds? (?:be|need to be)|when(?:'s| is) (?:my|our|the) (?:last|first) "
                                  r"(?:spring |fall )?frost(?: date)?(?: (?:here|around here|for us))?|what(?:'s| is) (?:my|our) (?:last|first) (?:spring |"
                                  r"fall )?frost(?: date)?)\s*[?.!]*\s*$", re.I), True),
    # a crop's plants said without "plants" (a sweep, 2026-12-02: these went to the model)
    ("crop_plants_for", re.compile(r"^\s*(?:hey mia,? )?how many (?:potatoes|tomatoes|onions|carrots|peppers|cabbages?|"
                                   r"squash|cucumbers|beans|garlic|corn|zucchini|sweet potatoes|beets) (?:plants )?(?:(?:do|"
                                   r"should|would) (?:i|we) (?:need to )?(?:plant|grow)|to (?:plant|grow)) (?:for a year|for "
                                   r"(?:a family of \w+|\d{1,2} people|my family|us)|per person|a person)\s*[?.!]*\s*$|^\s*"
                                   r"(?:hey mia,? )?how many [a-z ]{3,20}? plants (?:per|a) person\s*[?.!]*\s*$", re.I), True),
    ("crop_plants_for", re.compile(r"^\s*(?:hey mia,? )?how many [a-z ]{3,20}? plants (?:(?:do|should|would) (?:i|we) "
                                   # "a family of four" in words too (a sweep, 2026-12-02: it went to the model)
                                   r"(?:need|plant|grow) )?(?:(?:for|to feed) (?:a family of (?:\d{1,2}|one|two|three|four|five|six|seven|eight|nine|"
                                   r"ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty)|\d{1,2} "
                                   r"people|my family|"
                                   r"the family|us|me|my household|[a-z]+ people)|for a year)?\s*[?.!]*\s*$", re.I), True),
    ("maintenance_how_often", re.compile(r"^\s*(?:hey mia,? )?(?:how often|when) (?:(?:should|do|must) (?:i|we) (?:need to )?(?:change|"
                                         r"service|replace|rotate|flush|sharpen|clean|pump|sweep|inspect) (?:the |my |"
                                         r"our )?[a-z'/ ]{3,40}?|(?:should|does|do|must) (?:a |the |my |our )?(?:septic "
                                         r"(?:tank|system)|chimney|furnace filter|water heater)s? (?:be|get|need to be) "
                                         r"(?:pumped|swept|cleaned|changed|flushed|inspected|replaced))\s*[?.!]*\s*$",
                                         re.I), True),
    ("stove_size", re.compile(r"^\s*(?:hey mia,? )?(?:what size|how big (?:of )?a) (?:of )?(?:wood ?stove|woodstove|wood burner|wood "
                              r"burning stove) (?:(?:do|would|should) (?:i|we) (?:need|get|buy) )?(?:(?:for|to heat) (?:an? |my "
                              r"|our |the )?[\d,]+ ?(?:sq(?:uare)?\.? ?(?:ft|feet|foot))(?: (?:house|home|cabin|shop|space))?)?"
                              r"\s*[?.!]*\s*$", re.I), True),
    # the garden's year and the jars put up this year (a sweep, 2026-12-01: the project picture and the model had them;
    # "does the garden pay for itself?" the "discussed" plan): the harvest, worth at his store prices
    ("harvest_this_year", re.compile(r"^\s*(?:hey mia,? )?(?:(?:does|is|did) (?:the|my|our) garden (?:pay|paying|paid) for "
                                     r"itself|is (?:the|my|our) garden worth it|how much (?:did|has|does) (?:the|my|our) "
                                     r"garden save(?:d)? (?:me|us)|how much (?:did|has) (?:the|my|our) (?:garden|greenhouse) "
                                     r"(?:produce|produced|grow|grown|yield|yielded|give|given|harvest|harvested)(?: (?:us|me))?|"
                                     r"what (?:did|has) (?:the|my|our) greenhouse (?:produce|produced|grow|grown|harvest|"
                                     r"harvested)|what (?:did|have) (?:i|we) "
                                     r"harvest(?:ed)?|how much (?:did|have) (?:i|we) harvest(?:ed)?|"
                                     # a whole-turn sweep, 2026-12-03: each went to the model
                                     r"how much is (?:the|my|our) garden worth|how much (?:did|have) (?:i|we) save(?:d)? "
                                     r"(?:by )?growing (?:my|our) own(?: food| vegetables| veggies)?|how many pounds of "
                                     r"(?:food|produce|vegetables|veggies) (?:did|have) (?:i|we) (?:grow|grown|harvest|"
                                     r"harvested)|what(?:'s| is| was) (?:my|our|the garden's) (?:best|top|biggest) "
                                     r"(?:producing |producer |yielding )?crop)(?: (?:this|so far this) year| so far)?"
                                     r"\s*[?.!]*\s*$", re.I), False),
    ("canned_this_year", re.compile(r"^\s*(?:hey mia,? )?how many (?:jars|quarts|pints) (?:did|have) (?:i|we) (?:can|canned|put "
                                    r"up)(?: (?:this|so far this) year| so far)?\s*[?.!]*\s*$", re.I), False),
    # what one product keeps, what to make next, the filament left (a sweep, 2026-12-01: "am I making money on cutting
    # boards?" had reached the rentals plan; the others the model)
    ("product_margin", re.compile(r"^\s*(?:hey mia,? )?(?:am i (?:making|losing) money (?:on|with) (?:my |the )?[a-z' -]{3,40}?|"
                                  r"(?:is|are) (?:my |the )?[a-z' -]{3,40}? (?:profitable|worth (?:it|making)|making money)|how "
                                  r"much (?:do|does) (?:i|we) (?:make|keep|clear) (?:on|from) (?:a|each|one|every|my|the) "
                                  r"[a-z' -]{3,40}?|what(?:'s| is) (?:my|the) (?:profit|margin) (?:on|for) (?:a|each|one|"
                                  r"every|my|the) [a-z' -]{3,40}?|how much profit (?:do|does) (?:i|we) make (?:on|from) "
                                  r"(?:a|each|one|every|my|the) [a-z' -]{3,40}?)\s*[?.!]*\s*$", re.I), True),
    ("what_to_make_next", re.compile(r"^\s*(?:hey mia,? )?what should (?:i|we) (?:make|build|print) next(?: for the (?:shop|"
                                     r"business|store))?\s*[?.!]*\s*$", re.I), False),
    # his business asked plainly (a whole-turn sweep, 2026-12-03: each went to the model): what to make for the
    # market, who hasn't paid, the orders to make this week, a product's charge, cost, margin or hour, the tax to put
    # by, and his income for a period
    ("what_to_make_next", re.compile(r"^\s*(?:hey mia,? )?what should (?:i|we) (?:make|bring|take) (?:for|to) (?:the |my |our )?"
                                     r"(?:farmers'? )?(?:market|craft (?:fair|show)|shop|store)(?: this (?:week|weekend|"
                                     r"saturday))?\s*[?.!]*\s*$", re.I), False),
    ("who_owes_me", re.compile(r"^\s*(?:hey mia,? )?(?:who (?:still )?(?:hasn'?t|has not|haven'?t|have not) paid(?: (?:me|us))?"
                               r"(?: yet)?|who (?:still )?owes (?:me|us)(?: money)?|who do (?:i|we) (?:still )?need to "
                               r"collect from|which (?:orders|customers) (?:haven'?t|have not|still haven'?t) paid(?: yet)?)"
                               r"\s*[?.!]*\s*$", re.I), False),
    ("list_orders", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:orders|jobs) do (?:i|we) (?:have|need to (?:make|fill|finish))"
                               r"(?: (?:due|open|this week|right now))?|what (?:do|have) (?:i|we) (?:got |need )?to (?:make|"
                               r"build|finish) for (?:customers|orders)(?: this week)?|what do (?:i|we) need to make this "
                               r"week|what(?:'s| is) (?:on order|due for (?:customers|orders))(?: this week)?|what orders "
                               r"are (?:due|coming due)(?: this week| soon)?)\s*[?.!]*\s*$", re.I), False),
    ("product_margin", re.compile(r"^(?!.*\b(?:time|house|home|labou?r|services?|hourly|truck|car|build|job|quote|work|"
                                  r"eggs?|lawn|rental|apartment|resume)\b)\s*(?:hey mia,? )?(?:what "
                                  r"should (?:i|we) charge for (?:a|an|each|one|my|our) "
                                  r"[a-z' -]{3,40}?|how much should (?:i|we) charge for (?:a|an|each|one|my|our) "
                                  r"[a-z' -]{3,40}?|how much (?:did|does|do) (?:that |this |a |an |each |one |my |the )?"
                                  r"[a-z' -]{3,40}? cost (?:me |us )?to make|what(?:'s| is) (?:my|the) (?:profit )?margin "
                                  r"on (?:the |my |our )?[a-z' -]{3,40}?|how much do (?:i|we) (?:make|earn) (?:an|a|per) "
                                  r"hour (?:on|making|from) (?:the |my |our )?[a-z' -]{3,40}?)\s*[?.!]*\s*$", re.I), True),
    ("tax_set_aside", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:tax|taxes) should (?:i|we) (?:set aside|put (?:away|"
                                 r"aside|back)|save)(?: for (?:taxes|tax))?|how much (?:should|do) (?:i|we) (?:set aside|"
                                 r"put (?:away|aside)|save) for (?:taxes|tax)|what should (?:i|we) (?:set aside|put away) "
                                 r"for (?:taxes|tax))(?: (?:this|for the) (?:quarter|year))?\s*[?.!]*\s*$", re.I), False),
    ("money_made", re.compile(r"^\s*(?:hey mia,? )?what(?:'s| is| was) (?:my|our) (?:total )?income(?: (?:so far )?this "
                              r"(?:month|week|year)| last (?:month|week|year)| so far)?\s*[?.!]*\s*$", re.I), True),
    ("filament", re.compile(r"^\s*(?:hey mia,? )?(?:how much filament (?:do i have|is) left|how(?:'s| is) my filament|do i "
                            r"need (?:more |to order )?filament|what filament (?:do i have|should i order))\s*[?.!]*\s*$",
                            re.I), False),
    # his to-do list and his next lesson straight to their tools (a sweep, 2026-12-01: the list had reached the job
    # walkthrough's plan, the lesson the model); never "what did I learn this week?" or "my next lesson plan for ..."
    ("list_tasks", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:left )?on my (?:to[- ]?do )?list|what(?:'s| is) left "
                              r"(?:on|in) my (?:to[- ]?do )?list|what (?:tasks|to[- ]?dos) do i have(?: left)?|what do i "
                              r"(?:still )?have (?:left )?to do|show me my (?:to[- ]?do )?list|read me my (?:to[- ]?do )?list)"
                              r"\s*[?.!]*\s*$", re.I), False),
    ("get_learning_progress", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) my next lesson|what am i learning|where am i "
                                         r"(?:in|on) my (?:lessons|courses)|how(?:'s| is) my learning going|what lesson "
                                         r"(?:is|am i on) next)\s*[?.!]*\s*$", re.I), False),
    # how a learning path of his is going (core/paths; a sweep, 2026-12-01: "how far along am I in my guitar practice?"
    # went to the model); only for a path he's started (the gate)
    ("learning_progress", re.compile(r"^\s*(?:hey mia,? )?(?:how far (?:along )?am i (?:in|on|with) (?:my )?[a-z0-9' -]{3,30}?"
                                     r"|how am i (?:doing|coming along|getting on) (?:on|with|at) (?:my )?[a-z0-9' -]{3,30}?"
                                     r"|how(?:'s| is) (?:my )?[a-z0-9' -]{3,30}? (?:going|coming along|practice going)"
                                     r"|where am i (?:at )?(?:in|on|with) (?:my )?[a-z0-9' -]{3,30}?"
                                     r"|what(?:'s| is) (?:the )?next (?:step|stage) (?:on|in|for|with) (?:my )?[a-z0-9' -]{3,30}?)"
                                     r"(?: (?:practice|practicing|lessons?|course|learning|path))?(?: so far)?\s*[?.!]*\s*$",
                                     re.I), True),
    # what going fully off grid would cost, added up in code (a sweep, 2026-12-01: it went to the model); never "what's
    # my next step to go off grid" (offgrid_next), "what would it take to go off grid?" (what he needs, not its price)
    # or a load's running cost
    # solar or a generator, side by side for his essentials (core/offgrid_cost.solar_or_generator; a sweep of decisions,
    # 2026-12-01): its own entry, so the off-grid cost's pattern stays as it was
    ("offgrid_cost", re.compile(r"^\s*(?:hey mia,? )?(?:should (?:i|we) (?:get|go with|buy|put in|install) (?:solar(?: "
                                r"panels)?|a generator) or (?:a generator|solar(?: panels)?)|(?:is|are) (?:solar(?: panels)?|"
                                r"a generator) (?:better|cheaper|worth more) (?:than|or) (?:a generator|solar(?: panels)?)|"
                                r"(?:solar|solar panels) (?:or|vs\.?|versus) (?:a )?generator|(?:a )?generator (?:or|vs\.?|"
                                r"versus) solar(?: panels)?)(?: for (?:backup|the house|my essentials|off grid|power "
                                r"outages|outages))?\s*[?.!]*\s*$", re.I), True),
    ("offgrid_cost", re.compile(r"^\s*(?:hey mia,? )?(?:(?:what (?:would|will|does|do|did) it (?:cost|run)|how much (?:would|"
                                r"will|does|do|did) it (?:cost|take|run)) "
                                r"(?:me |us )?to (?:go|get|be|live|take (?:the|my|our) (?:house|place|homestead)) (?:fully |"
                                r"completely |totally |all the way |100% )?off(?: the)?[- ]grid|(?:what|how much) (?:would|will|"
                                r"does) (?:going|getting|living) (?:fully |completely |totally )?off(?: the)?[- ]grid cost(?: "
                                r"me| us)?|what(?:'s| is| would be) the (?:total )?cost (?:of|to) (?:going|go|get|getting) "
                                r"(?:fully |completely )?off(?: the)?[- ]grid)(?: (?:here|for (?:the|my|our) (?:house|place|"
                                r"homestead)))?(?:,? (?:if|when|since) (?:we|i) (?:use|(?:already )?(?:have|own|got)) "
                                r"[^?.!]{1,60}|,? (?:we|i) (?:use|(?:already )?(?:have|own|got)) [^?.!]{1,60})?"
                                r"\s*[?.!]*\s*$", re.I), True),
    # what a dairy goat, a family cow or a sheep gives; how long compost takes; making his own fertilizer (a sweep,
    # 2026-12-01: each went to the model); never "how much milk do I have" (the pantry) or "how much compost do I need"
    ("livestock_yield", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:milk )?(?:does|will) (?:a|an|one) (?:dairy |milk )?"
                                   r"(?:goat|cow) give(?: in milk)?(?: (?:a|per) (?:day|year))?\s*[?.!]*\s*$)|"
                                   r"^\s*(?:hey mia,? )?(?:how much (?:milk|wool) (?:from|off|per) (?:a |an |one |each )?(?:dairy )?"
                                   r"(?:goat|cow|sheep|ewe)(?: (?:a|per|each) (?:day|year))?\s*[?.!]*\s*$)|^\s*(?:hey mia,? )?how much (?:milk|wool) (?:does|do|will|would|can|could) (?:a|an|one|"
                                   r"my|our|\d{1,2}|two|three|four|five|six) (?:(?:dairy|milk|family|jersey|nubian|"
                                   r"nigerian dwarf|alpine|lamancha) )?(?:goats?|does|cows?|sheep|ewes?) (?:give|make|"
                                   r"produce)(?: (?:a|per) (?:day|year))?\s*[?.!]*\s*$", re.I), True),
    ("broiler_cost", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:does|do|would|will) it cost (?:me |us )?to raise "
                                r"(?:a |\d{1,3} )?(?:broad[- ]breasted )?turkeys?(?: for (?:meat|thanksgiving))?|how "
                                r"much (?:does|do) (?:a )?turkeys? cost to raise|"
                                # said the other way (a whole-turn sweep, 2026-12-03)
                                r"how much (?:does|do) (?:a |one )?(?:meat )?chickens? cost to raise(?: for meat)?|"
                                r"how much (?:does|do|would|will) it cost (?:me |us )?to raise (?:\d{1,4} "
                                r"|a |an |one )?(?:(?:cornish(?: cross)?|freedom ranger|red ranger) )?(?:chickens? for meat|meat "
                                r"(?:chickens?|birds?)|broilers?|cornish(?: cross(?:es)?| rocks)?|(?:freedom |red )?rangers)|"
                                r"how much (?:does|do) (?:a |it cost to raise a )?(?:meat (?:chicken|bird)|broiler) cost "
                                r"(?:to raise)?|is it (?:cheaper|worth it) to raise (?:my own )?(?:meat chickens|broilers|"
                                r"chickens for meat)(?: than (?:buying|store[- ]bought)(?: chicken)?)?|is raising (?:my own )?"
                                r"(?:meat chickens|broilers|chickens for meat) (?:cheaper|worth it)(?: than (?:buying|"
                                r"store[- ]bought)(?: chicken)?)?)\s*[?.!]*\s*$", re.I), True),  # never a bare "is it worth it?"
    ("cistern_size", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:big|large) (?:should|does|do|would) (?:my|our|the|a) "
                                r"(?:cistern|water (?:storage )?tank|rain(?:water)? tank|water storage) (?:be|need to be)|"
                                r"how (?:big|large) (?:of )?a (?:cistern|water (?:storage )?tank|rain(?:water)? tank) "
                                r"(?:do|should|would) (?:i|we) (?:need|get|buy)|how much water (?:storage )?(?:do|should) "
                                r"(?:i|we) (?:need to )?(?:store|have|keep) (?:for|to get through) (?:the |a )?(?:dry "
                                r"season|summer|drought|\d{1,3} (?:days|weeks|months)))(?: (?:for|to get through|to last) "
                                r"(?:the |a )?(?:dry season|summer|drought|\d{1,3} (?:days?|weeks?|months?)))?"
                                r"\s*[?.!]*\s*$", re.I), True),
    # a log's board feet, a sawmill's sums, and what homestead goods sell for (a sweep, 2026-12-01: the model had them);
    # a good only when farm_prices knows it (the gate), his own goods' prices staying price_my_goods'
    ("log_board_feet", re.compile(r"^\s*(?:hey mia,? )?(?:how many board feet (?:are |is )?(?:in|from|does|will|would|can i get "
                                  r"(?:out of|from)) (?:a|an|this|that|my|one) [^?]{0,60}?\blogs?\b(?! (?:cabin|home|house|"
                                  r"wall|siding|book))|scale (?:a|this|my) (?:\d[^?]{0,40}?)?\blogs?\b(?! (?:cabin|home|"
                                  r"house|wall|siding|book)))[^?]{0,60}?\s*[?.!]*\s*$", re.I), True),
    ("sawmill_economics", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:does|do|would|will) (?:a |an )?(?:portable |band |"
                                     r"small )?saw ?mills? cost|how much (?:money )?(?:can|could) (?:i|we|you) make (?:with|"
                                     r"from|running) (?:a |an )?(?:portable |band )?saw ?mill|is (?:a |buying a )?(?:portable "
                                     r")?saw ?mill worth it|(?:can|could) (?:i|we) make money (?:with|from) (?:a )?(?:portable "
                                     r")?saw ?mill)\s*[?.!]*\s*$", re.I), False),
    # what a bird lays, how long eggs take to hatch, how long a crop keeps (a sweep, 2026-12-01: "how many eggs does a
    # duck lay?" had been his flock's count, the others the model's)
    # ducks', quail's, turkeys' and geese's feed, quail for eggs, when they lay (a sweep, 2026-12-02)
    ("lay_rate", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:feed |food )?(?:do|does|will|would) (?:a |my |the |our |"
                            r"\d{1,4} )?(?:ducks?|quail|turkeys?|geese|goose) eat(?: a (?:day|week|month))?|how much feed "
                            r"(?:do|does) (?:a |my |\d{1,4} )?(?:ducks?|quail|turkeys?|geese|goose) (?:need|eat)(?: a "
                            r"(?:day|week|month))?|how many quail (?:do|should|would) (?:i|we) (?:need|get|keep)(?: for "
                            r"(?:eggs|a family(?: of \d{1,2})?|\d{1,2} people))?|how (?:long|old) (?:do|does|until|till|"
                            r"before) (?:quail|ducks?) (?:take to |start (?:to )?)?lay(?:ing)?|when (?:do|will) (?:quail|"
                            r"ducks) start laying)\s*[?.!]*\s*$", re.I), True),
    ("lay_rate", re.compile(r"^\s*(?:hey mia,? )?how many eggs (?:does|do|will|would|can) (?:a|an|one|\d{1,2}) "
                            r"(?:laying )?(?:ducks?|duck hens?|quail|coturnix|turkeys?|geese|goose|guineas?|guinea fowl|"
                            r"guinea hens?|(?:laying )?hens?|chickens?) (?:lay|give|produce)(?: (?:a|per|each) (?:day|"
                            r"week|month|year))?\s*[?.!]*\s*$|"
                            # a bird's eggs asked by the day (a sweep, 2026-12-02)
                            r"^\s*(?:hey mia,? )?how many (?:duck|quail|chicken|hen|turkey|goose|guinea) eggs (?:(?:does|do|will) "
                            r"(?:a|an|one|\d{1,3}) [a-z ]{3,20}? (?:lay|give) )?(?:a|per|each) (?:day|week|year)\s*[?.!]*\s*$",
                            re.I), True),
    ("hatch_days", re.compile(r"^\s*(?:hey mia,? )?(?:how long (?:does it take |do |does |will )?(?:for )?(?:an? |the |"
                              r"my )?(?:chicken |duck |turkey |goose |geese |quail |guinea |muscovy |bobwhite )?eggs? "
                              r"(?:take )?(?:to )?hatch|how many days (?:do|does|for|until) (?:an? |the |my )?(?:chicken |"
                              r"duck |turkey |goose |geese |quail |guinea |muscovy )?eggs? (?:take )?(?:to )?hatch|how "
                              r"long (?:do|does) (?:chicken|duck|turkey|goose|quail|guinea) eggs take|"
                              # the bird as the subject (a sweep, 2026-12-01): "how long do ducks take to hatch?"
                              r"how long (?:do|does|will) (?:it take )?(?:for )?(?:ducks?|ducklings?|chickens?|chicks?|"
                              r"turkeys?|poults?|geese|goose|goslings?|quail|guineas?|keets?) (?:eggs )?(?:take )?(?:to )?"
                              r"hatch|"
                              # the hatch's other questions (a sweep, 2026-12-02: each went to the model): eggs to set
                              # for so many hens, how long eggs keep before setting, the incubator's heat and humidity
                              r"how many (?:fertile |hatching )?eggs (?:do|should|would|will) (?:i|we) (?:need to |have to )?"
                              r"(?:hatch|set|incubate) (?:to get|for) (?:[1-9]\d{0,2}|a dozen|a few) (?:hens|pullets|"
                              r"laying hens|layers)|"
                              # eggs to hatch only when said so: "how do I store eggs?" is eggs to eat, the fridge's
                              # (the review: this answer's "never the fridge" had reached them)
                              r"how long can (?:fertile|hatching) eggs (?:sit|wait|be stored|keep|be kept)(?: before "
                              r"(?:incubating|incubation|setting|hatching)(?: them)?)?|how long can eggs (?:sit|wait|be "
                              r"stored|keep|be kept) before (?:incubating|incubation|setting|hatching)(?: them)?|how "
                              r"(?:do|should) (?:i|we) store (?:fertile|hatching) eggs(?: before (?:incubating|incubation|"
                              r"setting)(?: them)?)?|how (?:do|should) (?:i|we) store eggs before (?:incubating|incubation|"
                              r"setting)(?: them)?|"
                              r"what (?:temperature|temp|humidity) (?:for|should) (?:an|my|the) incubator(?: be)?|"
                              r"what (?:temperature|temp|humidity) (?:do|should) (?:i|we) (?:set|keep|run) (?:an|my|the) "
                              r"incubator(?: at)?|(?:incubator|incubation) (?:temperature|temp|humidity)|"
                              # the incubator as the subject (a sweep, 2026-12-03: it went to the model)
                              r"what(?:'s| is| should be) (?:the|my|an) incubator'?s? (?:temperature|temp|humidity)(?: "
                              r"(?:be|supposed to be|set at|set to))?)\s*[?.!]*\s*$",
                              re.I), True),
    # never cooked, prepared or fresh-only food: potato salad or green onions are never a root cellar's months
    ("store_life", re.compile(r"^(?:"
                              # fresh eggs, washed or not (a sweep, 2026-12-01: it went to the model); never a dish
                              # of them, hatching or laying
                              r"(?=.*\beggs?\b)(?=.*\b(?:keep|last|good|store|stored|stay|refrigerat\w*|counter|fridge|"
                              r"unwashed|washed)\b)(?!.*\b(?:salad|boiled|deviled|cooked|scrambled|pickled|frozen|dish|"
                              r"casserole|quiche|batter|dough|leftovers?|hatch\w*|incubat\w*|lay|laying|laid|hens?|"
                              r"chicks?|freeze)\b)\s*(?:hey mia,? )?how long (?:do|does|will|can|should|are|is) "
                              r"[^?]{0,40}|"
                              r"(?!.*\b(?:food|pantry|water|batter(?:y|ies)|fuel|propane|feed|gas|money|savings|wood|"
                              r"firewood|hay|salad|mashed|cooked|baked|fried|roasted|soup|pie|juice|cider|sauce|"
                              r"leftovers?|summer squash|zucchini|green onions?|scallions?|fridge|freezer|frozen|canned|"
                              r"jars?|sliced|cut|peeled|dried|dehydrated|freeze[- ]?dried)\b)\s*(?:hey mia,? )?(?:how long (?:can|will|do|does|should) (?:i |we )?(?:store|keep) "
                              r"(?:my |the |our )?[a-z ]{3,25}?(?: in (?:the |a |my |our )?(?:root cellar|cellar|basement|garage|"
                              r"storage))?|how long (?:do|does|will) (?:my |the |our )?[a-z ]{3,25}? (?:keep|last|store)"
                              r"(?: in (?:the |a |my |our )?(?:root cellar|cellar|basement|storage))?))\s*[?.!]*\s*$", re.I), True),
    # meat from an animal, smoking a cut, hanging a carcass (core/butchering; a sweep, 2026-12-01: the model had them)
    ("meat_yield", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:meat|beef|pork|venison|lamb|chevon) (?:will|would|do|does|"
                              r"can|could) (?:i|we|you)? ?(?:get|take home|end up with|have)? ?(?:from|out of|off) (?:a|an|"
                              r"one|my|the|our|\d{1,3}|two|three|four|five) [^?]{0,30}?|how much (?:meat|beef|pork|"
                              r"venison) (?:from|out of|off|is (?:on|in)) (?:a|an|one|my|the|our|\d{1,3}|two|three|four|"
                              r"five) [^?]{0,30}?|what(?:'s| is| will be) the hanging weight (?:of|on|for) (?:a|an|my|the|"
                              r"our) [^?]{0,30}?|how much meat (?:do|does|will) (?:a|an|\d{1,3}) [^?]{0,30}? (?:give|make|"
                              r"yield|dress out))\s*[?.!]*\s*$", re.I), True),
    ("smoke_time", re.compile(r"^\s*(?:hey mia,? )?(?:how long (?:do|should|does it take to|to|will it take to) (?:i |we )?"
                              r"smoke (?:a|an|my|the|some|\d{1,2}(?:\.\d+)? ?(?:lb|lbs|pound|pounds?)) [^?]{0,40}?|how long "
                              r"(?:does|do|will) (?:a|an|my|the) [^?]{0,40}? take (?:to smoke|on the smoker|in the "
                              r"smoker)|what temp(?:erature)? (?:do i|should i|to) smoke (?:a|an|my|the) [^?]{0,40}? at|"
                              # the wood for it (a sweep, 2026-12-01: it went to the model)
                              r"what(?:'s| is| are) (?:the )?best (?:wood|woods) (?:for|to) smok\w*(?: (?:a |an |my |the "
                              r"|some )?[^?]{0,40}?)?|what (?:kind of )?wood (?:should|do|can) (?:i|we) (?:use (?:to|for) )?"
                              r"smok\w* (?:a |an |my |the |some )?[^?]{0,40}?(?: with)?)"
                              r"\s*[?.!]*\s*$", re.I), True),
    ("hang_time", re.compile(r"^\s*(?:hey mia,? )?(?:how long (?:should|do|can|does|to) (?:i |we )?(?:let )?(?:a|an|my|the|"
                             r"our) (?:deer|buck|doe|elk|venison|beef|steer|lamb|sheep|goat|hog|pig|carcass|turkey|"
                             r"chickens?|birds?) (?:hang|age)|how long (?:should|do|can|to) (?:i |we )?(?:hang|"
                             r"age) (?:a|an|my|the|our) (?:deer|buck|doe|elk|venison|beef|steer|lamb|sheep|goat|hog|pig|"
                             r"carcass))\s*[?.!]*\s*$", re.I), True),
    # a crop's spacing, when to prune a fruit tree, a firewood's heat and weight (a sweep, 2026-12-01: the model's)
    ("crop_spacing", re.compile(r"^\s*(?:hey mia,? )?(?:how far apart (?:should|do|can) (?:i|we) (?:plant|space|put|set|sow) "
                                r"(?:my |the |our )?[a-z ,]{3,40}?|how (?:close|far apart) (?:can|should|do) (?:i|we) "
                                r"(?:plant|space) (?:my |the |our )?[a-z ,]{3,40}?|what(?:'s| is) the (?:spacing|plant "
                                r"spacing) (?:for|of) (?:my |the )?[a-z ,]{3,40}?|how (?:much|far) apart (?:do|should) "
                                r"[a-z ,]{3,40}? (?:go|be|need to be))(?: (?:apart|plants))?\s*[?.!]*\s*$", re.I), True),
    ("prune_when", re.compile(r"^\s*(?:hey mia,? )?(?:when (?:should|do|can) (?:i|we) prune (?:my |the |our )?[a-z ]{3,30}?"
                              r"(?:trees?)?|when(?:'s| is) the (?:best )?time to prune (?:my |the |our )?[a-z ]{3,30}?"
                              r"(?:trees?)?|how (?:and when|do i|should i) prune (?:my |the |our )?[a-z ]{3,30}? trees?|"
                              r"how (?:and when |do i |should i |do you )?prune (?:my |the |our )?(?:raspberr\w*|"
                              r"blackberr\w*|brambles?)(?: canes| bushes| plants)?)"
                              r"\s*[?.!]*\s*$", re.I), True),
    ("firewood_species", re.compile(r"^\s*(?:hey mia,? )?(?:how many btus? (?:are |is )?(?:in|from) (?:a |one )?(?:cord of "
                                    r")?[a-z ]{3,25}?|how much (?:does|do) (?:a |one )?(?:cord|face cord) of (?:seasoned "
                                    r"|green )?[a-z ]{2,25}? weigh|what(?:'s| is| are) (?:the )?best (?:fire ?wood|wood to "
                                    r"burn|wood for (?:heating|a wood stove|burning)|fire ?wood (?:to burn|for (?:heating|a wood stove|burning)))|is [a-z ]{3,25}? (?:good|bad|ok|okay) "
                                    r"(?:fire ?wood|to burn|for (?:firewood|burning|heating))|which (?:wood|firewood) "
                                    r"(?:burns|gives) (?:the )?(?:hottest|longest|most heat)|"
                                    # seasoning it (a sweep, 2026-12-01: it went to the model)
                                    r"how long (?:does it take |do (?:i|you) need |should (?:i|you) |will it take |to )?"
                                    r"(?:to )?(?:season|dry|cure)(?: out)? (?:my |the )?(?:fire ?wood|wood|[a-z ]{3,20}? ?(?:fire ?)?"
                                    r"wood|oak|maple|ash|hickory|cherry|birch|pine)|how long (?:does|do|should|will) (?:my |the )?"
                                    r"(?:fire ?wood|wood|[a-z ]{3,20}? (?:fire ?)?wood|oak|maple|ash|hickory|birch|pine) "
                                    r"(?:need to |have to |take to )?(?:season|dry|cure)(?: out)?)\s*[?.!]*\s*$", re.I), True),
    # buy a tool or rent it, and his savings rate (a sweep, 2026-12-01: the first had been the finds for his projects,
    # the second the model's); "how much could I save growing my own vegetables?" buy or grow's
    ("buy_or_rent", re.compile(r"^(?!.*\b(?:grow|growing|food|vegetables|veggies|produce|eggs|meat|house|home|car|truck)\b)"
                               r"\s*(?:hey mia,? )?(?:should (?:i|we) (?:buy|rent) (?:or (?:buy|rent) )?(?:a|an|the|my|one)? ?"
                               r"[^?]{2,40}?(?: or (?:buy|rent)(?: (?:one|it))?)?|is it (?:worth|cheaper|better) "
                               r"(?:buying|to buy|renting|to rent) (?:a|an|the|my)? ?[^?]{2,40}?|(?:buy|rent) or (?:buy|rent) "
                               r"(?:a|an|the|my)? ?[^?]{2,40}?)(?:[,;] [^?]{0,120})?\s*[?.!]*\s*$", re.I), True),
    ("savings_rate", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:my|our) savings rate|how much (?:of what i make |of "
                                r"my (?:pay|income) )?am i (?:saving|keeping)|what percent(?:age)? (?:of my (?:pay|income) "
                                r")?(?:am i|do i) sav(?:e|ing))(?: (?:this|last) (?:month|year)| so far(?: this year)?)?"
                                r"\s*[?.!]*\s*$", re.I), True),
    # the pieces a board gives (a sweep, 2026-12-01: "how many cutting boards can I make from an 8 foot board?")
    # the workshop's sums in his words (a sweep of making things, 2026-12-01: each went to the model): a board's board
    # feet ("a 2x6x8"), never a log's (log_board_feet); paint and stain; candle wax; a cutting board's finish
    ("calculate_board_feet", re.compile(r"^(?!.*\blogs?\b)(?=.*\d\s*(?:x|by)\s*\d)\s*(?:hey mia,? )?(?:how many board "
                                        r"(?:feet|foot)|board feet) (?:are |is |would be )?(?:in|for) [^?]{3,40}?"
                                        r"\s*[?.!]*\s*$", re.I), True),
    ("paint_needed", re.compile(r"^(?=.*\b(?:room|rooms|walls?|bedroom|kitchen|bathroom|living room|office|fence|deck)\b)"
                                r"\s*(?:hey mia,? )?(?:how (?:much|many gallons of) (?:paint|stain)(?: (?:do|will|would) (?:i|"
                                r"we) need)? (?:for|to (?:paint|stain|cover|do)) [^?]{3,60}?)\s*[?.!]*\s*$", re.I), True),
    ("candle_wax", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:soy |bees|paraffin |coconut )?wax (?:(?:do|will|would) "
                              r"(?:i|we) need )?(?:for|to make|to pour) [^?]{0,40}?\bcandles?\b[^?]{0,20}?)\s*[?.!]*\s*$",
                              re.I), True),
    ("food_safe_finish", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:the |a )?(?:best |good |safe |food[- ]safe )?"
                                    r"(?:finish|oil) (?:for|to use on) (?:a |my |the )?(?:cutting boards?|butcher block|"
                                    r"chopping boards?|wooden (?:spoons?|bowls?|utensils?))|what (?:finish|oil) (?:should|do|"
                                    r"can) (?:i|we) (?:use|put) on (?:a |my |the )?(?:cutting boards?|butcher block|chopping "
                                    r"boards?|wooden (?:spoons?|bowls?|utensils?))|how (?:do|should) (?:i|we) (?:finish|oil|"
                                    r"seal) (?:a |my |the )?(?:cutting boards?|butcher block|chopping boards?))\s*[?.!]*\s*$",
                                    re.I), False),
    ("two_stroke_mix", re.compile(r"^\s*(?:hey mia,? )?(?=[^?]*(?:\b\d{2,3}\s*(?::|to)\s*1\b|\btwo[- ]?stroke|\b2[- ]?"
                                  r"(?:stroke|cycle)\b|\bpremix|\b(?:gas|fuel) mix|\bmix(?:ture)?(?: ratio)?\b[^?]*\b(?:chain "
                                  r"?saws?|trimmers?|weed ?(?:eater|wacker|whacker)s?|(?:leaf )?blowers?|edgers?|engines?|gas|"
                                  r"fuel)\b))(?![^?]*\b(?:nectar|bleach|epoxy|concrete|mortar|"
                                  r"fertili[sz]\w*|resin|paint|thinset|grout|formula|vinegar|sugar|syrup|cleaner|feed)\b)(?:how (?:much|many "
                                  r"(?:oz|ounces|ml)(?: of)?) (?:(?:2|two)[- ]?(?:stroke|cycle) |mix )?oil|what(?:'s| is) the "
                                  r"(?:mix(?:ture)?|ratio|fuel mix|gas mix|mix ratio)|what (?:mix(?:ture)?|ratio))(?: [^?]{0,60}?)?"
                                  r"\s*[?.!]*\s*$", re.I), True),
    ("wire_for_amps", re.compile(r"^(?![^?]*\b(?:cars?|trucks?|vehicles?|automotive|boats?|rvs?|campers?|trailers?|"
                                 r"(?:12|24|48) ?v(?:olts?)?|fuses?|dc|solar panels?|batter(?:y|ies))\b)\s*(?:hey mia,? )?"
                                 r"(?:what (?:size|gauge|kind of|awg) (?:of )?(?:copper |aluminum |aluminium )?wire|what wire "
                                 r"size|how (?:big|thick|heavy) (?:of )?(?:a )?wire)(?: (?:do|should|would) (?:i|we) (?:need|use|"
                                 r"run))? (?:for|on|to run) (?:an? |my |the )?\d{2,3}\s*-?\s*(?:amps?|a)\b[^?]{0,40}?"
                                 r"\s*[?.!]*\s*$", re.I), True),
    # improvising water from salvaged parts (core/improvise, DEC-0310): a pump he has and a source, or a ram pump,
    # only when core/improvise answers; before water_rule so "a pump for my well" with a part named is this
    # what he could build with what he's got (core/junk_pile, DEC-0310): his parts, named or in his inventory, matched to
    # the salvage builds; only for two parts or more, or his junk, scrap or what he's got (one part is salvage_part's)
    ("salvage_from_parts", re.compile(r"^\s*(?:hey mia,? )?(?:(?:i|we)(?:'ve| have)?(?: got)? [^?]{3,200}?[,.;:]?\s+)?(?:so )?"
                                      r"what (?:can|could) (?:i|we) (?:build|make|rig(?: up)?|do)(?: (?:with|from|out "
                                      r"of) (?:all )?(?:this|that|these|those|them|it|all that|[^?]{0,60}\b(?:junk|salvage|"
                                      r"spare parts|parts pile|scrap(?!\s+(?:wood|lumber|boards?|plywood|pallets?|"
                                      r"fabric|cloth|yarn|paper|leather|quilt\w*|food|meat)\b))\b[^?]{0,40}|[^?]{2,80}(?:,| and )[^?]{2,80}))?"
                                      r"\s*[?.!]*\s*$", re.I), True),
    ("rig_water", re.compile(r"(?:\b(?:truck|car|engine|coolant|rv|camper|boat|12 ?v(?:olt)?|sump|pool|washing machine|"
                             r"washer|pitcher|hand|fuel|diaphragm|jet|well|submersible) (?:water )?pumps?\b[^?]{0,140}"
                             r"\b(?:wells?|ponds?|creek|stream|spring|cistern|lake|river|rain|water)\b|\b(?:wells?|ponds?|"
                             r"creek|stream|spring|cistern|lake|river)\b[^?]{0,140}\b(?:truck|car|engine|coolant|rv|"
                             r"camper|sump|pool|washing machine|pitcher|fuel|diaphragm) (?:water )?pumps?\b|\bram pumps?\b|"
                             r"\bpump water (?:from|out of|up)\b[^?]{0,80}\b(?:with|using)\b|\bwater pump (?:out of|off|"
                             r"from) (?:an? |my |the |that |old )*(?:truck|car|engine|pickup|van|tractor)\b[^?]{0,140}"
                             r"\b(?:wells?|ponds?|creek|stream|spring|cistern|lake|river|rain|water)\b)[^?]{0,160}"
                             r"\s*[?.!]*\s*$", re.I), True),
    # the same job said in two sentences ("can I use its water pump for my well? the water is 25 ft down"), and water
    # with no power ("how do I pump water uphill without electricity?"), only when core/improvise answers
    ("rig_water", re.compile(r"^(?=[^?]{0,200}\?\s*\S)(?=.{0,320}$)(?=.*\b(?:ram pumps?|pumps?)\b)(?=.*\b(?:wells?|creek|"
                             r"ponds?|stream|spring|cistern)\b).*$", re.I), True),
    ("rig_water", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can|could|would|should) (?:i|we) (?:get|pump|lift|move|bring) "
                             r"water\b[^?]{0,60}\b(?:with no|without(?: any)?) (?:power|electricity)\s*[?.!]*\s*$", re.I),
     True),
    # a homemade wind turbine from salvaged parts (core/improvise.rig_wind, DEC-0310 S3), only when it answers: building
    # or rigging one, never what a bought turbine makes (wind_power's)
    ("rig_wind", re.compile(r"^(?![^?]*\bhow much\b)(?=[^?]*\b(?:build|building|make|making|rig|use|using|could|can|would|have|got|"
                            r"how (?:big|long|wide|large|tall|high)|windy enough)\b)[^?]{0,120}"
                            r"\b(?:wind ?(?:mill|turbine|generator|charger)s?|windmills?)\b[^?]{0,160}\s*[?.!]*\s*$",
                            re.I), True),
    # hot water from the sun out of salvaged parts (core/solar_heat.rig_hot_water, DEC-0310 S5), only when it answers
    ("rig_hot_water", re.compile(r"^(?![^?]*\bhow much\b)[^?]{0,160}\b(?:solar (?:water )?heat(?:er|ing)|batch (?:water )?"
                                 r"heater|solar shower|(?:hot|warm) water from the sun|heat(?:ing)? (?:my |the |some )?"
                                 r"water with (?:the )?sun)\b[^?]{0,160}\s*[?.!]*\s*$", re.I), True),
    # bicycles, carts and wheelbarrows (a bicycle and cart sweep, 2026-12-12: 37 of 40 went to the model); here,
    # ahead of rig_pedal, which takes any sentence with a bike in it; core/equipment_rules decides (`BIKE` first)
    ("equipment_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) (?:fix|repair) a flat (?:bike|bicycle) tire|how (?:do|can|should) (?:i|we|you) patch a (?:bike |bicycle )?(?:inner )?tube"
        r"|how much air should (?:be in|i put in) (?:my |the )?(?:bike|bicycle) tires?|what (?:psi|pressure) should (?:my |the )?(?:bike|bicycle) tires? be"
        r"|how (?:do|can|should) (?:i|we|you) adjust (?:my |the )?(?:bike|bicycle) brakes|why do (?:my |the )?(?:bike|bicycle) brakes squeak|how (?:do|can|should) (?:i|we|you) replace (?:my |the )?(?:bike|bicycle) brake pads"
        r"|how (?:do|can|should) (?:i|we|you) adjust (?:a |my |the )?(?:bike |bicycle )?(?:rear |front )?derailleur|why does (?:my |the )?(?:bike|bicycle) chain keep (?:falling|coming) off"
        r"|how (?:do|can|should) (?:i|we|you) (?:clean|replace) (?:a |my |the )?(?:bike|bicycle) chain|how often should (?:i|we|you) (?:oil|lube) (?:my |the |a )?(?:bike|bicycle) chain"
        r"|how (?:do|can) (?:i|we|you) (?:know|tell) if (?:my |the |a )?(?:bike|bicycle) chain is (?:worn|stretched)|how (?:do|can|should) (?:i|we|you) true (?:a |my |the )?(?:bike |bicycle )?wheel"
        r"|how (?:do|can|should) (?:i|we|you) (?:fix|replace) a broken (?:bike |bicycle )?spoke|how (?:do|can|should) (?:i|we|you) (?:fix|straighten) a bent (?:bike|bicycle) (?:rim|wheel)"
        r"|how (?:do|can|should) (?:i|we|you) (?:raise|lower|adjust) (?:my |the |a )?(?:bike|bicycle) (?:seat|saddle)|what size (?:bike|bicycle) do (?:i|we) need"
        r"|how (?:do|can|should) (?:i|we|you) fix a (?:squeaky|creaky) (?:bike|bicycle)|how (?:do|can|should) (?:i|we|you) (?:put|get) (?:a |the )?(?:bike |bicycle )?tire back on (?:the )?rim"
        r"|how (?:do|can|should) (?:i|we|you) (?:make|build) a (?:bike|bicycle) trailer|how much (?:can|will) a (?:bike|bicycle) trailer (?:carry|hold|pull)"
        r"|how (?:do|can|should) (?:i|we|you) (?:fix|replace) (?:a |the |my )?(?:bike |bicycle )?(?:tire|tube) valve|what tools do (?:i|we) need to (?:fix|repair|work on) (?:a |my )?(?:bike|bicycle)"
        r"|how (?:do|can|should) (?:i|we|you) store (?:a |my |the )?(?:bike|bicycle) for (?:the )?winter|how (?:do|can|should) (?:i|we|you) ride (?:a |my )?(?:bike|bicycle) in (?:the )?(?:snow|ice)"
        r"|how (?:do|can|should) (?:i|we|you) carry (?:groceries|shopping) on (?:a |my )?(?:bike|bicycle)|how (?:do|can|should) (?:i|we|you) lock (?:a |my )?(?:bike|bicycle)(?: so it won'?t get stolen)?"
        r"|how (?:do|can|should) (?:i|we|you) replace (?:a |the |my )?wheelbarrow (?:tire|wheel|handle)|why won'?t (?:my |the )?wheelbarrow tire hold air"
        r"|should (?:i|we) get a flat[- ]free wheelbarrow tire|how (?:do|can|should) (?:i|we|you) fix a rusty wheelbarrow|how (?:do|can|should) (?:i|we|you) load a wheelbarrow"
        r"|how (?:do|can|should) (?:i|we|you) (?:make|build) a (?:garden|hand|yard) cart|how (?:do|can|should) (?:i|we|you) grease a (?:wheel )?bearing on (?:a |my |the )?(?:cart|wagon|wheelbarrow)"
        r"|how (?:do|can|should) (?:i|we|you) (?:fix|repair) a wagon wheel"
        r")\s*[?.!]*\s*$", re.I), True),
    # electricity from a bicycle and a salvaged generator (core/pedal_power.rig_pedal, DEC-0310 S5), only when it answers
    ("rig_pedal", re.compile(r"^(?![^?]*\bhow much\b(?![^?]*\b(?:(?:from|by) )?pedal))[^?]{0,160}\b(?:pedal|pedall?ing|bike|bicycle)\b[^?]{0,160}\s*[?.!]*\s*$",
                             re.I), True),
    # a rocket cookstove from salvage (core/rocket_stove.rig_rocket, DEC-0310 S5), only when it answers: making one, never
    # what one is or one indoors (offgrid_rule's)
    ("rig_rocket", re.compile(r"^[^?]{0,160}\brocket (?:cook ?)?stoves?\b[^?]{0,160}\s*[?.!]*\s*$", re.I), True),
    # a root cellar from salvage (core/root_cellar.rig_cellar, DEC-0310 S5), only when it answers: making or using one, or
    # keeping crops through the winter without power (keep_said); never buying a kit or what one is
    ("rig_cellar", re.compile(r"^[^?]{0,160}\b(?:root ?cellars?|bur(?:y|ied|ying)\b[^?]{0,40}\b(?:drum|barrel|trash ?can|"
                              r"garbage can|freezer|fridge|refrigerator)|(?:in-?ground|underground) (?:food |vegetable )?"
                              r"storage|"
                              # keeping crops without power (a root cellar sweep, 2026-12-11): what goes in one, two
                              # crops together, all winter or underground, sprouting potatoes; gated by keep_said
                              r"(?:stored|kept) together|all winter|through the winter|without (?:a )?"
                              r"(?:fridge|refrigerator|basement)|underground|potatoes (?:are |keep )?sprout\w*|"
                              # potatoes after digging, cured first (a field sweep, 2026-12-11)
                              r"(?:store|keep|cure) (?:my |the |our )?potatoes (?:after|once)|cure potatoes)\b[^?]{0,160}"
                              r"\s*[?.!]*\s*$", re.I), True),
    # a solar food dryer from salvage (core/solar_dryer.rig_dryer, DEC-0310 S5), only when it answers: making or using one,
    # never buying one or what one is
    ("rig_dryer", re.compile(r"^[^?]{0,160}\b(?:(?:solar|sun) (?:food )?(?:dryer|drier|dehydrator|drying box)s?|"
                             r"(?:home ?made|diy|scrap) (?:food )?(?:dryer|drier|dehydrator)s?|food (?:dryer|drier|"
                             r"dehydrator)s?|dry\w* [^?]{0,40}\b(?:the sun|without (?:electricity|power)))\b[^?]{0,160}"
                             r"\s*[?.!]*\s*$", re.I), True),
    # a gravity sand filter from a drum or a bucket (core/water_filter.rig_filter, DEC-0310 S5), only when it answers
    ("rig_filter", re.compile(r"^[^?]{0,160}\b(?:filters?|filtering)\b[^?]{0,160}\s*[?.!]*\s*$", re.I), True),
    # a greenhouse built from old windows is a whole build, not one part (a greenhouse and season sweep, 2026-12-12:
    # it had got a sliding glass door's panel); core/crop_growing decides (`COVER`)
    ("grow_rule", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|can|should) (?:i|we|you) (?:build|make) a greenhouse "
                             r"(?:from|out of|with) (?:old|salvaged|recycled|reclaimed) windows)\s*[?.!]*\s*$", re.I), True),
    # what a salvaged part is and can do (core/salvage_parts via core/improvise), only for a part it knows
    ("salvage_part", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:can|could) (?:i|we) (?:do|make|build|use|rig)(?: up)? "
                                r"(?:with|from|out of)|what (?:is|'s) (?:an? |the )?[^?]{0,30}\b(?:good for|useful for)|is "
                                r"(?:an? |my |the |this )?[^?]{0,40}\bgood for anything)\b[^?]{0,50}\b(?:pumps?|motors?|"
                                r"engines?|batter(?:y|ies)|barrels?|drums?|totes?|radiators?|water heaters?|hoses?|bikes?|"
                                r"bicycles?|treadmills?|microwaves?|compressors?|satellite dish(?:es)?|dish(?:es)?|solar panels?|panels?|18650s?|"
                                r"cells?|starter motors?|transformers?)\b[^?]{0,60}\s*[?.!]*\s*$", re.I), True),
    # the part first: "what can I use laptop batteries for?", "is an old satellite dish good for anything?"
    ("salvage_part", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:can|could) (?:i|we) use|is|are) (?:an? |my |the |this |"
                                r"these |old |some |used )*[^?]{0,30}\b(?:pumps?|motors?|engines?|batter(?:y|ies)|"
                                r"barrels?|drums?|radiators?|water heaters?|treadmills?|microwaves?(?: ovens?)?|"
                                r"compressors?|satellite dish(?:es)?|solar panels?|18650s?|lithium cells?|transformers?)"
                                r"\s+(?:for|good for anything|any good|worth keeping|useful for anything)\s*[?.!]*\s*$",
                                re.I), True),
    # a part asked about another way: cutting one open, using one for something, or one he has and asks what it's for
    # (a sweep, 2026-12-10; "I have" only with "what can I use…", so "I paid the bill… new battery" stays a job)
    ("salvage_part", re.compile(r"^\s*(?:hey mia,? )?(?:is it safe to (?:cut|open|drill|weld|take apart)(?: open| up| apart| "
                                r"into)?|(?:what )?can (?:i|we) (?:use|do with|make (?:out of|from))|how (?:many volts|many rpm|fast|much "
                                r"(?:speed|rpm)) (?:does|do|should|must|would) (?:an? |my |the |old )?|how (?:do|can|could|would|should) "
                                r"(?:i|we) (?:make|build|wire|set up)[^?]{0,40}\b(?:out of|from|with)|(?:i|we)(?:'ve| have)(?: got)?"
                                r"(?=[^?]{0,120}\bwhat (?:can|could|should) (?:i|we) (?:use|do|make|build)))\b[^?]{0,80}\b(?:pumps?|motors?|"
                                r"batter(?:y|ies)|barrels?|drums?|totes?|ibcs?|radiators?|water heaters?|treadmills?|"
                                r"washing machines?|microwaves?|compressors?|satellite dish(?:es)?|solar panels?|18650s?|"
                                r"lithium cells?|propane (?:tanks?|bottles?|cylinders?)|transformers?|alternators?|"
                                # the root cellar's and the dryer's parts (2026-12-11: "I have an old freezer that
                                # doesn't work, what can I do with it" had gone to the model)
                                r"freezers?|fridges?|refrigerators?|sliding glass doors?|old windows?|pallets?|"
                                r"window screens?|roofing tin|corrugated (?:metal|tin|roofing))\b"
                                r"[^?]{0,80}\s*[?.!]*\s*$", re.I), True),
    # a well's and a house's water system (core/water_system, a sweep 2026-12-02), only for a figure its table has
    ("water_rule", re.compile(r"^\s*(?:hey mia,? )?(?:what size (?:pressure tank|pipe|water line|pump)[^?]{0,50}?|how big (?:a |of a )?"
                              r"(?:pressure tank|pump|pipe)[^?]{0,50}?|what should (?:my|the) (?:well )?pressure switch be set (?:at|"
                              r"to)|what (?:psi|pressure) should (?:my|the) (?:well|pressure tank|pressure switch)[^?]{0,30}?|how "
                              r"many gallons (?:per|a) minute (?:does|do) (?:my|a|the) (?:house|home|household) need|how (?:do|"
                              r"should|can) (?:i|we) (?:shock|chlorinate|disinfect) (?:my|the|our|a) well|how often should (?:i|"
                              r"we) test (?:my|the|our) well(?: water)?|how much water does (?:a|my|the) (?:garden )?hose put "
                              r"out|how (?:do|can) (?:i|we) (?:make|get) (?:my|the|our) water pressure (?:better|higher|"
                              r"stronger)|"
                              # the bleach for a well and how to test it, asked other ways (a sweep, 2026-12-03)
                              r"how much bleach (?:do (?:i|we) (?:need|use) )?(?:to|for) (?:shock|disinfect|chlorinate|"
                              r"shocking|disinfecting|chlorinating) (?:a|my|the|our) well|how (?:do|can|should) (?:i|we) "
                              r"(?:test|get) (?:my|the|our) well(?: water)?(?: tested)?|"
                              r"how (?:do|can) (?:i|we) (?:improve|increase|fix) (?:my|the|our) (?:low )?water "
                              r"pressure|why is (?:my|the|our) water pressure (?:so )?(?:low|weak|bad))\s*[?.!]*\s*$", re.I), True),
    # the garden's troubles (core/garden_trouble, a sweep 2026-12-02), only for one its table names
    # remedies and the garden's helpers (a pest sweep, 2026-12-11: they went to the model); garden_trouble decides
    ("garden_trouble", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                  r"how (?:do|can|should) (?:i|we|you) (?:make|mix) (?:a )?neem(?: oil)? spray|how (?:do|can|should) (?:i|we|you) use neem(?: oil)?"
                                  r"|is (?:food grade )?diatomaceous earth safe(?: for [^?]{3,30})?"
                                  r"|how (?:do|can|should) (?:i|we|you) use (?:bt|bacillus thuringiensis)"
                                  r"|what is (?:damping[- ]off|companion planting for (?:pests|bugs))"
                                  r"|how (?:do|can|should) (?:i|we|you) attract (?:beneficial|good) (?:insects|bugs)"
                                  r"|why won'?t (?:my |the )?(?:squash|zucchini|pumpkins?|cucumbers?|melons?)(?: plants?)? (?:set|make|grow) (?:any )?fruit"
                                  r")\s*[?.!]*\s*$", re.I), True),
    ("garden_trouble", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|can|should) (?:i|we) (?:get rid of|stop|control|kill|keep|deal "
                                  r"with|prevent|treat) [^?]{3,50}?|what(?:'s| is) (?:eating|causing) [^?]{3,50}?|what causes "
                                  r"[^?]{3,40}?|why (?:are|is|do|does) (?:my |the |our )?[^?]{3,50}?|"
                                  # a wilting vine said as it is (a garden sweep, 2026-12-10)
                                  r"(?:my|the|our) (?:squash|zucchini|pumpkin|cucumber|melon)s?(?: plants?| vines?)? (?:are|is|keep) "
                                  r"wilting[^?]{0,30}?)\s*[?.!]*\s*$", re.I), True),
    # a whole-turn sweep, 2026-12-03, each went to the model: the salt to cure meat (core/meat_cure, its weight read
    # or 5 lb said), the eggs over a span (get_eggs reads "this week", "last week", "this month"), and a bank's days
    # a cure word said, any meat; plain salt only for a cured meat that ends his question ("how much salt for
    # sausage?" is its seasoning, core/making_food's: the suite; "salt for ham and bean soup" a dish: the review)
    ("meat_cure", re.compile(r"^\s*(?:hey mia,? )?how much (?:(?:curing salt|pink salt|prague powder|cure #1|cure no\.? 1|"
                             r"nitrite|cure)(?: (?:do|should|would) (?:i|we) (?:need|use))? (?:to|for) (?:cure |curing |dry "
                             r"cure )?[^?]{0,40}?\b(?:bacon|ham|pork belly|belly|sausage|jerky|corned beef|pastrami|brisket|"
                             r"venison|pork|meat)\b[^?]{0,30}|salt(?: (?:do|should|would) (?:i|we) (?:need|use))? (?:to (?:cure|"
                             r"dry cure)|for curing) [^?]{0,40}?\b(?:bacon|ham|pork belly|belly|sausage|jerky|corned beef|"
                             r"pastrami|brisket|venison|pork|meat)\b(?: (?:at home|myself|yourself))?|salt(?: (?:do|should|would) "
                             r"(?:i|we) (?:need|use))? (?:for|on|in) (?:(?:a|an|the|my|our|some|whole|fresh|homemade|"
                             r"home[- ]cured|brine|the brine for|of|\d+(?:\.\d+)?[ -]?(?:lbs?|pounds?|kg|kilos?)|(?:\d+(?:\.\d+)?|"
                             r"a|one|two|five|ten) (?:lbs?|pounds?|kg|kilos?)(?: of)?)\s+){0,4}(?:bacon|ham|pork belly|corned "
                             r"beef|pastrami)(?:\s+(?:and|or)\s+(?:bacon|ham|pork belly|corned beef|pastrami))?)"
                             r"\s*[?.!]*\s*$", re.I), True),
    ("get_eggs", re.compile(r"^\s*(?:hey mia,? )?how many (?:eggs|dozens?(?: of eggs)?) (?:did|have) (?:we|i|they|the hens|the "
                            r"chickens|the girls|my hens|our hens|the flock) (?:get|got|gotten|collect(?:ed)?|gather(?:ed)?|"
                            r"lay|laid|bring in|brought in)(?: in)?(?: (?:this week|today|so far(?: this week| this month)?|"
                            r"this month|last week|last month))?\s*[?.!]*\s*$", re.I), True),
    ("amp_hours_needed", re.compile(r"^\s*(?:hey mia,? )?how (?:many|big a|much) (?:batteries|battery(?: bank)?|battery "
                                    r"storage) (?:do|would|will|should) (?:i|we) (?:need|get|have) (?:for|to (?:get|last|"
                                    r"run)(?: me)?(?: through)?) (?:\d|a |one |two |three |four |five )[^?]{0,40}?\bdays?\b"
                                    r"[^?]{0,30}\s*[?.!]*\s*$", re.I), True),
    # making things (core/making_facts, a sweep 2026-12-02), only when its table has the figure
    # pectin and cheese's time (a whole-turn sweep, 2026-12-03: they went to the model), hard cider and leather
    # saving a crop's seed (a whole-turn sweep, 2026-12-03: it went to the model)
    ("making_rule", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can|should) (?:i|we|you) (?:save|collect|keep) (?:the )?(?:seeds? "
                               r"(?:from|of) (?:my |the |our )?(?:tomato(?:es)?|peppers?|beans?|peas|squash|pumpkins?|"
                               r"cucumbers?|melons?|lettuce)|(?:tomato|pepper|bean|pea|squash|pumpkin|cucumber|melon|"
                               r"lettuce) seeds?)(?: for next year)?\s*[?.!]*\s*$", re.I), True),
    ("making_rule", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|can|should) (?:i|we) make hard cider|how (?:do|can) "
                               r"(?:i|we) make (?:my own )?leather(?: from (?:a |the )?hides?)?|how much pectin (?:for|in|do (?:i|we) (?:need|use) (?:for|in)|per) "
                               r"[^?]{3,40}?|how (?:do|should) (?:i|we) use pectin|how long (?:does|do|will) (?:it take to "
                               r"make |homemade )?(?:a )?(?:cheese|cheddar|mozzarella|ricotta)(?: take(?: to make)?| to "
                               r"make| to age| need to age)?|how long (?:to|should (?:i|we)) age (?:a |my )?(?:cheese|"
                               r"cheddar))\s*[?.!]*\s*$", re.I), True),
    ("making_rule", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:sugar|honey) (?:for|in|to make|do (?:i|you|we) (?:need|use) "
                               r"for) (?:a|one|\d+(?:\.\d+)?|two|three|five|six|ten) (?:gallons?|batch) of (?:wine|mead|"
                               r"cider|hard cider|fruit wine)|how (?:long|many "
                               r"days) (?:does it take to|to|does a|before a) (?:make|start|get) (?:a )?sourdough starter(?: "
                               # how to start one (a whole-turn sweep, 2026-12-03: it went to the model)
                               r"(?:going|ready|takes?))?|how (?:do|can|should|would) (?:i|we|you) (?:start|make|begin) (?:a |"
                               r"my own |your own |an? )?sourdough starter(?: "
                               r"(?:going|ready|takes?))?|how long does (?:a )?sourdough starter take(?: to (?:get going|be "
                               r"ready))?|how (?:do|can|should) (?:i|we) grow (?:shiitake |oyster )?mushrooms on logs|how many "
                               r"(?:plants|seeds) should (?:i|we) save(?: seeds? from)?|how many plants (?:do|should) (?:i|we) "
                               r"save seeds? from|how much (?:bees ?wax|wax) (?:from|does|do|will|can) (?:a|one|my|each) (?:bee )?hives?"
                               r"(?: (?:give|make|produce))?|how much lard (?:from|does|do|will|can) (?:a|one|my|the) (?:\d+ "
                               r"lb )?(?:pig|hog)(?: (?:give|make|produce))?|"
                               # the making sweep's next (2026-12-02: each went to the model)
                               r"how (?:do|can|should) (?:i|you|we) (?:make|render) (?:lard|tallow|charcoal|biochar)|how "
                               r"(?:do|can|should) (?:i|you|we) tan (?:a |an |my )?(?:deer ?(?:hide|skin)|hide|pelt|deerskin|rabbit (?:hide|pelt|skin)|goat ?(?:hide|skin))|how long "
                               r"(?:do|does|should) (?:soy |beeswax |paraffin |homemade )?candles? (?:need to |have to )?(?:cure|"
                               r"set|sit)|how many (?:pounds|lbs?) of tomato(?:es)? (?:for|to make|in|per) (?:a|one) (?:quart|"
                               r"pint|jar) of (?:tomato )?sauce)\s*[?.!]*\s*$", re.I), True),
    # the homestead's weather calls (core/weather_calls, a sweep 2026-12-02)
    # frost or a freeze tonight, covering, killing (a freeze tonight since the ninety-seventh sweep)
    ("frost_tonight", re.compile(r"^\s*(?:hey mia,? )?(?:(?:will|is) it (?:going to |gonna )?(?:frost|freeze)(?: tonight| "
                                 r"overnight)|(?:will|is) it (?:going to |gonna )?frost|is "
                                 r"(?:there|it) (?:a )?(?:frost|freeze) (?:tonight|coming tonight|warning tonight)|(?:should|do) "
                                 r"(?:i|we) (?:need to )?cover (?:my |the |our )?(?:plants|garden|tomatoes|peppers|beds|crops)(?: "
                                 r"tonight)?|is it (?:going to be )?cold enough (?:tonight )?to (?:kill|hurt|frost) (?:my |the )?"
                                 r"(?:plants|garden|tomatoes))\s*[?.!]*\s*$", re.I), True),
    ("next_freeze", re.compile(r"^\s*(?:hey mia,? )?(?:when(?:'s| is| will)? (?:the )?next (?:freeze|frost|hard freeze)(?: be)?|when "
                               r"(?:is|will) it (?:freeze|frost) next)\s*[?.!]*\s*$", re.I), True),
    ("next_rain", re.compile(r"^\s*(?:hey mia,? )?(?:when (?:is it|will it|'s it) (?:going to |gonna )?rain(?: next)?|when(?:'s| is| "
                             r"will)? (?:the )?next rain(?: be)?|is (?:there )?(?:any )?rain (?:coming|in the forecast)(?: this "
                             r"week)?)\s*[?.!]*\s*$", re.I), True),
    ("burn_ok", re.compile(r"^\s*(?:hey mia,? )?(?:is (?:it|today) (?:a )?(?:good|safe|ok|okay) (?:day )?to burn (?:brush|the brush pile|"
                           r"(?:my |the |a )?(?:brush )?pile|leaves|slash)(?: today)?|can (?:i|we) burn (?:brush|the brush "
                           r"pile|(?:my |the |a )?(?:brush )?pile|leaves|slash) today)\s*[?.!]*\s*$", re.I), True),
    ("spray_ok", re.compile(r"^\s*(?:hey mia,? )?(?:is (?:it|today) too windy to spray|is (?:it|today) (?:a )?(?:good|ok|okay) (?:day )?"
                            r"to spray(?: (?:the |my )?(?:garden|weeds|trees|orchard|field|fruit trees))?(?: today)?|can (?:i|we) "
                            r"spray (?:the |my )?(?:garden|weeds|trees|orchard|field|fruit trees) today)\s*[?.!]*\s*$", re.I),
     True),
    ("hens_tonight", re.compile(r"^\s*(?:hey mia,? )?(?:should|do) (?:i|we) (?:need to )?(?:bring|put|keep) (?:the |my |our )?"
                                r"(?:chickens|hens|flock) (?:in|inside)(?: tonight| for the night|(?:,? (?:it'?s|is it) (?:too )?"
                                r"cold))\s*[?.!]*\s*$", re.I), True),
    # the body's figures (core/body_sums, a sweep 2026-12-02); work's burn only for an activity it knows
    ("work_burn", re.compile(r"^\s*(?:hey mia,? )?(?:how many calories (?:does|do|will|would) [^?]{3,60}? burn|how many calories "
                             r"(?:do|does|will|would|did) (?:i|you|a person|we) burn (?:by |when |while |from |in |doing )?"
                             r"[^?]{3,60}?|how many calories (?:in|for|from) (?:an?|one|two|three|four|five|six|\d+(?:\.\d+)?|"
                             r"half an?) (?:hours?|minutes?|mins?)(?: and a half)? of [^?]{3,40}?)\s*[?.!]*\s*$", re.I), True),
    # everyday illness (an illness sweep, 2026-12-10: each went to the model), only these question shapes
    # everyday health, a second round (an everyday-health sweep, 2026-12-11: 22 of 40 went to the model); body_sums decides;
    # stress and overthinking stay hers to talk through, never a table
    ("body_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"how (?:do|can|should) (?:i|we|you) (?:fall asleep|get to sleep) (?:faster|quicker|easier)"
                             r"|why do (?:i|you) (?:keep )?wak(?:e|ing) up (?:at|around) (?:3|three|2|two|4|four)(?: ?am| in the morning)?"
                             r"|how (?:do|can|should) (?:i|we|you) get over a cold (?:faster|quicker)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:lower|reduce) (?:my )?(?:ldl |bad |high )?cholesterol(?: naturally)?"
                             r"|how (?:do|can|should) (?:i|we|you) (?:lower|reduce) (?:my )?(?:high )?blood pressure(?: naturally| without (?:medicine|medication))?"
                             r"|how (?:do|can|should) (?:i|we|you) lose (?:weight|belly fat|some weight)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:stop|quit) snoring"
                             r"|what (?:helps|is good for) (?:lower |upper )?back pain"
                             r"|how (?:do|can|should) (?:i|we|you) (?:fix|improve|correct) (?:my )?posture"
                             r"|how (?:do|can|should) (?:i|we|you) (?:get rid of|get out|remove|take out) (?:a )?splinter"
                             r"|how (?:do|can|should) (?:i|we|you) (?:quit|stop drinking|cut back on|give up) (?:caffeine|coffee)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:quit|stop) (?:drinking )?(?:soda|pop|soft drinks)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:get rid of|remove|take off|get off) (?:a )?tick"
                             r"|when should (?:i|you) worry about a tick bite|should (?:i|you) see a doctor (?:for|after) a tick bite"
                             r"|what helps (?:muscle |leg |calf |night )?cramps|how (?:do|can|should) (?:i|we|you) (?:stop|prevent) (?:muscle |leg |calf )?cramps"
                             r"|what should (?:i|you) eat before (?:a |my )?(?:workout|run|lift|gym)"
                             r"|how (?:do|can|should) (?:i|we|you) stretch (?:my )?(?:tight )?hamstrings"
                             r"|how (?:do|can|should) (?:i|we|you) get rid of dandruff"
                             r"|what should (?:i|we) keep in (?:my |our |the |a )?medicine cabinet"
                             r")\s*[?.!]*\s*$", re.I), True),
    ("body_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"i think i'?m having a panic attack|i'?m having a panic attack|(?:i'?m |i am )?panicking|"
                             r"what(?:'s| is| helps?)(?: good)?(?: with| for)? (?:a |my |the )?(?:panic attack|cold|sore throat|headache|"
                             r"migraine|heartburn|acid reflux|hangover|cough at night|(?:seasonal |pollen )?allergies|hay "
                             r"fever|hiccups)|"
                             r"how (?:do|can) (?:i|you|we) (?:get rid of|stop|cure|get over|treat|help) (?:a |my |the |this )?"
                             r"(?:cold|headache|migraine|sore throat|hiccups|hangover|heartburn|cough(?: at night)?|"
                             r"(?:seasonal )?allergies)(?: at night)?|"
                             r"what (?:temperature|temp|number) is (?:a |considered a )?fever|"
                             r"how long (?:is|are) (?:the |a )?(?:flu|cold|covid) contagious|"
                             r"how long (?:does|do|will) (?:a |the )?cold last|"
                             r"what (?:should|can) (?:i|you|we) eat (?:when|with|after) (?:i have |you have )?(?:a )?stomach "
                             r"(?:bug|flu|virus)|"
                             r"how (?:do|can) (?:i|you) (?:know|tell) if (?:i'?m|i am|you'?re) dehydrated|"
                             r"what are (?:the )?signs of dehydration|"
                             r"how much (?:tylenol|acetaminophen|paracetamol) (?:can|should) (?:i|you|a person) take(?: in a "
                             r"day)?|"
                             r"can (?:i|you) take (?:ibuprofen|advil|motrin) (?:and|with) (?:tylenol|acetaminophen)(?: "
                             r"together)?|can (?:i|you) take (?:tylenol|acetaminophen) (?:and|with) (?:ibuprofen|advil|"
                             r"motrin)(?: together)?|"
                             r"how (?:do|can) (?:i|you) (?:know|tell) if (?:it'?s|i have|you have) strep(?: throat)?|"
                             r"when should (?:i|you) (?:go to|see|call) (?:the |a )?(?:doctor|er|urgent care) (?:for|about) "
                             r"(?:a )?fever|"
                             r"how (?:do|can) (?:i|you) (?:unclog|pop|unplug|clear) (?:my |your )?ears)"
                             r"\s*[?.!]*\s*$", re.I), True),
    ("body_rule", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:water|fluid) (?:should|do) (?:i|you|a person|we) (?:drink|need)"
                             r"(?: (?:a|per|each|every) day)?(?: (?:in the heat|working outside|when it'?s hot))?|how much sleep "
                             r"(?:do|should) (?:i|you|a person|adults?|we) (?:need|get)|how many hours of sleep (?:do|should) "
                             r"(?:i|you|adults?|we) (?:need|get)|how often should (?:i|you|we) (?:work ?out|exercise|train)|how "
                             r"much (?:exercise|working out) (?:do|should) (?:i|you|we) (?:need|get|do)(?: (?:a|per) week)?|how "
                             r"much (?:exercise|working out) (?:is|do i need|should i do)(?: enough)?|"
                             # the body's next (a sweep, 2026-12-02: each went to the model)
                             r"what(?:'s| is) (?:a |the )?(?:normal|healthy|good|ideal) (?:resting )?(?:heart ?rate|blood "
                             r"pressure)(?: for (?:a |an )?(?:man|woman|adult|my age|(?:1[89]|[2-9]\d|1[01]\d) year old))?|what (?:should|is) (?:my|a|"
                             r"the) (?:resting )?(?:heart ?rate|blood pressure) (?:be|supposed to be)|how many steps (?:a|per|each) "
                             r"day(?: should (?:i|you|we) (?:walk|take|get|do))?|how many steps should (?:i|you|we) (?:walk|take|"
                             r"get|do)(?: (?:a|per|each) day)?|how long should (?:i|you|we) rest between sets|how many (?:push "
                             r"?-?ups|pull ?-?ups|sit ?-?ups|squats) should (?:i|you|we) do(?: (?:a|per|each) day)?|how (?:do|"
                             r"can|should) (?:i|we) (?:start|begin|get into) running|how (?:do|can) (?:i|we) (?:get (?:better|"
                             r"more) sleep|sleep better)|how long (?:should|can|do) (?:i|you|we) nap(?: for)?|how long "
                             r"(?:should|is) (?:a|my) (?:power )?nap(?: (?:be|supposed to be))?|(?:are|is) (?:a )?(?:power )?"
                             r"naps? (?:good|bad) for (?:me|you)|"
                             r"how often should (?:i|you|we) (?:see|go to|visit) (?:the |a )?dentist|how often (?:do|"
                             r"should) (?:i|you|we) (?:need|get) (?:a )?(?:dental )?(?:cleaning|checkup|check-up)|how "
                             r"much vitamin d (?:should|do) (?:i|you|we) (?:take|need|get)(?: a day)?|what(?:'s| is) a "
                             r"(?:good|healthy|normal) bmi|what bmi (?:is|should) (?:healthy|normal|good|i have)|when "
                             r"should (?:i|you|we) get (?:a|my|the) flu (?:shot|vaccine))"
                             r"\s*[?.!]*\s*$", re.I), True),
    # his money now (core/money_now, a sweep 2026-12-02)
    ("money_have", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:money|cash) (?:do (?:i|we) (?:have|got)|have (?:i|we) got)(?: (?:right "
                              r"now|now|in the bank|saved|in total|altogether))?|what(?:'s| is) (?:my|our) (?:cash|money) "
                              r"(?:on hand|situation)|how much (?:do (?:i|we) have|is) in (?:the bank|my accounts?|savings))"
                              r"\s*[?.!]*\s*$", re.I), True),
    # a bare "am I behind" may be a schedule's, a bare "my net" a net worth's (the review): a period or a money word said
    ("money_ahead_by", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is| was) (?:my|our) (?:profit|bottom line)(?: (?:for )?(?:this|"
                                  r"last) (?:year|month)| so far(?: this (?:year|month))?)?|what(?:'s| is| was) (?:my|our) net (?:for "
                                  r")?(?:this|last) (?:year|month)|(?:am|are) (?:i|we) (?:in the black|making money|in the red)(?: "
                                  r"(?:this|last) (?:year|month)| so far)?|(?:am|are) (?:i|we) (?:ahead|behind)(?: on money| "
                                  r"financially)?(?: (?:this|last) (?:year|month)| so far(?: this (?:year|month))?)|(?:am|are) "
                                  r"(?:i|we) (?:ahead|behind) (?:on money|financially)|did (?:i|we) "
                                  r"(?:come out ahead|make money) (?:this|last) (?:year|month))\s*[?.!]*\s*$", re.I), True),
    # upkeep and trouble on the road (a vehicle sweep, 2026-12-11: 25 of 40 went to the model); truck_facts.TRUCK_HOW; a second vehicle sweep the same day
    # added sixteen more (the oil, the check engine light and transmission fluid stay
    # equipment_rules')
    ("truck_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                              r"why (?:won'?t|doesn'?t) (?:my |the |our )?(?:car|truck|van|suv|jeep|vehicle|pickup) (?:start|turn over|crank)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:check|add|top off) (?:my |the )?brake fluid"
                              r"|how (?:do|can|should) (?:i|we|you) (?:change|replace) (?:my |the )?(?:front |rear |back )?brake pads"
                              r"|how (?:do|can|should) (?:i|we|you) (?:change|replace) (?:a |my |the )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup)'?s? )?(?:headlight|head light|tail ?light|brake light) bulb"
                              r"|how (?:do|can|should) (?:i|we|you) (?:change|replace|put on) (?:my |the |new )?(?:windshield )?wiper(?: blade)?s"
                              r"|how (?:do|can|should) (?:i|we|you) (?:check|add|top off|top up|put in) (?:my |the |some |more )?(?:coolant|antifreeze)(?: in (?:my |the )?(?:car|truck|van|suv|jeep|vehicle|pickup))?"
                              r"|what (?:does|do) (?:a )?(?:bad|failing|dying) alternator (?:sound|sounds) like"
                              r"|how (?:do|can|should) (?:i|we|you) (?:test|check) (?:a |my |the )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup) )?battery"
                              r"|how long (?:does|do|will) (?:a |my |the )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup) )?batter(?:y|ies) last"
                              r"|why (?:is|does) (?:my |the |our )?(?:car|truck|van|suv|jeep|vehicle|pickup) (?:keep )?pull\w* (?:to (?:one side|the (?:left|right))|left|right)"
                              r"|how (?:do|can|should) (?:i|we|you) get (?:my |the )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup) )?(?:un-?stuck|out) (?:from|of|in) (?:the )?(?:mud|snow|sand|a ditch)"
                              r"|how (?:do|can|should) (?:i|we|you) put on (?:my |the )?(?:tire |snow )?chains"
                              r"|how (?:do|can|should) (?:i|we|you) (?:hook up|hitch up|hitch) (?:a |my |the )?(?:camper |utility |stock |horse |cattle |boat )?trailer"
                              r"|how (?:do|can|should) (?:i|we|you) (?:safely )?tow (?:a |my |the )?trailer"
                              r"|how (?:do|can|should) (?:i|we|you) (?:check|test|fix) (?:my |the )?trailer(?:'s)? (?:lights|wiring)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:grease|repack|pack) (?:my |the )?(?:trailer(?:'s)? )?(?:wheel )?bearings"
                              r"|why (?:is|does) (?:my |the |our )?(?:car|truck|van|suv|jeep|vehicle|pickup) (?:keep )?(?:shak\w*|vibrat\w*|wobbl\w*)(?: when (?:i )?(?:brake|stop|braking))?"
                              r"|how (?:do|can|should) (?:i|we|you) (?:change|replace) (?:my |the )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup)'?s? |engine )air filter"
                              r"|how (?:do|can|should) (?:i|we|you) (?:fix|plug|patch) (?:a |my |the )?(?:flat )?tire(?: with a plug| plug)?|how (?:do|can|should) (?:i|we|you) use a tire plug(?: kit)?"
                              r"|what does it mean when (?:my |the )?(?:car|truck|van|suv|jeep|vehicle|pickup) smells (?:like |of )?(?:syrup|maple syrup|something sweet)|why does (?:my |the )?(?:car|truck|van|suv|jeep|vehicle|pickup) smell (?:like |of )?(?:syrup|maple syrup|sweet)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:winterize (?:my |the |our )?(?:car|truck|van|suv|jeep|vehicle|pickup)|get (?:my |the |our )?(?:car|truck|van|suv|jeep|vehicle|pickup) ready for winter)"
                              r"|what tire pressure should (?:i|we) (?:run|use|have|keep)"
                              r"|how (?:do|can|should) (?:i|we|you) clean (?:my |the )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup) )?battery (?:terminals|posts|corrosion)"
                              r"|how (?:do|can|should) (?:i|we|you) check (?:my |the )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup)'?s? )?(?:engine )?oil(?: level)?"
                              r"|(?:my |the )?(?:car|truck|van|suv|jeep|vehicle|pickup) clicks? but (?:won'?t|doesn'?t|will not) start"
                              r"|how (?:do|can|should) (?:i|we|you) (?:replace|change|swap|put in) (?:a |my |the )?(?:new )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup)'?s? )?battery"
                              r"|how (?:do|can|should) (?:i|we|you) (?:grease|repack|pack) (?:a |my |the )?(?:trailer(?:'s)? )?(?:wheel )?bearings?"
                              r"|how (?:do|can|should) (?:i|we|you) (?:change|replace) (?:a |my |the )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup)'?s? |engine )air filter"
                              r"|why (?:does|is) (?:my |the )?steering wheel (?:keep )?(?:shak\w*|vibrat\w*|wobbl\w*)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:fix|repair|fill) (?:a |the |my )?(?:rock |stone )?chip (?:in|on) (?:my |the |a )?windshield"
                              r"|how (?:do|can|should) (?:i|we|you) (?:defrost|defog|clear) (?:my |the |a )?windshield(?: faster| quickly| quicker)?"
                              r"|(?:my |the )?(?:car|truck)(?:'s)? windows? (?:keeps? )?fog(?:ging)? up|why do (?:my |the )?(?:car|truck)(?:'s)? windows fog up"
                              r"|how (?:do|can|should) (?:i|we|you) (?:check|add|top off|top up) (?:my |the )?power steering fluid"
                              r"|how (?:do|can|should) (?:i|we|you) rotate (?:my |the |our )?tires|how often (?:should|do) (?:i|we|you) rotate (?:my |the )?tires"
                              r"|how (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if|when) (?:my |the )?tires (?:need replacing|need to be replaced|are worn out)|how (?:do|can|should) (?:i|we|you) check (?:my |the )?(?:tire )?tread"
                              r"|how (?:do|can|should) (?:i|we|you) fix (?:a |my |the )?(?:car|truck) door (?:that )?(?:won'?t|doesn'?t|will not) (?:close|shut|latch)|(?:my |the )?(?:car|truck) door (?:won'?t|doesn'?t|will not) (?:close|shut|latch)"
                              r"|how (?:do|can|should) (?:i|we|you) store (?:a |my |the )?(?:car|truck|van|suv|jeep|vehicle|pickup)(?: for (?:the )?winter| long[- ]term| for (?:a few |several )?months)?"
                              r"|how (?:do|can|should) (?:i|we|you) (?:fill up|fill|add|put in) (?:a |my |the )?(?:(?:diesel )?(?:truck|pickup)(?: with)? )?(?:def|diesel exhaust fluid)|what is (?:def|diesel exhaust fluid)"
                              r")\s*[?.!]*\s*$", re.I), True),
    # hauling, towing and the tractor (core/truck_facts, a sweep 2026-12-02)
    ("tongue_weight", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is| should be) (?:the |my )?tongue weight(?: (?:for|on|of) "
                                 r"[^?]{3,50}?)?|how much tongue weight [^?]{0,50}?)\s*[?.!]*\s*$", re.I), True),
    # a trip's fuel (a sweep, 2026-12-02: these went to the model)
    ("trip_cost", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:does it|would it|will it) cost (?:me )?to drive \d[\d,]* "
                             r"miles?(?: (?:round trip|there and back|one way))?|how much (?:gas|fuel|diesel) (?:will|would|"
                             r"does) (?:a|my|the) \d[\d,]*[- ]miles? (?:round[- ])?trip (?:take|use|cost)|what (?:will|"
                             r"would|does) (?:a|my|the) \d[\d,]*[- ]miles? (?:round[- ])?trip cost(?: (?:me|in gas))?|how "
                             r"much (?:gas|fuel) (?:to|will it take to) drive \d[\d,]* miles?)\s*[?.!]*\s*$", re.I), True),
    ("truck_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                              # a vehicle sweep, 2026-12-10: each its own question's shape
                              r"(?:my |the |our )?(?:truck|car|van|tractor|mower|jeep|suv)(?: battery)? (?:won'?t|doesn'?t) "
                              r"start[^?]{0,20}click\w*|"
                              r"how much (?:air|pressure|psi) (?:should|do|does) (?:be in |i put in |go in )?(?:my |the )?"
                              r"tires?(?: have| need| take)?|what should (?:my |the )?tire pressure be|"
                              r"(?:my |the |our )?(?:truck|car|van|tractor|mower)(?:'s)? battery (?:keeps? (?:dying|going dead|"
                              r"draining)|won'?t hold a charge)|why (?:does|is) (?:my |the |our )?(?:truck|car|van|tractor|"
                              r"mower)(?:'s)? battery (?:keep )?(?:dying|going dead|draining|dead)|"
                              r"why (?:is|does) (?:my |the |our )?(?:truck|car|van|tractor|engine) (?:keep )?overheat\w*|"
                              r"(?:my |the |our )?(?:truck|car|van|tractor) (?:is|keeps) overheating|"
                              r"(?:my |the |our )?(?:truck'?s? |car'?s? )?brakes (?:are |keep )?(?:squeak\w*|squeal\w*)|"
                              r"why (?:are|do) (?:my |the |our )?(?:truck'?s? |car'?s? )?brakes (?:squeak\w*|squeal\w*)|"
                              r"how (?:do|can|should) (?:i|we|you) clean (?:a|my|the) (?:small engine'?s? |mower'?s? )?"
                              r"carb(?:uretor)?|"
                              r"(?:my |the |our )?(?:truck|car|van|tractor|mower) is (?:leaking|dripping) oil|why is (?:my |"
                              r"the )?(?:truck|car|van|tractor) (?:leaking|dripping) oil|"
                              r"how (?:long|far|fast) can (?:i|you|we) (?:drive|go) on (?:a |the |my )?(?:spare|donut)(?: tire)?|"
                              r"how (?:do|can) (?:i|you|we) (?:tell|know) if (?:my |the |an? )?alternator is (?:bad|going|failing)|"
                              # a whole-turn sweep, 2026-12-03: a tire, brakes, the oil
                              r"how (?:do|can|should) (?:i|we|you) (?:change|put on) (?:a |the |my )?(?:flat |spare )?"
                              r"tires?(?: on (?:a|my|the) (?:truck|car|trailer))?|how (?:do|can|should) (?:i|we|you) bleed (?:the |my )?"
                              r"brakes(?: on (?:a|my|the) (?:truck|car))?|(?:what|which) (?:kind of |type of )?oil (?:does|do) "
                              r"(?:my|the|our) (?:truck|car) (?:take|use|need)|"
                              # a sweep, 2026-12-02: these went to the model
                              r"how long (?:do|does|will|should) (?:truck |car |all[- ]terrain |the |my )?tires? last|what(?:'s| "
                              r"is) (?:a )?(?:good|normal|average|typical) (?:mpg|gas mileage|fuel economy) for (?:a |an )?"
                              r"(?:half[- ]ton |full[- ]size |diesel )?(?:truck|pickup|car|suv)|how (?:do|can|should) (?:i|we) "
                              r"back (?:up )?(?:a |the |my )?trailer(?: (?:in|up))?|how much (?:does|do) (?:a |an |the )?"
                              r"(?:\d+ ?(?:x|by) ?\d+ )?(?:utility |flatbed |dump |car |enclosed |cargo )?trailers? weigh|"
                              r"how many hours is (?:a lot|too many|high) (?:for|on) (?:a |an )?(?:used )?(?:compact )?"
                              r"tractor|how often "
                              r"(?:should|do) (?:i|we|you) sharpen (?:my |the |a )?(?:lawn ?)?mower blades?|how much (?:weight )?can (?:my |a |the |our )?(?:[a-z0-9/ -]{0,20}?)?(?:truck|"
                              r"pickup) (?:tow|pull|carry|haul)(?: [^?]{0,30}?)?|how much (?:weight|gravel|dirt|wood|firewood) "
                              r"can (?:a|my|the|our) (?:half[- ]ton |3/4[- ]ton |three[- ]quarter[- ]ton |one[- ]ton |1[- ]ton )?"
                              r"(?:truck|pickup)? ?(?:carry|haul|hold)|how much weight can (?:a|my|the) (?:half[- ]ton|3/4[- ]ton|"
                              r"one[- ]ton|1[- ]ton)(?: truck| pickup)? (?:carry|haul|hold)|how (?:many|much) (?:yards?|tons?) of "
                              r"(?:gravel|stone|dirt|topsoil|sand|mulch) (?:fit|can (?:i|you|we) (?:put|haul|carry)|will fit) in "
                              r"(?:a|my|the) [^?]{0,20}?(?:truck|pickup|bed)|how much (?:does|do) (?:a )?(?:full |face )?cord of "
                              r"(?:fire ?)?wood weigh in (?:a|my|the) (?:truck|pickup|bed)|what (?:size )?(?:hitch )?ball (?:do "
                              r"(?:i|we) need|should (?:i|we) (?:get|use)|for [^?]{3,40}?)|what (?:tire|tyre) pressure (?:for|"
                              r"should) (?:a |my |the )?trailer(?: tires?)?(?: be)?|how often (?:should|do) (?:i|we) grease (?:my |"
                              r"the |our )?(?:tractor|loader|bush ?hog|implements?)|how (?:do|should|can) (?:i|you|we) jump(?:[- ]?start)? "
                              r"(?:a |my |the |our )?(?:truck|car|tractor|vehicle|battery)|what (?:kind of |type of )?oil (?:does|"
                              r"do|should) (?:a |my |the )?(?:small engine|lawn ?mower|mower|tiller|generator|snow ?blower|"
                              r"splitter|pressure washer) (?:take|use|need)|"
                              # a flat tire (a sweep, 2026-12-02)
                              r"how (?:do|should|can) (?:i|you|we) (?:fix|change|deal with|patch|plug) (?:a |my |the )?flat"
                              r"(?: tire| tyre)?(?: on (?:my|the|a) (?:car|truck))?|what (?:do|should) (?:i|we) do (?:with|about|"
                              r"if (?:i|we) (?:have|get)) a flat(?: tire)?)\s*[?.!]*\s*$", re.I), True),
    # the shop's reference facts (core/shop_facts, a sweep 2026-12-02)
    ("pilot_hole", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:size )?(?:drill )?bit|what size (?:pilot )?hole|how big (?:a|of a) (?:pilot )?"
                              r"hole|what(?:'s| is) the pilot hole|what size pilot)(?: (?:do i need|should i use|to use|size))? "
                              r"(?:for|on) (?:a |an )?(?:#\s?\d{1,2} |no\.? ?\d{1,2} |\d{1,2} gauge |(?:1/4|5/16|3/8|1/2)\s*(?:\"|"
                              r"in(?:ch)?)?\s*(?:x\s*\d[\d/ ]*\s*(?:\"|in(?:ch)?)?\s*)?)?(?:wood |deck |lag |cabinet )?(?:screws?|"
                              r"lags?|lag bolts?)(?: in [a-z ]{3,20}?)?"
                              r"\s*[?.!]*\s*$", re.I), True),
    ("span_for", re.compile(r"^\s*(?:hey mia,? )?(?:how far (?:can|will|does|do) (?:a |an )?(?:2 ?x ?(?:6|8|10|12)|floor joists?|"
                            r"joists?)(?: joists?)? span|"
                            # "how much weight can a 2x6 span?" (a whole-turn sweep, 2026-12-03): its span at its load
                            r"how much (?:weight|load) (?:can|will|does) (?:a |an )?2 ?x ?(?:6|8|10|12)(?: joists?)? span|"
                            r"what(?:'s| is) the (?:max(?:imum)? )?span (?:of|for) (?:a |an )?2 ?x ?"
                            r"(?:6|8|10|12)(?: joists?)?)\s*[?.!]*\s*$", re.I), True),
    # bees, a second round (a bee sweep, 2026-12-11: 28 of 40 went to the model); animal_facts.BEES_HOW and BEES decide
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"(?:how many (?:bee ?)?hives should (?:i|we) (?:start|begin) with)"
                                r"|(?:what (?:equipment|gear|stuff) (?:do (?:i|we) need|is needed) (?:for|to start) (?:beekeeping|bees|keeping bees)|beekeeping (?:equipment|gear) (?:list|needed))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) install (?:a )?(?:package|packaged bees|package of bees|bees in a hive))"
                                r"|(?:what is a nuc|nuc or (?:a )?package|package or (?:a )?nuc)"
                                r"|(?:how often (?:should|do) (?:i|we|you) (?:inspect|check|open|look in(?:to)?) (?:my |the |a )?(?:bee ?)?hives?)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:use|light) (?:a |my |the )?(?:bee )?smoker)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) find (?:the |my |a )?queen(?: bee)?)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:requeen|re-queen|replace (?:the |a )?queen in) (?:a |my |the )?hive)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:prevent|stop) (?:my |the )?(?:bees|hives?|colony) (?:from )?swarming|how (?:do|can|should) (?:i|we|you) prevent (?:a )?swarms?|how (?:do|can|should) (?:i|we|you) (?:prevent|stop) swarming)"
                                r"|(?:when (?:should|do) (?:i|we|you) treat (?:(?:my |the )?(?:bees|hives?) )?for (?:varroa )?mites|when (?:to|should i) treat for (?:varroa )?mites)"
                                r"|(?:what is (?:an? )?oxalic acid(?: treatment)?|how (?:do|can|should) (?:i|we|you) (?:use|do) oxalic acid|oxalic acid (?:for|on) (?:bees|mites))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) winterize (?:a |my |the )?(?:bee ?hive|hive|bees)|how (?:do|can|should) (?:i|we|you) (?:get|prepare) (?:my |the )?(?:bees|hives?) (?:ready )?for winter)"
                                r"|(?:why (?:are|is) (?:my |the )?(?:bees|hive|colony) dying|why did (?:my |the )?(?:bees|hive|colony) die)"
                                r"|(?:what is (?:bee )?robbing|how (?:do|can|should) (?:i|we|you) (?:stop|prevent) (?:bees? )?robbing|(?:my )?(?:bees|hive) (?:is|are) being robbed)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) harvest (?:the )?honey|when (?:can|should|do) (?:i|we|you) (?:harvest|take|pull) (?:the )?honey)"
                                r"|(?:how much honey (?:can|does|will) (?:i|we|you|a|one) (?:get from )?(?:one |a )?(?:bee ?)?hive (?:give|make|produce)?|how much honey (?:can|will) (?:i|we) get from (?:one|a) hive)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) strain (?:the |my |raw )?honey)"
                                r"|(?:why (?:did|does|is) (?:my |the )?honey (?:crystalliz\w*|harden\w*|go(?:ne)? (?:hard|solid|grainy)|turn\w* (?:hard|solid|grainy|white))|how (?:do|can|should) (?:i|we|you) (?:fix|decrystallize|soften|melt) (?:crystallized |hard )?honey)"
                                r"|(?:what (?:can|do|should) (?:i|we) (?:do|make) with (?:the )?(?:bees ?wax|wax cappings)|uses for (?:bees ?wax))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:keep|get) ants (?:out of|away from|off) (?:my |the )?(?:bee ?)?hives?)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:deal with|get rid of|prevent|stop|kill) wax moths?|wax moths? in (?:my |the )?(?:hive|comb|frames))"
                                r"|(?:what (?:is|are) (?:a |the )?small hive beetles?|how (?:do|can|should) (?:i|we|you) (?:get rid of|deal with|control|trap) small hive beetles?)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:avoid|keep from|stop) (?:getting )?stung|how (?:do|can|should) (?:i|we|you) not get stung)"
                                r"|(?:what is (?:american |european )?foulbrood)"
                                r"|(?:what (?:do|should) (?:i|we) do (?:if|when) (?:my |the |a )?hive is queenless)"
                                r"|(?:what is an alcohol wash)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) feed (?:my |the )?bees (?:in|over|through) (?:the )?winter)"
                                r"|(?:what sugar ratio (?:for|is) (?:bee )?syrup|what(?:'s| is) the (?:sugar )?ratio for (?:bee )?syrup)"
                                r"|(?:how much honey do (?:bees|my bees|a hive) need for (?:the )?winter)"
                                r")\s*[?.!]*\s*$", re.I), True),
    # goats and sheep (a goat and sheep sweep, 2026-12-11: 22 of 40 went to the model); animal_facts.STOCK decides
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"(?:how often (?:should|do) (?:i|we|you) trim (?:my |the |a )?(?:goat|sheep)(?:'?s)? hooves)"
                                r"|(?:what (?:do|should) (?:goats|my goats|i feed (?:my )?goats|we feed (?:our )?goats) (?:eat|need)?)"
                                r"|(?:why (?:is|does) (?:my |the |a )?(?:goat|sheep|lamb|kid) (?:keep )?cough\w*)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:treat|help) (?:a |my )?(?:goat|sheep|lamb|kid) (?:with |that has |for )?bloat|how (?:do|can|should) (?:i|we|you) treat bloat in (?:a |my )?(?:goat|sheep)|(?:my )?(?:goat|sheep) is bloated)"
                                r"|(?:why (?:is|are) (?:my |the |a )?(?:goats?|sheep) (?:losing|lose) (?:hair|its hair|their hair|fur|wool))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:treat|get rid of|kill) lice (?:on|in) (?:my |the )?(?:goats?|sheep|cattle|cows))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if|when) (?:a |my |the )?(?:goat|doe) is in heat)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) castrate (?:a |my |the )?(?:goat|buck(?:ling)?|kid|ram|lamb|ram lamb)|how (?:do|can|should) (?:i|we|you) band (?:a |my )?(?:goat|buckling|ram lamb|lamb))"
                                r"|(?:what is (?:cae|caev|caprine arthritis)(?: in (?:goats|a goat))?|cae in goats)"
                                r"|(?:why (?:is|does) (?:my |the )?(?:goat'?s?|cow'?s?) milk (?:taste )?(?:salty|off|bad))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:treat|cure|get rid of) mastitis in (?:a |my )?(?:goat|doe|cow|ewe|sheep)|(?:my )?(?:goat|doe|cow) has mastitis)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:keep|stop) (?:my |the |our )?goats (?:from )?(?:escaping|getting out|jumping (?:the |over the )?fence))"
                                r"|(?:can (?:goats|sheep) (?:live|be kept|graze|be housed|be pastured) (?:together )?with (?:sheep|goats)|can (?:i|we) keep (?:goats and sheep|sheep and goats) together)"
                                r"|(?:what (?:do|can|should) (?:i|we) do with (?:raw|fresh|my) (?:wool|fleece)|how (?:do|can|should) (?:i|we|you) (?:clean|wash|scour) (?:raw wool|(?:a |my |the |raw )?fleece))"
                                r"|(?:what is fly ?strike|how (?:do|can|should) (?:i|we|you) (?:prevent|stop|treat) fly ?strike|fly ?strike in (?:sheep|lambs|rabbits))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) dock (?:a |my |the )?(?:lamb'?s?'?|lambs'?) tails?|how (?:do|can|should) (?:i|we|you) band (?:a |my )?lamb'?s? tail)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) raise (?:a )?(?:bottle|orphan) (?:lamb|kid|calf)|how (?:do|can|should) (?:i|we|you) bottle (?:feed|raise) (?:a )?lamb)"
                                r"|(?:what is pregnancy toxemia(?: in (?:sheep|ewes|goats|does))?|(?:pregnancy toxemia|ketosis) in (?:sheep|ewes|goats|does))"
                                r"|(?:what (?:breed of )?sheep(?: breed)? (?:is|are) best for (?:a )?(?:small )?(?:farm|homestead)|what(?:'s| is) the best sheep breed for (?:a )?(?:small )?(?:farm|homestead))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) wean (?:my |the |our )?(?:goat )?kids|when (?:should|do|can) (?:i|we|you) wean (?:goat )?kids)"
                                r"|(?:what is (?:enterotoxemia|overeating disease))"
                                r")\s*[?.!]*\s*$", re.I), True),
    # pigs and cattle (a pig and cattle sweep, 2026-12-11: 27 of 40 went to the model); animal_facts.STOCK decides
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"(?:what (?:do|should) (?:i|we|you) feed (?:my |the |our )?(?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs)|what do (?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs) eat)"
                                r"|(?:(?:can|should) (?:i |we )?(?:feed )?(?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs) (?:eat )?(?:food |kitchen |table )?scraps|can (?:i|we) feed (?:my )?(?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs) (?:food |kitchen |table )?scraps)"
                                r"|(?:what (?:kind of )?fenc\w* (?:keeps?|works? for|is best for|holds?) (?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs)(?: in)?|how (?:do|can|should) (?:i|we|you) fence (?:in )?(?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) keep (?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs) cool(?: in (?:the )?(?:summer|heat))?)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if|when) (?:a |my |the )?(?:pig|hog|sow|piglet) is (?:sick|ill|not well))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:worm|deworm) (?:my |the |our )?(?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if|when) (?:a |my |the )?(?:sow|gilt|pig) is in heat)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if |when )?(?:a |my |the )?(?:sow|gilt) is (?:about to|going to|ready to|close to) farrow)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) keep (?:baby |newborn |the |my )?piglets warm)"
                                r"|(?:why (?:is|does) (?:my |the |a )?(?:sow|gilt) (?:keep )?(?:laying|lying|rolling|sitting) on (?:her |the )?piglets|how (?:do|can|should) (?:i|we|you) (?:stop|keep) (?:my |the |a )?sow (?:from )?(?:laying|lying|rolling) on (?:her |the )?piglets)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if |when )?(?:a |my |the )?(?:cow|heifer) is (?:about to|going to|ready to|close to) (?:calve|have (?:her|a) calf|give birth))"
                                r"|(?:what is bloat in (?:cattle|cows|a cow|goats|sheep)|what is bloat|how (?:do|can|should) (?:i|we|you) (?:treat|prevent) bloat in (?:cattle|cows|a cow)|(?:my )?(?:cow|steer|calf) is bloated)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:treat|prevent|get rid of) pink ?eye in (?:cattle|cows|a cow|calves)|pink ?eye in (?:cattle|cows|calves))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:treat|prevent|stop) scours in (?:calves|a calf|goats|kids|lambs)|(?:my )?calf (?:has|with) (?:scours|diarrhea))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if|when) (?:a |my |the )?(?:cow|steer|heifer|calf|bull) is (?:sick|ill|not well))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) give (?:a |my |the )?(?:cow|steer|calf|heifer|goat|sheep|pig) (?:a )?(?:shot|injection|vaccine))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) keep (?:the )?(?:water|water tank|trough|stock tank) from freezing(?: for (?:my |the )?(?:cows|cattle|horses|livestock|goats|animals))?)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:load|get) (?:my |the |our )?(?:cattle|cows|steers|calves) (?:into|in|on) (?:a |the )?trailer)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) raise (?:a |my )?(?:steer|beef steer|calf|cow) for (?:beef|meat)|how long (?:does it take )?to raise (?:a )?(?:beef )?steer|how long (?:does it take )?to raise (?:a )?(?:steer|cow) for (?:beef|meat))"
                                r"|(?:what (?:breed of )?(?:cow|cattle)(?: breed)? (?:is|are) best for (?:a )?(?:small )?homestead|what(?:'s| is) the best (?:cow|cattle) breed for (?:a )?(?:small )?homestead)"
                                r"|(?:what (?:breed of )?(?:pig|hog)(?: breed)? (?:is|are) best for (?:a )?(?:small )?homestead|what(?:'s| is) the best (?:pig|hog) breed for (?:a )?(?:small )?homestead)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:move|herd|drive|catch) (?:my |the |our )?(?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs))"
                                r"|(?:do (?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs) need (?:a )?(?:shelter|housing|a barn|bedding|heat)(?: in (?:the )?winter)?|how (?:do|can|should) (?:i|we|you) keep (?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs) warm(?: in (?:the )?winter)?)"
                                r"|(?:how many pigs should (?:i|we) (?:raise|get|buy))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:milk|hand milk) (?:a |my |the )?cow(?: by hand)?)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) help (?:a |my |the )?cow (?:calving|calve|give birth|with calving))"
                                r")\s*[?.!]*\s*$", re.I), True),
    # the flock, a second round (a chicken sweep, 2026-12-11: 18 of 40 went to the model); animal_facts.HENS decides
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"(?:how (?:do|can|should) (?:i|we|you) (?:get|keep|make) (?:my |the |our )?(?:chickens|hens|flock) (?:to )?lay\w*(?: (?:more )?eggs)? (?:in|through|during|over) (?:the )?winter|why (?:don'?t|do) (?:my )?(?:chickens|hens) (?:not )?lay in (?:the )?winter)"
                                r"|(?:why (?:are|is) (?:my |the |our )?(?:eggs?|egg ?shells?) (?:so )?(?:thin|soft|weak|brittle)(?:[- ]shell(?:ed|s)?)?|thin[- ]shelled eggs|soft[- ]shelled eggs)"
                                r"|(?:why (?:is|are) there (?:blood|a blood spot|blood spots|meat spots?) (?:in|on) (?:my |the )?eggs?|blood (?:spots? )?in (?:my |the )?eggs?)"
                                r"|(?:why (?:are|is|do) (?:my |the |our )?(?:chickens?|hens?|flock|birds|layers|pullets) (?:keep )?eat\w* (?:their |the |her )?(?:own )?eggs)"
                                r"|(?:what is (?:a )?molt(?:ing)?|why (?:are|is) (?:my )?(?:chickens?|hens?) molting|how (?:do|can|should) (?:i|we|you) help (?:my )?(?:chickens|hens) (?:through|with|during) (?:a |the )?molt)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if|when) (?:a |my |the )?(?:chicken|hen|rooster|bird) is (?:sick|ill|dying|unwell))"
                                r"|(?:what (?:do|should) (?:i|we) do (?:with|for|about) (?:a |my )?sick (?:chicken|hen|rooster|bird)|how (?:do|can|should) (?:i|we|you) (?:care for|treat|help) (?:a |my )?sick (?:chicken|hen))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:treat|get rid of|cure) scaly leg(?: mites)?|scaly leg mites?)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:deworm|worm) (?:my |the |our )?(?:chickens|hens|flock|birds)|do (?:chickens|hens) need (?:to be )?(?:wormed|dewormed))"
                                r"|(?:what is coccidiosis|how (?:do|can|should) (?:i|we|you) (?:treat|prevent|stop) cocci(?:diosis)?|cocci(?:diosis)? in (?:chicks|chickens))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:stop|keep) (?:my |the )?(?:chickens?|hens?|flock|birds|layers|pullets) (?:from )?(?:pecking|picking on|bullying|attacking) (?:each other|one another|another hen|the new ones|a hen)|why (?:are|do) (?:my )?(?:chickens|hens) peck(?:ing)? each other)"
                                r"|(?:how many (?:hens|chickens) (?:per|for (?:one|a|each)|to a) rooster|how many roosters (?:per|for|do (?:i|we) need for) \w+ (?:hens|chickens))"
                                r"|(?:how (?:high|tall|far apart|wide) (?:should|do) (?:the |my )?(?:roost(?:ing)? ?(?:bars?|poles?)|roosts|perches)(?: be)?(?: for (?:chickens|hens))?)"
                                r"|(?:(?:can|should) (?:(?:i|we|my|the) )?(?:let (?:my |the )?)?(?:chickens|hens) free ?range|is it (?:ok|okay|safe) to (?:let (?:my )?(?:chickens|hens) )?free ?range|should (?:my )?(?:chickens|hens) free ?range)"
                                r"|(?:what (?:should|shouldn'?t|can'?t|not to) (?:(?:i|we) )?(?:not )?(?:feed|give) (?:my |the )?(?:chickens|hens|flock)|what (?:is|are) (?:toxic|poisonous|bad) (?:to|for) (?:chickens|hens))"
                                r"|(?:(?:at )?what age do (?:chickens|hens|pullets) start laying(?: eggs)?|when (?:do|will) (?:my )?(?:chickens|hens|pullets) start laying(?: eggs)?)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:keep|clean) (?:a |my |the )?(?:chicken )?coop clean|how (?:do|can|should) (?:i|we|you) clean (?:a |my |the )?(?:chicken )?coop)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) stop (?:my )?(?:chickens|hens) (?:from )?eating (?:their |the )?eggs|how (?:do|can|should) (?:i|we|you) stop egg[- ]eating)"
                                r")\s*[?.!]*\s*$", re.I), True),
    # fermenting and brewing, method and safety (a fermenting sweep, 2026-12-11: plain recipes stay the model's)
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?(?:"
                               r"(?:how (?:do|can|should) (?:i|we|you) make mead)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) make (?:homemade |red |white )?wine from (?:grapes|my grapes)|how (?:do|can|should) (?:i|we|you) make (?:homemade )?grape wine)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) make (?:homemade )?(?:blackberry|strawberry|blueberry|raspberry|elderberry|elderflower|dandelion|apple|peach|plum|cherry|rhubarb|fruit|country) wine)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) (?:make|brew) (?:my own |your own )?beer(?: at home)?|how (?:do|can|should) (?:i|we|you) home ?brew(?: beer)?)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) (?:sanitize|sterilize|clean) (?:my |the )?(?:brewing|home ?brew|wine ?making|fermenting) (?:equipment|gear|bottles|carboy|fermenter))"
                               r"|(?:how (?:do|can|should) (?:i|we|you) (?:know|tell) (?:when|if) (?:my |the )?(?:fermentation|ferment|wine|beer|mead|cider) is (?:done|finished|complete))"
                               r"|(?:how (?:do|can|should) (?:i|we|you) (?:use|read) (?:a |my |the )?hydrometer)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) (?:calculate|figure out|work out|find|measure) (?:the )?(?:alcohol content|abv|alcohol percentage|alcohol by volume))"
                               r"|(?:why (?:is|isn'?t) (?:my |the )?airlock (?:not )?bubbl\w*|(?:my )?airlock (?:isn'?t|is not|stopped|won'?t (?:start )?) ?bubbl\w*)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) bottle (?:my |the )?(?:homemade )?(?:wine|mead|cider))"
                               r"|(?:how (?:do|can|should) (?:i|we|you) make (?:a )?ginger bug)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) make (?:homemade )?ginger (?:beer|ale))"
                               r"|(?:how (?:do|can|should) (?:i|we|you) make (?:homemade )?water kefir)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) make (?:homemade )?(?:milk )?kefir(?! water))"
                               r"|(?:how (?:do|can|should) (?:i|we|you) make (?:homemade |fresh )?mozzarella)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) make (?:homemade )?cream cheese)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) make (?:homemade )?ricotta)"
                               r"|(?:why (?:is|are) (?:my |the )?(?:ferment|sauerkraut|kimchi|pickles|brine)\w* (?:slimy|stringy|thick))"
                               r"|(?:how much salt (?:for|in|do (?:i|we|you) (?:need|use) (?:for|in)) (?:a |my |the )?(?:ferment|fermenting|fermentation|brine|kimchi|fermented (?:pickles|vegetables)|lacto[- ]?ferment\w*))"
                               r"|(?:how (?:do|can|should) (?:i|we|you) keep (?:my |the )?(?:ferments?|vegetables|veggies|kraut|sauerkraut|pickles) (?:under|below|submerged in) (?:the )?brine)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) make maple sugar)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) (?:make|tap) birch (?:syrup|sap|trees))"
                               r"|(?:how (?:do|can|should) (?:i|we|you) make (?:homemade )?elderberry syrup)"
                               r"|(?:is (?:the |a |this )?white (?:film|layer|stuff|scum) on (?:my |the )?(?:ferment|brine|sauerkraut|kimchi|pickles)\w* (?:safe|ok|okay|mold|bad))"
                               r"|(?:what is kahm(?: yeast)?)"
                               r")(?: at home)?\s*[?.!]*\s*$", re.I), True),
    # baking trouble and technique (a baking sweep, 2026-12-11: whole recipes stay the model's); kitchen_making decides
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?(?:"
                               r"(?:why (?:didn'?t|did not|won'?t|doesn'?t) (?:my |the )?(?:bread|dough|rolls|loaf) rise)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) (?:know|tell) (?:when|if) (?:my |the )?(?:bread|loaf) is (?:done|baked|ready))"
                               r"|(?:how long (?:should|do) (?:i|we|you) knead (?:the )?(?:bread|dough)|how (?:do|can|should) (?:i|we|you) (?:know|tell) (?:when|if) (?:my |the )?dough is kneaded enough)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) (?:make|knead) bread (?:without a (?:stand )?mixer|by hand))"
                               r"|(?:why (?:are|were|did) (?:my |the )?biscuits (?:so )?(?:flat|spread|not rise|hard|dense))"
                               r"|(?:why (?:is|was) (?:my |the )?pie crust (?:so )?(?:tough|hard|chewy|shrinking|soggy)|why did (?:my |the )?pie crust shrink)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) blind bake (?:a |the |my )?(?:pie )?crust|blind bak\w* (?:a )?(?:pie )?crust)"
                               r"|(?:why (?:did|does) (?:my |the )?cake (?:sink|fall|collapse)\w*(?: in the (?:middle|center))?)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) (?:know|tell) (?:when|if) (?:a |my |the )?cake is (?:done|baked|ready))"
                               r"|(?:how (?:do|can|should) (?:i|we|you) (?:substitute|replace) eggs? (?:in |when )?(?:baking|a recipe|a cake|cookies|bread)|what can (?:i|we) use instead of eggs?)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) make bread flour(?: (?:from|out of|with) all[- ]purpose(?: flour)?)?)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) (?:store|keep) (?:homemade )?bread (?:so (?:it )?(?:doesn'?t|won'?t) mold|from molding|fresh(?:er)?(?: longer)?))"
                               r"|(?:how (?:do|can|should) (?:i|we|you) freeze (?:bread |pizza |roll |cookie )?dough)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) (?:proof|rise|raise) (?:bread|dough)(?: in a cold (?:house|kitchen))?|how (?:do|can|should) (?:i|we|you) get (?:my )?(?:bread|dough) to rise in a cold (?:house|kitchen))"
                               r"|(?:how (?:do|can|should) (?:i|we|you) (?:bake|adjust (?:recipes|baking)) (?:at|for) high altitude|high altitude baking)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) make (?:my |the )?cookies (?:more )?(?:chewy|chewier|soft|softer))"
                               r"|(?:why (?:are|do|did) (?:my |the )?cookies (?:keep )?(?:spread\w*|go flat|flatten\w*|come out flat))"
                               r"|(?:how (?:do|can|should) (?:i|we|you) soften (?:hard |my )?brown sugar)"
                               r"|(?:how (?:do|can|should) (?:i|we|you) grind (?:my own |your own |our own )?(?:flour|wheat|grain|wheat berries))"
                               r")\s*[?.!]*\s*$", re.I), True),
    # laundry and cleaning (a laundry and cleaning sweep, 2026-12-11: 19 of 40 went to the model); house_fixes.CLEANING
    ("house_fix", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"(?:how (?:do|can|should) (?:i|we|you) (?:get|remove|clean) (?:a |the )?grass stains?(?: out(?: of (?:my |the )?(?:clothes|jeans|pants|shirt|shorts))?)?)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:get|remove|clean) (?:red )?wine (?:stains? )?(?:out of|from|off) (?:a |the |my )?(?:carpet|rug|couch))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:get|remove|clean) (?:a )?coffee (?:or tea )?stains?(?: out(?: of (?:a |my |the )?(?:shirt|clothes|carpet|mug|cup|cups|mugs))?)?)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:get|remove|clean) ink (?:out of|from|off) (?:a |my |the )?(?:shirt|clothes|pants|jeans|fabric|couch)|how (?:do|can|should) (?:i|we|you) (?:get|remove|clean) (?:a )?(?:pen|ink) stains?)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:get|remove|clean) mud (?:out of|from|off) (?:my |the )?(?:clothes|jeans|pants|carpet)|how (?:do|can|should) (?:i|we|you) (?:get|remove|clean) mud stains?)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) wash (?:a |my |the )?down (?:jacket|coat|vest|comforter|sleeping bag))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:keep|stop) (?:my )?clothes (?:from )?shrink\w*|how (?:do|can|should) (?:i|we|you) not shrink (?:my )?clothes)"
                             r"|(?:what (?:water )?temperature (?:should|do) (?:i|we|you) wash (?:my |the )?(?:clothes|laundry|whites|darks|towels|sheets|colors))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:whiten|brighten) (?:my )?(?:white|whites)(?: clothes| shirts| socks| sheets)?(?: without bleach| naturally)?)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:hang |air )?dry (?:my )?(?:clothes|laundry) (?:inside |indoors )?(?:in (?:the )?winter|when it'?s cold|inside|indoors))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) iron (?:a |my |the )?(?:dress )?shirt)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:get|take) (?:the )?wrinkles out(?: of (?:a |my )?(?:shirt|clothes))? without an iron|how (?:do|can|should) (?:i|we|you) de-?wrinkle (?:a |my )?(?:shirt|clothes))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:remove|get rid of|get) (?:a |the )?(?:bad )?(?:smell|odor|odour)s? (?:out of|from|in) (?:a |my |the )?(?:car|truck))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:clean|get rid of) (?:a |the )?(?:stained toilet|toilet (?:bowl )?(?:stains|ring)|ring in (?:the |my )?toilet))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) clean (?:a |my |the )?(?:glass|ceramic|smooth ?top|glass ?top) (?:stove ?top|cooktop|stove))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:disinfect|sanitize|kill germs)(?: \w+)? without bleach)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) clean (?:a |my |the )?(?:enamel(?:ed)? |porcelain )?cast[- ]iron (?:sink|tub|bathtub))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:get|remove) (?:a )?(?:grease|oil) stains? (?:out of|from|off) (?:a |my |the )?(?:shirt|clothes|pants|jeans))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:get rid of|remove|get out) (?:the )?(?:yellow )?(?:sweat|armpit|underarm|deodorant) stains?)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) clean (?:an|my|the) oven without (?:chemicals|harsh chemicals|oven cleaner))"
                             r")\s*[?.!]*\s*$", re.I), True),
    # dogs and cats, everyday care (a second pet sweep, 2026-12-11: 32 of 40 went to the model); animal_facts.PETS_HOW
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"(?:how (?:often|much) (?:should|do) (?:i|we|you) feed (?:my |the |a |our )?(?:puppy|pup))"
                                r"|(?:how (?:often|much) (?:should|do) (?:i|we|you) feed (?:my |the |a |our )?(?:cat|kitten))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) crate train (?:my |the |a |our )?(?:dog|puppy|pup))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:stop|keep) (?:my |the |a |our )?(?:dog|puppy|pup) (?:from )?pull\w* (?:on )?(?:the |its |his |her )?leash|how (?:do|can|should) (?:i|we|you) (?:teach|train|get) (?:my |the |a |our )?(?:dog|puppy|pup) to walk (?:nicely )?on (?:a |the )?leash)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:stop|keep) (?:my |the |a |our )?(?:dog|puppy|pup) (?:from )?jump\w* (?:up )?on (?:people|me|guests|visitors))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:teach|train|get) (?:my |the |a |our )?(?:dog|puppy|pup) to come(?: when (?:called|i call))?|how (?:do|can|should) (?:i|we|you) teach (?:a )?recall)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:stop|keep) (?:my |the |a |our )?(?:dog|puppy|pup) (?:from )?bark\w* (?:at night|all night|at nothing)|why does (?:my |the |a |our )?(?:dog|puppy|pup) bark at night)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) clean (?:my |the |a |our )?(?:dog|puppy|pup)(?:'?s)? ears)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:brush|clean) (?:my |the |a |our )?(?:dog|puppy|pup)(?:'?s)? teeth)"
                                r"|(?:what (?:human )?foods? (?:are|is) (?:toxic|poisonous|bad|dangerous) (?:to|for) (?:dogs|my dog|cats|my cat|pets)|what (?:can'?t|shouldn'?t) (?:dogs|cats|my dog|my cat) eat)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if|when) (?:my |the |a |our )?(?:dog|puppy|cat|kitten) is (?:sick|ill|in pain|not well))"
                                r"|(?:how much exercise (?:does|do) (?:my |the |a |our )?(?:dog|puppy|pup)s? need)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) introduce (?:a )?new (?:dog|puppy) to (?:my |the |a |our )?(?:other |older )?(?:dog|dogs|puppy|pup)|how (?:do|can|should) (?:i|we|you) introduce (?:two )?dogs)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) keep (?:my |the |a |our )?(?:dog|puppy|pup) warm (?:in (?:the )?winter|in the cold|outside))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) keep (?:my |the |a |our )?(?:dog|puppy|pup) cool (?:in (?:the )?summer|in the heat|when it'?s hot))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:get|stop|keep) (?:my |the |a |our )?(?:dog|puppy|pup) (?:to stop |from )?dig\w*)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) socialize (?:a |my |the )?(?:puppy|pup|dog|kitten))"
                                r"|(?:when (?:should|do|can) (?:i|we|you) (?:spay|neuter|fix) (?:my |the |a |our )?(?:dog|puppy|cat|kitten)|what age (?:should|do) (?:i|we) (?:spay|neuter))"
                                r"|(?:how often (?:does|do) (?:a |my )?(?:dog|puppy|cat|kitten)s? (?:need|get) (?:shots|vaccines|vaccinations|boosters)|what shots (?:does|do) (?:a |my )?(?:dog|puppy|cat|kitten)s? need)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:litter (?:box )?train|train) (?:my |the |a |our )?(?:cat|kitten)(?: to use (?:a |the )?litter (?:box|pan))?)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:stop|keep) (?:my |the |a |our )?(?:cat|kitten) (?:from )?scratch\w* (?:the |my )?(?:furniture|couch|sofa|chair|carpet))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) introduce (?:a )?new (?:cat|kitten)|how (?:do|can|should) (?:i|we|you) introduce (?:two )?cats)"
                                r"|(?:(?:is it (?:ok|okay|good|a good idea) to (?:keep|get|have) (?:a )?barn cats?|should (?:i|we) (?:get|keep|have) (?:a )?barn cats?)|how (?:do|can|should) (?:i|we|you) (?:take care of|care for|keep|look after|start) (?:a |my |our )?barn cats?)"
                                r"|(?:what (?:house ?)?plants are (?:poisonous|toxic|dangerous|bad) (?:to|for) (?:cats|my cat|dogs|my dog|pets))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) give (?:my |the |a |our )?(?:dog|puppy|pup) (?:a )?(?:pill|tablet|medicine|meds))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) give (?:my |the |a |our )?(?:cat|kitten) (?:a )?(?:pill|tablet|medicine|meds))"
                                r"|(?:how old is (?:my |the |a |our )?(?:dog|puppy|pup) in (?:human|people) years|dog years to human years)"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:pick|choose|get|find) (?:a |the right )?(?:livestock )?guardian dog|what (?:is|'s) the best livestock guardian (?:dog|breed))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) (?:train|raise) (?:a |my |our )?(?:livestock )?guardian dog|how (?:do|can|should) (?:i|we|you) train (?:a |my )?(?:great pyrenees|anatolian|maremma))"
                                r"|(?:how (?:do|can|should) (?:i|we|you) trim (?:my |the |a |our )?(?:cat|kitten)(?:'?s)? (?:nails|claws))"
                                r"|(?:can (?:my |the |a |our )?(?:dog|puppy|cat)s? (?:stay|sleep|live|be) outside(?: in (?:the )?(?:cold|winter|snow))?)"
                                r"|(?:why (?:is|does) (?:my |the |our )?cat (?:keep )?(?:peeing|pooping|going) (?:outside|out of) (?:of )?(?:the |its |her |his )?litter ?box)"
                                r")\s*[?.!]*\s*$", re.I), True),
    # indoors (an indoor growing sweep, 2026-12-11: 30 of 40 went to the model); crop_growing.INDOOR_HOW decides
    ("grow_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"(?:why (?:are|is) (?:my |the )?(?:house ?plant|indoor plant|plant)(?:'?s)? leaves (?:turning |going )?yellow)"
                             r"|(?:how (?:often|much) (?:should|do) (?:i|we|you) water (?:my |the )?(?:house ?plants?|indoor plants?|plants? (?:indoors|inside)))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) repot (?:a |my |the )?(?:house ?plant|plant|pothos|snake plant|succulent|orchid|fiddle leaf fig))"
                             r"|(?:why (?:is|are) (?:my |the )?(?:house ?plants?|indoor plants?|plants?) (?:drooping|wilting|limp|droopy))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:get rid of|kill|stop|control) (?:fungus|soil) gnats)"
                             r"|(?:(?:what (?:are|causes) (?:the )?brown tips|why (?:are|do) (?:my |the )?(?:plant'?s? |house ?plant'?s? )?leaves? (?:have|getting|get|turning) brown tips|brown (?:leaf )?tips on (?:my |the )?(?:plant|house ?plant))(?: on (?:my |the )?(?:plant|house ?plant)(?:'?s)? leaves)?)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:propagate|root|take cuttings? (?:of|from)) (?:a |my |the )?(?:pothos|philodendron|spider plant|snake plant|tradescantia|houseplant))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:take care of|care for|look after|grow) (?:a |my |the )?snake plants?)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:take care of|care for|look after|grow) (?:a |my |the )?succulents?)"
                             r"|(?:why (?:is|are) (?:my |the )?succulents? (?:getting |growing |so )?(?:leggy|stretch\w*|tall and thin))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:keep|take care of|care for) (?:a |my |the )?fiddle ?leaf figs?(?: alive)?)"
                             r"|(?:how much (?:light|sun) (?:does|do) (?:a |my |the )?(?:house ?plants?|indoor plants?|plants? (?:indoors|inside))(?: needs?)?)"
                             r"|(?:how (?:far|close|high) (?:should|do) (?:a |my |the )?grow lights? (?:be )?(?:from|above|over) (?:my |the )?(?:seedlings|plants|seeds))"
                             r"|(?:how (?:long|many hours) (?:should|do) (?:i|we|you) (?:leave|keep|run|have) (?:my |the )?grow lights? on|how many hours of (?:light|grow light) do (?:seedlings|plants) need)"
                             r"|(?:when (?:should|do|can) (?:i|we|you) (?:transplant|plant out|move|pot up) (?:my |the )?seedlings)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) grow microgreens)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:grow|make) (?:bean |alfalfa |broccoli )?sprouts(?: in a (?:jar|mason jar))?)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) grow mushrooms (?:at home|indoors|inside)|how (?:do|can) (?:i|we) grow (?:oyster |shiitake )?mushrooms)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:start|make|set up) a kratky(?: hydroponic)? jar)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) make (?:a |my own )?self[- ]watering (?:pot|planter|container)s?)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:overwinter|keep|save) (?:my |the )?(?:pepper|chili|chile) plants?(?: (?:indoors|inside|over (?:the )?winter))?|how (?:do|can|should) (?:i|we|you) overwinter peppers)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:take care of|care for|look after) (?:a |my |the )?(?:christmas|thanksgiving|holiday) cactus)"
                             r"|(?:why (?:won'?t|doesn'?t|isn'?t) (?:my |the )?(?:christmas|thanksgiving|holiday) cactus (?:bloom|flower)\w*|how (?:do|can|should) (?:i|we|you) get (?:my |a |the )?(?:christmas|holiday) cactus to (?:bloom|flower))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:take care of|care for|look after) (?:an |my |the )?orchids?)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) get (?:an |my |the )?orchids? to (?:re-?bloom|bloom again|flower again)|why (?:won'?t|doesn'?t) (?:my |the )?orchid (?:re-?)?bloom)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:take care of|care for|look after|grow) (?:an |my |the )?aloe(?: vera)?(?: plant)?)"
                             r"|(?:is (?:my |the )?(?:house ?plant|plant) getting too much (?:sun|light)|too much (?:sun|light) (?:for|on) (?:my |a |the )?(?:house ?plant|plant))"
                             r"|(?:how (?:do|can|should) (?:i|we|you) (?:fix|treat|save (?:a plant|my plant) from|stop) root rot)"
                             r"|(?:what (?:potting )?(?:mix|soil) (?:should|do) (?:i|we) use(?: for)?(?: my| the)?(?: (?:house ?plants?|plants|pots|containers|succulents|seedlings))?|what potting mix)"
                             r"|(?:how (?:do|can|should) (?:i|we|you) make (?:my own |your own |homemade )?(?:potting (?:soil|mix)|seed starting mix))"
                             r")(?: (?:indoors|inside|at home|in (?:the )?winter))?\s*[?.!]*\s*$", re.I), True),
    # planting's own questions, no crop needed (a planting sweep, 2026-12-11); crop_growing.GARDEN_HOW decides
    ("grow_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"how deep (?:do|should) (?:i|you) (?:plant|sow) (?:the |my )?seeds"
                             r"|how (?:do|can|should) (?:i|we|you) save (?:my own )?(?:garden |vegetable |tomato |bean )?seeds"
                             r"|how (?:do|can|should) (?:i|we|you) (?:test|check) (?:old )?seeds? (?:for )?germination|are my old seeds (?:still )?good"
                             r"|how (?:do|can|should) (?:i|we|you) prune (?:my )?tomato(?:es| plants)?|should (?:i|you) (?:pinch|take) off (?:the )?tomato suckers|what are tomato suckers"
                             r"|how (?:do|can|should) (?:i|we|you) trellis (?:my )?(?:cucumbers|melons|pole beans|peas)"
                             r"|how often should (?:i|we) fertilize (?:my |the )?(?:garden|vegetables)"
                             r"|what (?:does|do) n-?p-?k (?:mean|stand for)|what do the numbers on fertilizer mean"
                             r")\s*[?.!]*\s*$", re.I), True),
    # the garden, a second round (a garden sweep, 2026-12-11: 21 of 40 went to the model); core/crop_growing.GARDEN_HOW decides
    ("grow_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"how (?:do|can|should|would) (?:i|we|you) (?:prevent|stop|avoid|treat|get rid of) (?:tomato |early |late )?blight(?: on (?:my )?tomato(?:es)?)?"
                             r"|why (?:are|is) my cucumbers? (?:so )?bitter"
                             r"|how (?:do|can|should|would) (?:i|we|you) harden off (?:my )?(?:seedlings|starts|transplants|plants)"
                             r"|what (?:should|do) (?:i|we) (?:fill|put in) (?:a |my |the )?raised (?:garden )?beds?(?: with)?|what soil (?:for|goes in) (?:a |my )?raised (?:garden )?beds?"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:improve|fix|amend|break up) (?:my )?clay(?: soil)?"
                             r"|how (?:do|can|should|would) (?:i|we|you) make (?:my |the )?soil more acid(?:ic)?|how (?:do|can|should|would) (?:i|we|you) (?:lower|reduce) (?:my |the )?soil(?:'s)? ph"
                             r"|how much compost (?:should|do) (?:i|we) (?:add|use|put)(?: (?:on|in|to) (?:my |the )?(?:garden|beds?))?"
                             r"|how (?:do|can|should|would) (?:i|we|you) make leaf mo(?:ld|uld)"
                             r"|how (?:do|can|should|would) (?:i|we|you) use chicken (?:manure|poop|droppings)(?: (?:in|on) (?:my |the )?garden)?"
                             r"|what(?:'s| is) companion planting|what grows well (?:with|next to|beside) (?:my )?[a-z]+(?: plants)?|what (?:goes|does) well (?:with|next to|beside) (?:my )?[a-z]+ (?:plants|in the garden)|what (?:should|can) (?:i|we) plant with (?:my )?[a-z]+"
                             r"|what (?:shouldn'?t|should not|can'?t) be planted together"
                             r"|how (?:do|can|should|would) (?:i|we|you) grow potato(?:es)? in (?:a |5[- ]gallon )?(?:buckets?|containers?|grow bags?|bags?|barrels?)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:grow|plant) garlic|how (?:do|can|should|would) (?:i|we|you) (?:grow|plant) sweet ?potato(?:es)?"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:extend|lengthen) (?:my |the )?(?:growing )?season"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:build|make) (?:a )?cold ?frame"
                             r"|what (?:can|should) (?:i|we) (?:grow|plant) (?:in|over|through) (?:the )?winter"
                             r"|how (?:do|can|should|would) (?:i|we|you) mulch (?:my |the )?(?:garden|beds|vegetables)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:set up|install|put in) (?:a )?drip (?:irrigation|system|lines?)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:keep|stop) (?:the )?weeds (?:down|out|under control)|how (?:do|can|should|would) (?:i|we|you) (?:control|get rid of) weeds(?: in (?:my |the )?garden)?"
                             r")\s*[?.!]*\s*$", re.I), True),
    # cleaning, a second round (a cleaning sweep, 2026-12-11: 22 of 40 went to the model); house_fixes.CLEANING decides
    # the house, a repair round (a repair sweep, 2026-12-11: 15 of 40 went to the model); house_fixes decides
    ("house_fix", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"how (?:do|can|should) (?:i|we|you) (?:replace|change) (?:a |the |my )?(?:faucet|shower) cartridge"
                             r"|how (?:do|can|should) (?:i|we|you) (?:fix|improve|increase) (?:my )?low water pressure|why is my water pressure (?:so )?low"
                             r"|how (?:do|can|should) (?:i|we|you) (?:replace|change) (?:a |the |my )?toilet(?:'s)? wax ring"
                             r"|how (?:do|can|should) (?:i|we|you) fix a (?:dripping|leaking|leaky) shower ?head"
                             r"|how (?:do|can|should) (?:i|we|you) re-?grout (?:the |my )?(?:tile|shower|bathroom|floor)?"
                             r"|how (?:do|can|should) (?:i|we|you) (?:fix|stop) (?:a |my |the )?(?:squeaky|creaky) floor"
                             r"|how (?:do|can|should) (?:i|we|you) clean (?:my |the )?gutters"
                             r"|how (?:do|can|should) (?:i|we|you) fix a window that won'?t stay (?:up|open)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:replace|fix) (?:a |the )?(?:window|door) screen|how (?:do|can|should) (?:i|we|you) (?:fix|patch) a hole in (?:a |my |the )?(?:window |door )?screen(?: door)?"
                             r"|how (?:do|can|should) (?:i|we|you) weather ?strip (?:a |my |the )?(?:door|window)"
                             r"|how (?:do|can|should) (?:i|we|you) insulate (?:an |my |the )?attic"
                             r"|how (?:do|can|should) (?:i|we|you) (?:replace|change) (?:a |my |the )?furnace filter"
                             r"|why won'?t my furnace (?:turn on|start|come on|kick on)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:fix|stop|patch) a (?:leaky|leaking) pipe"
                             r")\s*[?.!]*\s*$", re.I), True),
    ("house_fix", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"how (?:do|can|should) (?:i|we|you) (?:get|remove) (?:a |the )?(?:stains?|spots?) (?:out of|off|from) (?:a |my |the )?(?:shirt|clothes|pants|jeans|dress|t-?shirt)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:get|remove) (?:a )?(?:blood|grease|oil|motor oil|sweat|deodorant)(?: stains?)? (?:out of|off|from) (?:my |the )?(?:clothes|shirt|pants|jeans|fabric|sheets)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:get|remove) (?:the )?(?:sweat|deodorant|armpit|pit) stains(?: out)?"
                             r"|how (?:do|can|should) (?:i|we|you) get rid of (?:the |a )?(?:mildew|musty|sour) smell (?:in|on|from|out of) (?:my |the )?(?:towels|clothes|laundry)"
                             r"|why do (?:my |the )?(?:clothes|towels|laundry) (?:still )?(?:smell|stink)(?: (?:bad|musty|sour))?(?: after (?:washing|the wash|being washed))?"
                             r"|how (?:do|can|should) (?:i|we|you) clean (?:my |the |an |a )?(?:oven|microwave|mattress|dishwasher|grout)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:get|remove) (?:pet|dog|cat) hair (?:off|from|out of) (?:my |the )?(?:furniture|couch|sofa|clothes|carpet|car seats?)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:get|remove) mud (?:out of|off|from) (?:my |the )?(?:carpet|rug|couch)"
                             r"|how (?:do|can|should) (?:i|we|you) make (?:a |my own |some )?(?:homemade |natural |all[- ]purpose )?(?:cleaner|cleaning spray)"
                             r"|how (?:do|can|should) (?:i|we|you) clean (?:my |the )?(?:windows|mirrors|glass) (?:without|with no) streaks"
                             r"|how (?:do|can|should) (?:i|we|you) get rid of (?:stink ?bugs|bed ?bugs)"
                             r"|how (?:do|can|should) (?:i|we|you) wash (?:a |my |the )?(?:wool|woolen|merino|cashmere)(?: (?:sweater|socks|blanket))?"
                             r"|how (?:do|can|should) (?:i|we|you) get rid of (?:the |a )?(?:smoke|cigarette|tobacco) (?:smell|odor)(?: (?:in|out of|from) (?:a |my |the )?(?:house|home|car|room))?"
                             r"|how (?:do|can|should) (?:i|we|you) make (?:my own |some )?(?:homemade )?laundry (?:detergent|soap)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:clean|fix) (?:a |my |the )?(?:stinky|smelly) (?:sink |kitchen |bathroom |shower )?drain"
                             r"|how (?:do|can|should) (?:i|we|you) (?:get|remove) (?:candle )?wax (?:out of|off|from) (?:my |the )?(?:fabric|carpet|clothes|tablecloth|rug|couch)"
                             r"|how (?:do|can|should) (?:i|we|you) get rid of (?:the |a )?skunk smell"
                             r"|how (?:do|can|should) (?:i|we|you) get rid of (?:the )?(?:mice|mouse|rat) (?:smell|odor|droppings)|how (?:do|can|should) (?:i|we|you) clean up (?:mice|mouse|rat) droppings"
                             r")\s*[?.!]*\s*$", re.I), True),
    # keeping predators off the stock and critters out of the garden (a predator sweep, 2026-12-12: 22 of 40 went to
    # the model); core/animal_facts decides (`PREDATORS`), core/animal_care what got the birds
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) introduce (?:a |my |the )?(?:livestock )?guardian dog to (?:my |the )?(?:goats|sheep|herd|flock)|can (?:a )?donkeys? guard (?:my )?(?:sheep|goats|livestock)"
        r"|can (?:a )?llamas? guard (?:my )?(?:sheep|goats|livestock)|how (?:do|can|should) (?:i|we|you) (?:keep|protect) (?:the )?coyotes? (?:away )?from (?:my |the )?(?:sheep|goats|lambs|livestock)"
        r"|how (?:do|can|should) (?:i|we|you) keep coyotes away from (?:my |the )?(?:sheep|goats|lambs|livestock)|what(?:'s| is) hardware cloth|how (?:do|can|should) (?:i|we|you) (?:build|make|put) an apron around (?:a |the |my )?(?:chicken )?coop"
        r"|do (?:motion|solar|flashing|predator) lights keep predators away|how (?:do|can|should) (?:i|we|you) trap a (?:groundhog|woodchuck)"
        r"|is it legal to shoot (?:a )?(?:coyotes?|foxes|raccoons?) on my (?:property|land)|how (?:do|can|should) (?:i|we|you) keep stray dogs away from (?:my |the )?(?:livestock|chickens|goats|sheep)"
        r"|how (?:do|can|should) (?:i|we|you) keep (?:mountain lions|cougars|bobcats) away from (?:my |the )?(?:livestock|goats|sheep|chickens)|how (?:do|can|should) (?:i|we|you) keep owls from (?:killing|getting|eating) (?:my |the )?chickens"
        r"|what(?:'s| is) (?:an )?electric (?:poultry )?net(?:ting)?|how (?:do|can|should) (?:i|we|you) (?:keep|get rid of) skunks(?: away)?|how (?:do|can|should) (?:i|we|you) get rid of a skunk under (?:my |the )?(?:porch|deck|shed|house)"
        r"|how (?:do|can|should) (?:i|we|you) keep (?:squirrels|cats) out of (?:my |the )?garden|what does a fox den look like|how (?:do|can|should) (?:i|we|you) protect (?:my )?(?:baby goats|kids|lambs) from predators"
        r"|how (?:do|can|should) (?:i|we|you) protect (?:a |my |the )?garden from (?:wild|feral) (?:pigs|hogs)"
        r")\s*[?.!]*\s*$", re.I), True),
    ("animal_care", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) tell what killed (?:my |the )?(?:chickens?|hens?|birds?|ducks?)"
        r")\s*[?.!]*\s*$", re.I), True),
    # fish and plants on one water (an aquaponics sweep, 2026-12-12: 24 of 40 went to the model, and a power cut got
    # the fridge's answer); core/land_rules decides (`AQUA`, before the pond's rows); the greenhouse course keeps
    # cycling, pH and feeding
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"what(?:'s| is) the nitrogen cycle(?: in aquaponics)?|how (?:much|many) fish do (?:i|we) need per (?:gallon|liter)"
        r"|how many plants per fish(?: in aquaponics)?|what(?:'s| is) (?:a )?(?:grow|media) bed(?: aquaponics)?|what(?:'s| is) deep water culture"
        r"|what(?:'s| is) (?:nft|nutrient film technique)(?: in aquaponics)?|what(?:'s| is) a bell siphon|how (?:do|can|should) (?:i|we|you) (?:build|make) a bell siphon"
        r"|what(?:'s| is) ammonia toxicity(?: in fish)?|why (?:are|is) (?:my |the )?(?:fish|tilapia|catfish|trout|goldfish|koi) gasping(?: at the (?:surface|top))?"
        r"|how (?:do|can|should) (?:i|we|you) test (?:the )?water for (?:ammonia|nitrite|nitrate)|what (?:do|should) (?:i|we) feed (?:my )?tilapia"
        r"|what (?:water )?temperature do tilapia need|how (?:do|can|should) (?:i|we|you) keep (?:my )?fish warm (?:in|through|over) (?:the )?winter"
        r"|how (?:do|can|should) (?:i|we|you) (?:add|get more) oxygen (?:to|into|in) (?:a |my |the )?(?:fish tank|tank)|what size pump do (?:i|we) need for aquaponics"
        r"|how often should (?:i|we) (?:cycle|circulate|pump) (?:the )?water in aquaponics|why are my aquaponics plants (?:turning )?yellow"
        r"|do (?:i|we) need to add iron to aquaponics|how (?:do|can|should) (?:i|we|you) harvest (?:my )?tilapia|how (?:do|can|should) (?:i|we|you) breed tilapia|how (?:do|can|should) (?:i|we|you) make (?:homemade )?fish food|how (?:do|can|should) (?:i|we|you) (?:raise|grow) duckweed(?: for (?:fish|chicken|duck)? ?(?:food|feed))?"
        r"|how (?:do|can|should) (?:i|we|you) (?:raise|grow|farm) black soldier fl(?:y|ies)(?: larvae)?|what plants grow best in aquaponics|can (?:i|we) grow tomatoes in aquaponics"
        r"|what (?:to do|do (?:i|we) do|should (?:i|we) do) (?:if|when) the power goes out (?:in|with) (?:my )?aquaponics"
        r"|how (?:do|can|should) (?:i|we|you) clean (?:a |my |the )?fish tank(?: without killing (?:the |my )?fish)?"
        r")\s*[?.!]*\s*$", re.I), True),
    # keeping clean when the water or the toilet doesn't run (a sanitation sweep, 2026-12-12: 27 of 40 went to the
    # model); core/offgrid_rules decides (`SANITATION`), core/craft_rules the toothpaste and ash lye it already had;
    # lice and scabies stay health questions
    ("offgrid_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) (?:make|set up|rig) an? (?:emergency|bucket) toilet|what (?:do|should) (?:i|we) do with (?:the )?(?:human )?waste if the toilet (?:doesn'?t|won'?t) (?:work|flush)"
        r"|how (?:do|can|should) (?:i|we|you) (?:handle|deal with|dispose of) (?:human )?waste (?:after|in|during) (?:a |an )?(?:disaster|emergency|power outage)"
        r"|how (?:do|can|should) (?:i|we|you) (?:take a bath|bathe|wash (?:up|myself)) without (?:running )?water|how (?:do|can|should) (?:i|we|you) wash (?:my )?hair without (?:running )?water"
        r"|how (?:do|can|should) (?:i|we|you) (?:make|build|set up) (?:a )?hand ?washing station|what(?:'s| is) a tippy[- ]?tap|how (?:do|can|should) (?:i|we|you) make (?:homemade )?hand sanitizer"
        r"|how (?:do|can|should) (?:i|we|you) wash (?:the )?dishes without (?:running )?water|how (?:do|can|should) (?:i|we|you) set up (?:a )?(?:three|3)[- ]bucket (?:dish(?:washing)? )?system"
        r"|how (?:do|can|should) (?:i|we|you) sanitize (?:the )?dishes with bleach|how (?:do|can|should) (?:i|we|you) make (?:a )?(?:homemade )?(?:disinfectant|bleach) (?:spray|solution)"
        r"|how (?:do|can|should) (?:i|we|you) (?:get rid of|deal with|handle) (?:the )?(?:garbage|trash) (?:off[- ]grid|in the country|out here)|how (?:do|can|should) (?:i|we|you) burn (?:trash|garbage)(?: safely)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:dispose of|get rid of|bury) (?:a )?dead (?:animals?|livestock|chickens?|goats?|sheep|pigs?|cows?)"
        r"|how (?:do|can|should) (?:i|we|you) (?:keep|get) (?:the )?flies (?:down|away)(?: around the (?:house|barn|yard))?|how (?:do|can|should) (?:i|we|you) make a fly trap"
        r"|how (?:do|can|should) (?:i|we|you) make (?:reusable |cloth )?(?:menstrual|period) pads|how (?:do|can|should) (?:i|we|you) wash cloth diapers(?: by hand)?|how (?:do|can|should) (?:i|we|you) make a sawdust toilet"
        r"|how (?:do|can|should) (?:i|we|you) (?:keep|stay) clean (?:while|when) (?:camping|backpacking)"
        r"|how (?:do|can|should) (?:i|we|you) store (?:drinking )?water (?:safely )?(?:for drinking|for emergencies)?"
        r")\s*[?.!]*\s*$", re.I), True),
    ("craft_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) brush (?:my )?teeth without toothpaste|how (?:do|can|should) (?:i|we|you) make (?:my own |homemade )?toothpaste|how (?:do|can|should) (?:i|we|you) make (?:lye )?soap from (?:wood )?ashes|how (?:do|can|should) (?:i|we|you) make lye from (?:wood )?ashes"
        r")\s*[?.!]*\s*$", re.I), True),
    # growing under cover and stretching the season (a greenhouse and season sweep, 2026-12-12: 27 of 40 went to the
    # model); core/crop_growing decides (`COVER`); the greenhouse course's lessons answer theirs first
    ("grow_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) use a cold ?frame(?: in (?:the )?winter)?|what(?:'s| is) a (?:low|caterpillar) tunnel|how (?:do|can|should) (?:i|we|you) (?:use|put on) row cover"
        r"|what(?:'s| is) the best (?:greenhouse|hoop ?house) (?:plastic|film|covering)|how long does greenhouse (?:plastic|film) last"
        r"|how (?:do|can|should) (?:i|we|you) (?:anchor|secure|tie down) (?:a |my )?(?:hoop ?house|high tunnel|greenhouse)|what(?:'s| is) a hot ?bed|how (?:do|can|should) (?:i|we|you) (?:make|build) a (?:manure )?hot ?bed"
        r"|how (?:do|can|should) (?:i|we|you) water (?:a |my |the )?greenhouse|how (?:do|can|should) (?:i|we|you) (?:control|deal with|prevent) pests in (?:a |my |the )?greenhouse"
        r"|what(?:'s| is) a walipini|how (?:do|can|should) (?:i|we|you) build (?:an? )?(?:underground|pit|sunken) greenhouse|what(?:'s| is) a chinese (?:solar )?greenhouse"
        r"|how (?:do|can|should) (?:i|we|you) use (?:thermal mass|water barrels|water drums) in (?:a |my |the )?greenhouse|what(?:'s| is) succession (?:planting|sowing)"
        r"|how (?:do|can|should) (?:i|we|you) plant a fall garden|what vegetables (?:survive|can survive|handle|tolerate) (?:a )?(?:frost|freeze)|how (?:do|can|should) (?:i|we|you) use (?:a )?walls? of water"
        r"|what(?:'s| is) the persephone period|how (?:do|can|should) (?:i|we|you) start a greenhouse business|how big (?:a|of a) greenhouse do (?:i|we) need"
        r"|how (?:do|can|should) (?:i|we|you) insulate (?:a |my |the )?greenhouse|what(?:'s| is) bubble wrap insulation for (?:a )?greenhouse"
        r"|how (?:do|can|should) (?:i|we|you) prevent mold in (?:a |my |the )?greenhouse|how (?:do|can|should) (?:i|we|you) keep snow off (?:a |my |the )?(?:hoop ?house|high tunnel)"
        r")\s*[?.!]*\s*$", re.I), True),
    # clay, baskets, ink, paint and brooms (a crafts sweep, 2026-12-12: 29 of 40 went to the model); core/craft_rules
    # decides (`CLAY` first; dipped candles, a candle's wick, paper and a beeswax finish keep their older rows)
    ("craft_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) find clay(?: on (?:my|our|the) (?:land|property))?|how (?:do|can|should) (?:i|we|you) (?:process|clean|prepare) (?:wild |raw )?clay"
        r"|how (?:do|can|should) (?:i|we|you) make a (?:pinch|coil) pot|how (?:do|can|should) (?:i|we|you) (?:build|make|dig) a (?:pit|barrel) kiln|how hot does a (?:pit|barrel) (?:fire|kiln) get"
        r"|can (?:i|we|you) fire (?:pottery|pots|clay) in (?:a |my |the )?(?:wood ?stove|fireplace|oven)|why did (?:my|the) (?:pot|pottery) (?:crack|break|explode|burst)(?: in the (?:fire|kiln))?"
        r"|how long should (?:pottery|clay|a pot) dry before firing|is (?:wild clay |pit[- ]fired |homemade )?pottery food[- ]safe|what(?:'s| is) grog(?: in clay)?"
        r"|how (?:do|can|should) (?:i|we|you) make (?:my own |an? )?(?:wood )?ash glaze|how (?:do|can|should) (?:i|we|you) make (?:my own )?glaze from (?:wood )?ash"
        r"|how (?:do|can|should) (?:i|we|you) dip candles|what wick size do (?:i|we) need(?: for a candle)?"
        r"|how (?:do|can|should) (?:i|we|you) weave a basket from willow|when (?:do|should) (?:i|we|you) (?:harvest|cut) willow(?: for baskets)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:make|weave) a basket (?:from|out of|with) (?:vines|grapevines?|cattails)|how (?:do|can|should) (?:i|we|you) make a pine needle basket"
        r"|how (?:do|can|should) (?:i|we|you) make paper from plants|how (?:do|can|should) (?:i|we|you) make (?:ink from (?:black )?walnuts|(?:black )?walnut ink)"
        r"|how (?:do|can|should) (?:i|we|you) make (?:drawing |willow |vine )?charcoal(?: for drawing| sticks)?|how (?:do|can|should) (?:i|we|you) make (?:natural|homemade|milk) paint"
        r"|how (?:do|can|should) (?:i|we|you) make a (?:straw )?broom(?: from broom ?corn)?|how (?:do|can|should) (?:i|we|you) grow broom ?corn"
        r"|how (?:do|can|should) (?:i|we|you) make a bowl from a burl|how (?:do|can|should) (?:i|we|you) make (?:a )?beeswax wood finish"
        r"|how (?:do|can|should) (?:i|we|you) make a corn ?husk doll|how (?:do|can|should) (?:i|we|you) make a soap dish (?:from|out of) clay"
        r")\s*[?.!]*\s*$", re.I), True),
    # fleece to yarn to cloth (a fiber sweep, 2026-12-12: 29 of 40 went to the model); core/craft_rules decides
    # (`FIBER`, then the older carding, dye, felting, basket, cordage, knitting and crochet rows)
    ("craft_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) skirt (?:a |the |my )?fleece|how (?:do|can|should) (?:i|we|you) use (?:hand )?carders|how (?:do|can|should) (?:i|we|you) spin (?:yarn |wool )?(?:on|with) a drop spindle|how (?:do|can|should) (?:i|we|you) make a drop spindle"
        r"|how (?:do|can|should) (?:i|we|you) spin (?:yarn |wool )?on a spinning wheel|how (?:do|can|should) (?:i|we|you) ply (?:my )?yarn|how (?:do|can|should) (?:i|we|you) set the twist(?: in (?:my )?yarn)?"
        r"|what plants (?:make|give) (?:natural )?dyes?|what(?:'s| is) a mordant|how (?:do|can|should) (?:i|we|you) use alum as a mordant|how (?:do|can|should) (?:i|we|you) mordant (?:wool|yarn)(?: with alum)?"
        r"|how (?:do|can|should) (?:i|we|you) dye (?:wool |yarn )?with (?:onion skins|(?:black )?walnut hulls|indigo|woad)|how (?:do|can|should) (?:i|we|you) (?:wet|needle) felt(?: wool)?|how (?:do|can|should) (?:i|we|you) make (?:a )?felted soaps?"
        r"|how (?:do|can|should) (?:i|we|you) weave on a loom|how (?:do|can|should) (?:i|we|you) warp a loom|how (?:do|can|should) (?:i|we|you) (?:make|build) a (?:simple )?frame loom|what(?:'s| is) a rigid heddle(?: loom)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:make|weave) a willow basket|how (?:do|can|should) (?:i|we|you) (?:process|turn) flax into linen|how (?:do|can|should) (?:i|we|you) ret flax|how (?:do|can|should) (?:i|we|you) make rope from (?:plant )?fiber"
        r"|how (?:do|can|should) (?:i|we|you) knit for beginners|how (?:do|can|should) (?:i|we|you) cast on(?: knitting| in knitting| a knitting project)?|how (?:do|can|should) (?:i|we|you) start crocheting|how (?:do|can|should) (?:i|we|you) (?:make|braid) a (?:braided )?rug"
        r"|how (?:do|can|should) (?:i|we|you) store (?:raw )?fleeces?|how (?:do|can|should) (?:i|we|you) sell (?:my |our )?(?:wool|fleeces?)"
        r")\s*[?.!]*\s*$", re.I), True),
    # finding your way and being found (a navigation sweep, 2026-12-12: 33 of 40 went to the model); core/woods_rules
    # decides (`NAV`; topo maps and contour lines, and not getting lost, keep their older rows)
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"what(?:'s| is) (?:magnetic )?declination|how (?:do|can|should) (?:i|we|you) (?:follow|walk) a (?:compass )?bearing|how (?:do|can|should) (?:i|we|you) orient (?:a |the |my )?map"
        r"|how (?:do|can|should) (?:i|we|you) (?:triangulate|find) (?:my|our) (?:position|location)(?: (?:with|on) (?:a )?(?:map|compass))?|what do contour lines mean"
        r"|how (?:do|can|should) (?:i|we|you) read (?:utm|grid|mgrs) coordinates|how (?:do|can|should) (?:i|we|you) read latitude and longitude|how (?:do|can|should) (?:i|we|you) find (?:north|direction) (?:with|by|using) the stars"
        r"|how (?:do|can|should) (?:i|we|you) find (?:south|north) in the southern hemisphere|how (?:do|can|should) (?:i|we|you) use (?:a |my )?watch as a compass|how (?:do|can|should) (?:i|we|you) use the shadow[- ]stick(?: method)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:estimate|measure|tell) (?:the )?distance (?:i've |i have )?(?:walk\w*|hik\w*|on foot)|how (?:do|can|should) (?:i|we|you) (?:count|keep) (?:my )?paces|what(?:'s| is) a pace count"
        r"|how (?:do|can|should) (?:i|we|you) make (?:a )?(?:ranger beads?|pace counter|ranger bead pace counter)|how (?:do|can|should) (?:i|we|you) signal for help(?: in the woods| when lost)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:make|build) a signal fire|how (?:do|can|should) (?:i|we|you) use a signal mirror|what(?:'s| is) the (?:international |universal )?distress signal"
        r"|what(?:'s| is| are) the ground[- ]to[- ]air signals?(?: for help)?|how (?:do|can|should) (?:i|we|you) use a whistle (?:for help|to signal)|how (?:do|can|should) (?:i|we|you) avoid getting lost(?: hiking| in the woods)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:leave|make|write) a trip plan|how (?:do|can|should) (?:i|we|you) navigate (?:at night|in the dark|in (?:the )?fog|in a whiteout)"
        r"|what(?:'s| is) handrailing(?: in navigation)?|what(?:'s| is) aiming off(?: in navigation)?"
        r"|how (?:do|can|should) (?:i|we|you) use (?:a |my )?(?:gps|phone) without (?:cell )?(?:service|signal)|how (?:do|can|should) (?:i|we|you) (?:download|get|save) offline maps"
        r"|how far can (?:i|we|you) see to the horizon|how (?:do|can|should) (?:i|we|you) tell (?:the )?time by the sun"
        r"|how (?:many hours|much) (?:of )?daylight (?:are|is) left by (?:hand|my hand)|how (?:do|can|should) (?:i|we|you) cross a (?:river|creek|stream)(?: safely)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:estimate|tell) how far (?:away )?a (?:storm|thunderstorm|lightning strike) is"
        r")\s*[?.!]*\s*$", re.I), True),
    # radios, licences, antennas and staying in touch (a radio and communication sweep, 2026-12-12: 36 of 40 went to
    # the model, and a GMRS licence got "Compliance isn't kept"); core/offgrid_rules decides (`RADIO`), shielding
    # electronics from an EMP the woods' Faraday row
    ("offgrid_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) get (?:a |my )?ham(?: radio)? licen[cs]e|what(?:'s| is) the difference between gmrs and frs|what(?:'s| is) the difference between frs and gmrs"
        r"|do (?:i|we|you) need a licen[cs]e (?:for|to use) (?:a )?gmrs(?: radio)?|what ham radio should (?:i|we) (?:buy|get)(?: first)?"
        r"|how far (?:can|does|will) (?:a |my )?(?:handheld|hand ?held|walkie[- ]?talkie|two[- ]way|frs|gmrs)(?: radio)? (?:reach|go|transmit|talk)"
        r"|how (?:do|can|should) (?:i|we|you) (?:make|build) (?:a )?(?:dipole|j[- ]?pole)(?: antenna)?|how long should (?:a |my )?dipole(?: antenna)? be"
        r"|what(?:'s| is) (?:a )?(?:ham )?repeater|how (?:do|can|should) (?:i|we|you) program (?:a |my )?(?:baofeng|uv-?5r|handheld|ham radio)(?: radio)?"
        r"|what(?:'s| is) the emergency channel (?:on|for) (?:a )?cb(?: radio)?|what(?:'s| is) swr|how (?:do|can|should) (?:i|we|you) (?:check|test|measure) (?:my |the )?swr"
        r"|how (?:do|can|should) (?:i|we|you) ground (?:a |my |the )?(?:radio |ham |cb )?antenna|what does 73 mean(?: on (?:the )?(?:ham )?radio)?"
        r"|how (?:do|can|should) (?:i|we|you) use the (?:nato )?phonetic alphabet|what(?:'s| is) the (?:nato )?phonetic alphabet|how (?:do|can|should) (?:i|we|you) talk on (?:a |the )?ham radio"
        r"|what(?:'s| is) simplex|what(?:'s| is) (?:a )?noaa weather radio|how (?:do|can|should) (?:i|we|you) set up (?:a |my )?(?:noaa )?weather radio"
        r"|how (?:do|can|should) (?:i|we|you) (?:make|build) (?:a )?(?:crystal|foxhole) radio|how (?:do|can|should) (?:i|we|you) listen to short ?wave(?: radio)?"
        r"|what frequencies should (?:i|we) (?:monitor|listen to) in an emergency|how (?:do|can|should) (?:i|we|you) (?:set up|make) (?:a )?(?:family )?communications? plan(?: for (?:my|our) family)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:send|learn) morse(?: code)?|what(?:'s| is) winlink|how (?:do|can|should) (?:i|we|you) power (?:a |my )?(?:ham |cb )?radio off[- ]grid"
        r"|how far (?:does|can|will) (?:a |my )?cb(?: radio)? (?:reach|go|transmit)|what(?:'s| is) the best antenna for (?:a |my )?cb(?: radio)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:improve|increase|extend|boost) (?:my |our )?(?:walkie[- ]?talkie|handheld|radio|frs|gmrs)(?: radio)?(?:'s)? range"
        r"|what(?:'s| is) the (?:2|two)[- ]?(?:meter|metre|m) band|can (?:i|we|you) (?:talk|transmit) on (?:a )?ham radio without a licen[cs]e"
        r"|what(?:'s| is) aprs|how (?:do|can|should) (?:i|we|you) use (?:a )?satellite messenger|how (?:do|can|should) (?:i|we|you) get (?:a )?cell (?:signal|service) in (?:a )?(?:remote|rural) area"
        r"|how (?:do|can|should) (?:i|we|you) make (?:a |my )?(?:cell )?(?:signal )?booster work"
        r")\s*[?.!]*\s*$", re.I), True),
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) (?:protect|shield) (?:my )?electronics from (?:an )?(?:emp|solar (?:storm|flare))"
        r")\s*[?.!]*\s*$", re.I), True),
    # maple sap boiled, finished, filtered and kept, and nuts gathered and cracked; mushrooms in bags, straw and beds,
    # and grain milled and stored (a sugarbush, mushroom and grain sweep, 2026-12-12: 31 of 40 went to the model);
    # core/woods_rules decides the first (`SUGARBUSH`), core/making_facts the second (`GROWN`)
    ("maple_syrup", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how many taps (?:can|does|should) (?:a |one |my )?(?:sugar )?maple(?: tree)? (?:take|have|get)"
        r")\s*[?.!]*\s*$", re.I), True),
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) boil (?:down )?(?:the |my )?(?:maple )?sap|how (?:do|can) (?:i|we|you) (?:tell|know) when (?:maple )?syrup is (?:done|ready)"
        r"|how (?:do|can|should) (?:i|we|you) filter (?:maple )?syrup|how (?:do|can|should) (?:i|we|you) (?:store|keep) (?:maple )?sap|can (?:i|we|you) tap (?:other trees|trees other than maples?|trees besides maples?|box ?elders?|walnuts?|sycamores?)(?: besides maples?)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:can|jar|bottle|store) (?:maple )?syrup|can (?:i|we|you) boil (?:maple )?sap (?:indoors|inside|in the (?:house|kitchen))"
        r"|how (?:do|can|should) (?:i|we|you) process acorns(?: to eat)?|how (?:do|can|should) (?:i|we|you) (?:harvest|gather|crack|shell|process) hickory nuts|how (?:do|can|should) (?:i|we|you) (?:store|keep) chestnuts|how (?:do|can|should) (?:i|we|you) dry (?:nuts|walnuts|pecans|hickory nuts|hazelnuts)"
        r"|how (?:do|can|should) (?:i|we|you) (?:shell|crack) pecans(?: fast| quickly)?|how (?:do|can|should) (?:i|we|you) make (?:homemade )?(?:nut|almond|walnut|pecan|hazelnut|hickory) butter|how (?:do|can|should) (?:i|we|you) roast chestnuts"
        r")\s*[?.!]*\s*$", re.I), True),
    ("making_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) grow shiitake(?: mushrooms)? on logs|how (?:do|can|should) (?:i|we|you) inoculate (?:mushroom|shiitake) logs|what wood is (?:the )?best for (?:shiitake|mushroom) logs"
        r"|how (?:do|can|should) (?:i|we|you) make (?:a )?mushroom (?:grow )?bags?|how (?:do|can|should) (?:i|we|you) pasteuri[sz]e straw(?: for mushrooms)?|how (?:do|can|should) (?:i|we|you) (?:make|start|build) (?:a )?wine ?cap(?: mushroom)? bed"
        r"|how (?:do|can|should) (?:i|we|you) force (?:fruit )?(?:my )?shiitake logs(?: to fruit)?|how (?:do|can|should) (?:i|we|you) grow lion'?s mane(?: mushrooms?)?|how (?:do|can|should) (?:i|we|you) make (?:mushroom |grain )?spawn"
        r"|why is my mushroom (?:bag|jar|block) (?:green|turning green)|how (?:do|can|should) (?:i|we|you) mill (?:my|our) own flour|what (?:grain|flour) mill should (?:i|we) (?:buy|get)"
        r"|how (?:do|can|should) (?:i|we|you) store wheat berries(?: long[- ]term)?|how (?:do|can|should) (?:i|we|you) make (?:my own )?corn ?meal|how (?:do|can|should) (?:i|we|you) make whole wheat flour last|how (?:do|can|should) (?:i|we|you) grind corn(?: by hand)?|how (?:do|can|should) (?:i|we|you) make oat flour"
        r")\s*[?.!]*\s*$", re.I), True),
    # cooking over fire, coals and smoke (a fire cooking sweep, 2026-12-12: 31 of 40 went to the model);
    # core/kitchen_making decides (`FIRE`); a brisket's or shoulder's hours stay their own tool
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) (?:fix|restore|clean up|get rust off) (?:a )?rusty cast iron(?: pan| skillet)?|can (?:i|we|you) use soap on cast iron"
        r"|how (?:do|can|should) (?:i|we|you) (?:cook|bake)(?: bread| biscuits)? (?:with|in) (?:a )?dutch oven (?:over|on|in) (?:a |the )?(?:fire|coals|campfire)|how many (?:coals|briquettes) (?:for|on) (?:a )?dutch oven"
        r"|how (?:do|can|should) (?:i|we|you) cook (?:over|on) (?:a |an )?(?:camp ?fire|open fire|fire)|how (?:do|can|should) (?:i|we|you) (?:build|make|start) (?:a )?(?:cooking fire|fire pit for cooking)"
        r"|what wood is (?:the )?best for cooking|how (?:do|can|should) (?:i|we|you) (?:cook|bake) (?:on|in) (?:a )?wood (?:cook ?stove|cookstove)(?: oven)?"
        r"|how (?:do|can|should) (?:i|we|you) control the temperature (?:of|on) (?:a )?wood (?:cook ?stove|cookstove)|how (?:do|can|should) (?:i|we|you) (?:build|make) (?:an? )?(?:earth|pit) oven"
        r"|how (?:do|can|should) (?:i|we|you) roast (?:a )?(?:whole )?pig in the ground|how (?:do|can|should) (?:i|we|you) cook in (?:a )?pit|how (?:do|can|should) (?:i|we|you) (?:make|build) (?:a )?reflector oven"
        r"|how (?:do|can|should) (?:i|we|you) (?:make|build) (?:a )?(?:hay ?box|retained[- ]heat|thermal|fireless) cooker|what(?:'s| is) (?:a )?(?:retained[- ]heat|hay ?box|fireless) cooker"
        r"|how (?:do|can|should) (?:i|we|you) make (?:bannock|hardtack|johnny ?cakes|hoe ?cakes)|how (?:do|can|should) (?:i|we|you) (?:cook|smoke|grill) (?:a )?(?:fish|salmon|trout) on (?:a )?plank"
        r"|how (?:do|can|should) (?:i|we|you) (?:make|build) (?:a )?spit(?: for roasting)?|how (?:do|can|should) (?:i|we|you) make (?:cowboy )?coffee (?:over|on) (?:a )?(?:camp)?fire|how (?:do|can|should) (?:i|we|you) cook in foil (?:packets|packs)"
        r"|how (?:do|can|should) (?:i|we|you) (?:smoke meat in|build|make) (?:a )?smokehouse|what(?:'s| is) (?:the difference between )?cold smoking (?:vs\.?|and|or|versus) hot smoking"
        r"|what (?:wood ?chips|wood|chunks) (?:for|to use for) smoking|how (?:do|can|should) (?:i|we|you) keep (?:my |the )?smoker(?:'s)? temperature (?:steady|stable|even)"
        r"|how (?:do|can|should) (?:i|we|you) use (?:a )?charcoal chimney(?: starter)?"
        r")\s*[?.!]*\s*$", re.I), True),
    # water caught, stored, moved and cleaned (a water sweep, 2026-12-12: 19 of 40 went to the model, and a UV filter
    # got the homemade sand filter); core/offgrid_rules decides (`WATER`)
    ("offgrid_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) (?:set up|install|put in) (?:a )?rain ?barrels?|what(?:'s| is) (?:a )?first[- ]flush(?: diverter)?"
        r"|how (?:do|can|should) (?:i|we|you) keep (?:mosquitoes|algae) out of (?:a |my |the )?(?:rain ?barrels?|cisterns?|water tanks?)"
        r"|how (?:do|can|should) (?:i|we|you) (?:connect|link|join) rain ?barrels(?: together)?"
        r"|how (?:do|can|should) (?:i|we|you) winteri[sz]e (?:a |my |the )?rain ?barrels?|how (?:do|can|should) (?:i|we|you) (?:build|make) (?:a )?cistern|how (?:do|can|should) (?:i|we|you) chlorinate (?:a |my |the )?(?:cistern|water tank)"
        r"|what(?:'s| is) (?:a )?gravity[- ]?fed water system|how much pressure does gravity (?:give|make)"
        r"|how high does (?:a |my |the )?water tank need to be|how (?:do|can|should) (?:i|we|you) (?:make|build) (?:a )?berkey(?: style| type)? filter"
        r"|what(?:'s| is) sodis|how (?:do|can|should) (?:i|we|you) test (?:my |the )?(?:well )?water|what(?:'s| is) (?:a )?good tds(?: level)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:remove|get rid of|get) iron (?:out of|from) (?:my )?(?:well )?water|how (?:do|can|should) (?:i|we|you) (?:fix|treat|soften) hard water"
        r"|how (?:do|can|should) (?:i|we|you) (?:remove|get rid of|fix) (?:the )?(?:sulfur|rotten egg) smell (?:from|in) (?:my )?water"
        r"|how (?:do|can|should) (?:i|we|you) (?:install|put in|set up) (?:a )?uv (?:water )?(?:filter|system|light|steri\w*)"
        r"|how (?:do|can|should) (?:i|we|you) collect dew|can (?:i|we|you) drink pond water if (?:i|we|you) boil it"
        r")\s*[?.!]*\s*$", re.I), True),
    # rabbits (a rabbit sweep, 2026-12-12: 19 of 40 went to the model, and a doe eating her babies got a goat's
    # pregnancy); core/animal_facts decides (`RABBITS`, then its older rabbit rows in `STOCK`)
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how much (?:feed|pellets?) (?:does|do) (?:a |my |the |our )?rabbits?(?:'s?)? eat(?: a day)?|can rabbits (?:eat|live on) (?:just |only )?hay(?: only| alone)?"
        r"|should rabbits (?:live|be kept|be raised) in (?:a )?colon(?:y|ies)|how (?:do|can|should) (?:i|we|you) keep (?:a |my |the |our )?rabbits?(?:'s?)? warm(?: in (?:the )?winter)?"
        r"|when do (?:baby rabbits|kits|bunnies) open their eyes|why did my (?:doe|rabbit) (?:eat|kill) her (?:babies|kits|litter|young)"
        r"|when (?:do|should) (?:i|we) put (?:in )?the nest box(?: in)?|what(?:'s| is) (?:a )?(?:false|pseudo) pregnancy(?: in rabbits)?"
        r"|what(?:'s| is| are) (?:snuffles|ear mites|rhdv2?|coccidiosis|sore hocks)(?: in rabbits)?|how (?:do|can|should) (?:i|we|you) trim (?:a |my |the |our )?rabbits?(?:'s?)? nails"
        r"|what (?:do|should) (?:i|we) do with (?:the )?rabbit manure|can (?:i|we) put rabbit manure (?:straight |directly )?(?:on|in) (?:the|my) garden"
        r"|how (?:do|can|should) (?:i|we|you) (?:raise|keep) (?:rabbits|angora rabbits|angoras) on pasture|how (?:do|can|should) (?:i|we|you) (?:raise|keep) angora rabbits|how (?:do|can|should) (?:i|we|you) (?:harvest|pluck|shear) angora(?: wool)?"
        r"|can rabbits and chickens live together|how (?:do|can|should) (?:i|we|you) tell if (?:a |my |the |our )?rabbits?(?:'s?)? is pregnant"
        r")\s*[?.!]*\s*$", re.I), True),
    ("making_rule", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can|should) (?:i|we|you) tan (?:a |the )?rabbit (?:hides?|pelts?|skins?)\s*[?.!]*\s*$", re.I), True),
    # seed saving (a seed saving sweep, 2026-12-12: 24 of 40 went to the model, and two got other answers);
    # core/making_facts decides (`SEEDS`, then its older rows for tomatoes to lettuce and how many plants)
    ("making_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) ferment (?:tomato |cucumber )?seeds|how (?:do|can|should) (?:i|we|you) (?:save|collect) (?:carrot|beet|onion|cabbage|kale|leek|parsnip|corn|sunflower|herb|basil|dill|cilantro|flower|wildflower) seeds?"
        r"|what(?:'s| is| are) (?:an? )?(?:heirloom|hybrid|open[- ]pollinated) (?:seeds?|variet(?:y|ies))|what(?:'s| is) open[- ]pollinated"
        r"|can (?:i|we|you) save seeds? from (?:a )?hybrids?(?: plants?)?|what plants cross[- ]?pollinate"
        r"|how far apart (?:should i |do i |to )?plant (?:squash|corn|peppers|pumpkins)(?: varieties)? to (?:prevent|stop|avoid) crossing"
        r"|how (?:do|can|should) (?:i|we|you) isolate (?:plants|crops) for seed(?: saving)?|how many plants do (?:i|we) need to save seeds?(?: from)?"
        r"|what(?:'s| is) a biennial(?: for seed saving)?|how (?:do|can|should) (?:i|we|you) (?:store|dry) (?:saved )?seeds|can (?:i|we|you) freeze seeds"
        r"|how (?:do|can|should) (?:i|we|you) keep (?:bugs|weevils|insects) out of (?:stored |saved )?seeds|how (?:do|can|should) (?:i|we|you) start a seed (?:library|swap|bank)"
        r"|how (?:do|can|should) (?:i|we|you) save (?:seed )?potato(?:es)?(?: seed| for planting)?|how (?:do|can|should) (?:i|we|you) save garlic(?: for planting)?|how (?:do|can|should) (?:i|we|you) (?:save|start|grow|make) sweet potato slips"
        r"|how (?:do|can|should) (?:i|we|you) (?:winnow|thresh) (?:seeds|beans|peas)|what seeds are (?:the )?easiest to save|how (?:do|can|should) (?:i|we|you) label (?:saved )?seeds"
        r")\s*[?.!]*\s*$", re.I), True),
    # hides, leather and fiber (a hide and leather sweep, 2026-12-12: 29 of 40 went to the model); core/craft_rules
    # decides (`LEATHER`, then its older bark tanning, conditioning and wool rows); a deer hide's tanning stays
    # core/making_facts's outline
    ("craft_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) (?:brain[- ]?tan|flesh|salt|store) (?:a |the |my )?(?:deer )?(?:hide|pelt|skin)s?|how (?:do|can|should) (?:i|we|you) make (?:rawhide|buckskin|moccasins|sinew(?: thread)?|(?:a )?knife sheath|(?:a )?leather (?:pouch|bag))"
        r"|what(?:'s| is) the difference between rawhide and leather|how (?:do|can|should) (?:i|we|you) soften (?:a |the )?(?:tanned )?(?:hide|pelt|leather)"
        r"|how (?:do|can|should) (?:i|we|you) smoke (?:a |the )?(?:brain[- ]?tanned )?(?:hide|buckskin)|how (?:do|can|should) (?:i|we|you) tan (?:a |the )?(?:cow ?hide|cattle hide|sheep ?skin)"
        r"|how (?:do|can|should) (?:i|we|you) (?:sew|stitch) leather(?: by hand)?|what(?:'s| is) (?:a )?saddle stitch|what thread (?:do|should) (?:i|you) use for leather"
        r"|how (?:do|can|should) (?:i|we|you) (?:punch|make) holes in leather|how (?:do|can|should) (?:i|we|you) (?:cut|dye) leather|how (?:do|can|should) (?:i|we|you) (?:finish|burnish) (?:the )?leather edges"
        r"|how (?:do|can|should) (?:i|we|you) waterproof (?:my )?leather boots|how (?:do|can|should) (?:i|we|you) (?:fix|repair) (?:a )?(?:tear|rip|hole) in leather|how (?:do|can|should) (?:i|we|you) stretch leather"
        r"|what leather is (?:the )?best for (?:a )?wallet|what(?:'s| is) veg(?:etable)?[- ]tanned leather|how (?:do|can|should) (?:i|we|you) make (?:hide )?glue from hides?|how (?:do|can|should) (?:i|we|you) make hide glue"
        r"|how (?:do|can|should) (?:i|we|you) (?:care for|clean|condition) (?:a |my )?(?:leather )?saddle|how (?:do|can|should) (?:i|we|you) card wool"
        r")\s*[?.!]*\s*$", re.I), True),
    # ducks, geese, turkeys, guineas, quail and game birds (a poultry sweep, 2026-12-12: 15 of 40 went to the model,
    # and three were told "No flock in MIA yet"); core/animal_facts decides (`FOWL`, then its older rows in `STOCK`)
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"what(?:'s| is| are) the best duck breeds?(?: for (?:eggs|meat|laying))?|can ducks? eat chicken feed|why do ducklings need (?:extra )?niacin"
        r"|how (?:do|can|should) (?:i|we|you) tell (?:a )?(?:male|female|drake|hen) (?:duck )?from (?:a )?(?:male|female|drake|hen|duck)(?: duck)?|how cold can ducks (?:handle|take|stand|tolerate)"
        r"|what(?:'s| is| are) the best goose breeds?|are geese good (?:guard animals|guards|watch ?dogs)|how many eggs do (?:geese|quail) lay(?: a (?:year|day))?"
        r"|how (?:long|old) (?:until|before) (?:my )?turkeys are ready to (?:butcher|process)|what(?:'s| is) (?:a )?heritage turkey"
        r"|how much (?:space|room) do turkeys need|how (?:do|can|should) (?:i|we|you) (?:raise|keep) (?:guinea fowl|guineas|guinea hens|pheasants|peafowl|peacocks)"
        r"|are guinea(?: fowl|s)? good for ticks|how loud are guinea(?: fowl|s)?|how (?:do|can|should) (?:i|we|you) clip (?:a |my )?ducks?(?:'s|s')? wings"
        r")\s*[?.!]*\s*$", re.I), True),
    # trees (a tree sweep, 2026-12-12: 31 of 40 went to the model); felling and bucking core/woods_rules (`TREEWORK`),
    # planting and care core/land_rules (`TREES`); a fruit tree's pruning time stays core/orchard
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) (?:make|cut) (?:a |the )?(?:notch|face cut)(?: to fell a tree| when felling(?: a tree)?)?|what(?:'s| is) (?:a |the )?hinge(?: when felling(?: a tree)?| in felling)?"
        r"|how (?:do|can|should) (?:i|we|you) get (?:a |the )?tree down (?:that's|that is) (?:hung up|stuck|lodged)|what (?:do|should) (?:i|we) do (?:with|about) (?:a )?hung[- ]up tree"
        r"|how (?:do|can|should) (?:i|we|you) (?:limb|de-?limb) (?:a |the )?(?:tree|log)|how (?:do|can|should) (?:i|we|you) buck (?:a |the )?(?:log|tree)s?|what(?:'s| is) (?:a )?widow ?maker"
        r"|how (?:do|can|should) (?:i|we|you) tell if (?:a |the |my )?tree is (?:dead|dying|dangerous|hazardous|going to fall)"
        r"|how (?:do|can|should) (?:i|we|you) (?:take|cut|bring) down (?:a |the )?tree (?:near|close to|next to) (?:my |the |a )?(?:house|home|power ?lines?)"
        r")\s*[?.!]*\s*$", re.I), True),
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) plant (?:a |the )?(?:new )?trees?|when(?: is| should i)? (?:the )?(?:best )?(?:time to )?plant trees|when is the best time to plant (?:a )?trees?"
        r"|how often should (?:i|we) water (?:a |my |the )?new(?:ly planted)? trees?|should (?:i|we) stake (?:a |my |the )?new trees?"
        r"|how (?:do|can|should) (?:i|we|you) prune (?:a |the )?(?:shade )?trees?|how (?:do|can|should) (?:i|we|you) make (?:a )?proper pruning cut|should (?:i|we) (?:paint|seal) (?:the )?pruning cuts"
        r"|how (?:do|can|should) (?:i|we|you) (?:remove|cut off) (?:a )?(?:big|large|heavy) (?:branch|limb)|how (?:do|can|should) (?:i|we|you) (?:stop|kill) (?:the )?stump (?:sprouts|suckers|shoots)"
        r"|how (?:do|can|should) (?:i|we|you) (?:identify|id) (?:a )?trees?|how (?:do|can|should) (?:i|we|you) tell (?:an? )?(?:oak|maple) from (?:an? )?(?:oak|maple)|how fast do trees grow"
        r"|what trees grow (?:the )?fastest(?: for (?:a )?windbreak)?|how (?:do|can|should) (?:i|we|you) (?:plant|make|build) (?:a )?(?:windbreak|shelterbelt|hedgerow|living fence)"
        r"|what trees (?:are|would be) good (?:for firewood to plant|to plant for firewood)|how (?:do|can|should) (?:i|we|you) (?:coppice|pollard) trees|what(?:'s| is) (?:coppicing|pollarding)"
        r"|how (?:do|can|should) (?:i|we|you) grow (?:a )?trees? from (?:seed|a cutting|cuttings)|what(?:'s| is) wrong with my tree(?:'s)? leaves(?: turning brown)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:protect|keep) (?:my )?(?:young |new |small )?trees (?:from|safe from) deer"
        r")\s*[?.!]*\s*$", re.I), True),
    # horses (a horse sweep, 2026-12-12: 35 of 40 went to the model); core/animal_facts decides (`HORSES`, then its
    # older blanket and fence rows in `STOCK`); colic and founder say call the vet now
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how much (?:does it|would it|will it) cost to (?:keep|own|have|feed) (?:a |my |the |our )?horses?(?:'s?)?(?: a (?:year|month))?|how (?:do|can|should) (?:i|we|you) (?:pick out|clean) (?:a |my |the |our )?horses?(?:'s?)? hooves"
        r"|what(?:'s| is) thrush(?: in horses)?|what are (?:the )?signs of colic(?: in (?:a |my |the |our )?horses?(?:'s?)?)?|what (?:do|should) (?:i|we) do (?:if|when) (?:a |my |the |our )?horses?(?:'s?)? (?:has|have|gets?) colic"
        r"|how often (?:should|do) (?:i|we) (?:de-?worm|worm) (?:a |my |the |our )?horses?(?:'s?)?|what (?:vaccines|shots) (?:does|do) (?:a |my |the |our )?horses?(?:'s?)? need"
        r"|how often (?:do|does|should) (?:a |my |the |our )?horses?(?:'s?)? (?:need )?(?:their |its )?teeth floated|how (?:do|can|should) (?:i|we|you) tell (?:a |my |the |our )?horses?(?:'s?)? age by (?:its |their )?teeth"
        r"|what(?:'s| is) (?:laminitis|founder)(?: in horses)?|can horses eat grass clippings"
        r"|what plants are (?:poisonous|toxic) (?:to|for) horses|how (?:do|can|should) (?:i|we|you) blanket (?:a |my |the |our )?horses?(?:'s?)?(?: in (?:the )?winter)?|does (?:a |my |the |our )?horses?(?:'s?)? need a blanket(?: in (?:the )?winter)?"
        r"|how (?:do|can|should) (?:i|we|you) build (?:a )?(?:horse shelter|run[- ]?in(?: shed)?)|how big should (?:a )?(?:horse )?stall be|how (?:do|can|should) (?:i|we|you) (?:clean|muck(?: out)?) (?:a |the )?(?:horse )?stalls?"
        r"|what bedding is (?:the )?best for horses|how (?:high|tall) should (?:a )?horse fence be|what(?:'s| is) the best fenc(?:e|ing) for horses"
        r"|how (?:do|can|should) (?:i|we|you) catch (?:a |my |the |our )?horses?(?:'s?)? that (?:won'?t|doesn'?t want to) be caught|how (?:do|can|should) (?:i|we|you) (?:teach|train) (?:a |my |the |our )?horses?(?:'s?)? to lead|how (?:do|can|should) (?:i|we|you) tie (?:a |my |the |our )?horses?(?:'s?)?(?: up)?(?: safely)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:groom|saddle|bridle) (?:a |my |the |our )?horses?(?:'s?)?|how (?:do|can|should) (?:i|we|you) check (?:a |my |the |our )?horses?(?:'s?)? vital signs|how (?:do|can|should) (?:i|we|you) tell if (?:a |my |the |our )?horses?(?:'s?)? is (?:underweight|too thin|skinny)"
        r"|what(?:'s| is) (?:a )?body condition score for horses|can horses and (?:cattle|cows) share (?:a )?pasture"
        r"|how (?:do|can|should) (?:i|we|you) introduce (?:a )?new horse to (?:the |my )?herd|how (?:do|can|should) (?:i|we|you) load (?:a |my |the |our )?horses?(?:'s?)? (?:in|into|onto) (?:a |the )?trailer"
        r"|what(?:'s| is) (?:a )?coggins(?: test)?|what(?:'s| is) strangles"
        r")\s*[?.!]*\s*$", re.I), True),
    # hand tools and sharpening (a hand tools sweep, 2026-12-12: 26 of 40 went to the model); core/equipment_rules
    # decides (`TOOLCARE`); an axe, a maul and a knife on a stone stay core/woods_rules
    ("equipment_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) sharpen (?:a |my |the )?(?:hand )?plane (?:blade|iron)|how (?:do|can|should) (?:i|we|you) sharpen (?:my |the )?(?:pruning shears|pruners|secateurs|loppers|hedge shears)"
        r"|how (?:do|can|should) (?:i|we|you) sharpen (?:a |my )?knife (?:with|on) a whet ?stone|what angle (?:should|do) (?:i|you) sharpen (?:a |my )?(?:knife|knives|chisel|axe)(?: at)?"
        r"|how (?:do|can|should) (?:i|we|you) use a whet ?stone|what grit (?:whet ?stone|stone|sharpening stone)s? do (?:i|you) need|how (?:do|can|should) (?:i|we|you) flatten (?:a |my )?(?:whet ?stone|water ?stone|sharpening stone)"
        r"|how (?:do|can|should) (?:i|we|you) strop (?:a |my )?(?:knife|razor|blade)|how (?:do|can|should) (?:i|we|you) (?:sharpen|hone|peen) (?:a |my |the )?scythe(?: blade)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:hang|fit|put on) (?:an? )?(?:axe|hatchet|maul) head|how (?:do|can|should) (?:i|we|you) (?:replace|fix) (?:a |my |the )?(?:shovel|spade|rake|hoe|pitchfork|fork) handle"
        r"|how (?:do|can|should) (?:i|we|you) fix (?:a |my |the )?loose (?:hammer|sledge ?hammer|axe|hatchet) head|how (?:do|can|should) (?:i|we|you) (?:restore|clean up) (?:an )?(?:old )?hand ?saw"
        r"|how (?:do|can|should) (?:i|we|you) (?:sharpen|file) (?:a |my )?hand ?saw|how (?:do|can|should) (?:i|we|you) set the teeth on (?:a |my )?saw|how (?:do|can|should) (?:i|we|you) use (?:a )?(?:draw ?knife|froe|spoke ?shave)"
        r"|how (?:do|can|should) (?:i|we|you) (?:build|make) (?:a )?shaving horse|what (?:hand )?tools (?:does|do) (?:a |my )?homestead need|how (?:do|can|should) (?:i|we|you) (?:store|organi[sz]e) (?:my |the )?hand tools"
        r"|how (?:do|can|should) (?:i|we|you) oil (?:my |the )?(?:wooden |wood )?(?:tool )?handles|how (?:do|can|should) (?:i|we|you) use (?:a )?(?:grinding wheel|bench grinder)(?: safely)?|how (?:do|can|should) (?:i|we|you) dress (?:a )?grinding wheel"
        r"|how (?:do|can|should) (?:i|we|you) use a (?:metal |mill )?file|how (?:do|can|should) (?:i|we|you) clean (?:a )?file"
        r")\s*[?.!]*\s*$", re.I), True),
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can|should) (?:i|we|you) sharpen (?:a |my |the )?(?:splitting )?maul\s*[?.!]*\s*$", re.I), True),
    # roofs and siding (a roofing and siding sweep, 2026-12-12: 33 of 40 went to the model); core/shop_facts decides
    # (`ROOF`, then its older metal-roof and rafter rows); a leak, a missing shingle and ice dams keep their own tools
    ("shop_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"what (?:size |kind of |type of )?screws (?:for|do i use for|to use for) metal roof(?:ing)?|how much (?:should )?(?:overhang|over ?hang) (?:for|on) (?:a )?metal roof(?:ing)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:put|install|lay) (?:a )?metal roof(?:ing)? over (?:old |the |my )?shingles"
        r"|how (?:do|can|should) (?:i|we|you) (?:shingle|reroof|re-roof) (?:a |the |my )?roof|how (?:do|can|should) (?:i|we|you) (?:install|lay|put on) (?:asphalt |architectural )?shingles"
        r"|how many bundles (?:of shingles )?(?:are )?in a square|what(?:'s| is) a (?:roofing )?square(?: of shingles| in roofing)?"
        r"|what(?:'s| is) (?:a )?roof pitch|how (?:do|can|should) (?:i|we|you) (?:measure|find|figure out) (?:a |the |my )?roof(?:'s)? pitch"
        r"|what(?:'s| is) (?:a )?drip edge|what(?:'s| is) ice and water (?:shield|barrier)|how (?:do|can|should) (?:i|we|you) (?:install|lay|put down) (?:roofing felt|tar paper|(?:synthetic |roof )?underlayment)"
        r"|what(?:'s| is) (?:synthetic |roof )?underlayment|how (?:do|can|should) (?:i|we|you) (?:install )?flash(?:ing)? (?:around )?(?:a |the |my )?chimney|how (?:do|can|should) (?:i|we|you) install flashing around (?:a |the |my )?chimney"
        r"|how (?:do|can|should) (?:i|we|you) flash (?:a |the )?(?:vent|plumbing) (?:pipe|stack)|how (?:do|can|should) (?:i|we|you) (?:fix|stop|repair) (?:a )?leaking skylight"
        r"|how (?:do|can|should) (?:i|we|you) (?:install|put in|add) (?:a )?ridge vent|how (?:do|can|should) (?:i|we|you) (?:install|hang|put up) (?:the )?gutters|how much (?:slope|pitch|fall) (?:for|on|should) (?:the )?gutters(?: have)?"
        r"|how (?:do|can|should) (?:i|we|you) clean (?:the |my )?gutters(?: safely)?|how (?:do|can|should) (?:i|we|you) (?:install|put in|add) soffit vents|how (?:do|can|should) (?:i|we|you) (?:fix|replace|repair) (?:the )?rott(?:ed|en|ing) fascia(?: boards?)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:install|put up|hang) vinyl siding|how (?:do|can|should) (?:i|we|you) (?:fix|patch|repair) (?:a )?(?:hole|crack) in (?:the |my )?vinyl siding"
        r"|how (?:do|can|should) (?:i|we|you) (?:install|put up) board and batten(?: siding)?|how (?:do|can|should) (?:i|we|you) (?:fix|replace|repair) (?:the )?rott(?:ed|en|ing) siding|what(?:'s| is) house ?wrap"
        r"|how (?:do|can|should) (?:i|we|you) (?:install|put up) t[- ]?1[- ]?11(?: siding)?|how (?:do|can|should) (?:i|we|you) paint (?:the |my )?(?:wood |cedar )?siding"
        r"|how (?:do|can|should) (?:i|we|you) (?:build|install|put) (?:a )?roof on (?:a |the |my )?shed|how (?:do|can|should) (?:i|we|you) (?:build|cut|lay out) (?:roof )?rafters|what(?:'s| is) (?:a )?birds ?mouth(?: cut)?"
        r"|how (?:do|can|should) (?:i|we|you) build (?:a )?lean[- ]?to(?: roof| shed)?|is it safe to walk on (?:a )?metal roof"
        r")\s*[?.!]*\s*$", re.I), True),
    # natural building (a natural building sweep, 2026-12-12: 34 of 40 went to the model, and "the cob mix ratio" got
    # the two-stroke fuel mix); core/shop_facts decides (`NATURAL`)
    ("shop_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) build (?:a |my |our )?log (?:cabin|home|house)|how long (?:do|should) (?:the )?logs (?:need to )?dry(?: before building (?:a |the )?(?:log )?cabin)?"
        r"|what(?:'s| is) the best (?:wood|tree|logs?) (?:for|to build) (?:a )?log (?:cabin|home|house)"
        r"|how (?:do|can|should) (?:i|we|you) (?:notch|peel|debark|hew) (?:a |the )?logs?|what is a saddle notch|how (?:do|can|should) (?:i|we|you) chink (?:a |my |the )?log (?:cabin|home|house|walls?)"
        r"|how (?:do|can|should) (?:i|we|you) (?:build|make) (?:a |an |my )?(?:cob|straw ?bale|earth ?bag|adobe|cordwood|rammed earth|earth[- ]sheltered) (?:house|home|walls?|cottage|cabin)"
        r"|what(?:'s| is) the cob (?:mix )?(?:ratio|recipe|mix)|how (?:do|can|should) (?:i|we|you) (?:make|mix) cob"
        r"|how (?:do|can|should) (?:i|we|you) plaster (?:a |my |the )?straw ?bale(?: walls?| house)?|what is (?:lime|earthen|clay) plaster|how (?:do|can|should) (?:i|we|you) (?:make|mix) (?:lime|earthen|clay|mud) plaster"
        r"|what is rammed earth|how (?:do|can|should) (?:i|we|you) make adobe(?: bricks)?|what is (?:a )?cordwood(?: masonry| wall)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:build|raise) (?:a )?timber[- ]?frame(?: house| barn)?|what is (?:a )?mortise and tenon(?: joint)?|how (?:do|can|should) (?:i|we|you) peg (?:a )?timber[- ]?frame"
        r"|how (?:do|can|should) (?:i|we|you) (?:build|make) (?:a )?(?:sod|living|green|thatched) roof|how (?:do|can|should) (?:i|we|you) (?:make|split|rive) (?:wooden |wood |cedar )?(?:shingles|shakes)"
        r"|how deep (?:do|should) pole barn posts (?:go|be)|how (?:do|can|should) (?:i|we|you) (?:build|make) (?:a )?rocket mass heater"
        r"|how (?:do|can|should) (?:i|we|you) (?:build|make) (?:a )?(?:cob|clay|earth|mud) (?:oven|pizza oven)|how (?:do|can|should) (?:i|we|you) (?:make|lay|pour|seal|finish) (?:an? )?(?:earthen|earth|dirt) floor"
        r"|what is wattle and daub"
        r")\s*[?.!]*\s*$", re.I), True),
    # concrete and masonry (a concrete and masonry sweep, 2026-12-12: 34 of 40 went to the model); core/shop_facts
    # decides (`CONCRETE`, then its older slab, post, retaining-wall and French-drain rows); "how much concrete for..."
    # stays core/house_sums's sums
    ("shop_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) (?:mix|finish|seal|stain|cure) concrete(?: by hand| in a wheelbarrow)?"
        r"|what(?:'s| is) the (?:mix )?ratio (?:for|of) (?:concrete|mortar)|what is the mortar ratio|what(?:'s| is) the concrete (?:mix )?ratio"
        r"|do (?:i|we|you) need rebar in (?:a |my |the )?(?:concrete )?(?:slab|driveway|patio|pad)"
        r"|how (?:do|can|should) (?:i|we|you) pour (?:concrete )?footings|how (?:deep|wide|thick) should (?:the |my |a )?footings? be|what(?:'s| is) the frost (?:line|depth)"
        r"|when can (?:i|we|you) (?:walk|drive|park) on (?:new |fresh |the )?concrete"
        r"|how (?:do|can|should) (?:i|we|you) (?:keep|stop) concrete from cracking|what are (?:control|expansion) joints"
        r"|how (?:do|can|should) (?:i|we|you) pour concrete in (?:cold|winter|the cold)(?: weather)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:fix|repair|fill|patch) (?:a )?crack(?:s)? in (?:the |my )?concrete|how (?:do|can|should) (?:i|we|you) (?:patch|repair|resurface) (?:a |the |my )?concrete (?:floor|slab|steps?|driveway|walk)"
        r"|how (?:do|can|should) (?:i|we|you) (?:lay|stack|build with) (?:concrete |cinder )?blocks|how (?:do|can|should) (?:i|we|you) mix mortar|how (?:do|can|should) (?:i|we|you) (?:repoint|tuck ?point) (?:brick|a brick wall|bricks)"
        r"|how (?:do|can|should) (?:i|we|you) build (?:a )?(?:dry[- ]stack(?:ed)? )?stone wall|how (?:do|can|should) (?:i|we|you) (?:lay|install) pavers|what (?:base )?goes under pavers"
        r"|(?:what is |what's )?quikrete (?:vs\.?|or|versus) sakrete|how much does (?:a|an 80 lb|one) bag of concrete cover"
        r"|what(?:'s| is) the difference between cement and concrete|how (?:do|can|should) (?:i|we|you) (?:build|make|set up) (?:concrete )?forms(?: for (?:a )?(?:slab|concrete|pad))?"
        r"|how (?:do|can|should) (?:i|we|you) (?:make|build|pour) (?:a )?concrete counter ?top|what is hydraulic cement"
        r"|how (?:do|can|should) (?:i|we|you) waterproof (?:a |my |the )?(?:block|basement|foundation) wall"
        r"|how (?:do|can|should) (?:i|we|you) level (?:the )?ground for (?:a )?shed|what(?:'s| is) (?:a )?gravel pad for (?:a )?shed|how (?:do|can|should) (?:i|we|you) build (?:a )?gravel pad(?: for (?:a )?shed)?"
        r"|how (?:do|can|should) (?:i|we|you) pour (?:a )?concrete pad for (?:a )?hot tub|what is (?:a )?french drain"
        r")\s*[?.!]*\s*$", re.I), True),
    # knots, rope and rigging (a knots and rigging sweep, 2026-12-12: 32 of 40 went to the model); core/woods_rules
    # decides knots and rope, core/equipment_rules straps, chains and winches; the bowline, clove and trucker's hitch
    # stay core/bushcraft's lesson
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) tie (?:a |an )?(?:taut[- ]?line hitch|square knot|reef knot|figure[- ]?(?:of[- ])?(?:eight|8)(?: knot| loop)?|sheet bend|timber hitch|prusik(?: knot)?|slip ?knot|half hitch(?:es)?|rolling hitch|cleat hitch|(?:alpine )?butterfly (?:knot|loop))"
        r"|how (?:do|can|should) (?:i|we|you) (?:tie|join|connect) two ropes(?: together)?"
        r"|what knot (?:for|should i use for|do i use for) (?:a )?hammock"
        r"|how (?:do|can|should) (?:i|we|you) (?:whip|seal|finish) the end of (?:a )?rope|how (?:do|can|should) (?:i|we|you) (?:keep|stop) (?:a )?rope (?:from )?fraying"
        r"|what (?:rope|kind of rope) is (?:the )?strongest|which rope is (?:the )?strongest"
        r"|(?:nylon|polyester) (?:or|vs\.?|versus) (?:nylon|polyester) rope"
        r"|what(?:'s| is) paracord (?:good|used) for|what(?:'s| is) paracord"
        r"|what(?:'s| is) (?:a |the )?working load limit|what(?:'s| is) (?:the )?difference between working load (?:limit )?and breaking strength"
        r"|how (?:do|can|should) (?:i|we|you) coil (?:a |the )?rope"
        r"|how (?:do|can|should) (?:i|we|you) tie (?:a )?rope (?:to|around) (?:a )?tree"
        r"|how (?:do|can|should) (?:i|we|you) tie a knot that (?:won'?t|doesn'?t|will not) slip"
        r"|what(?:'s| is) the strongest knot"
        r")\s*[?.!]*\s*$", re.I), True),
    ("equipment_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) (?:use|thread|tighten|release|loosen) (?:a )?ratchet strap"
        r"|how (?:do|can|should) (?:i|we|you) use (?:a )?(?:come[- ]?along|cable puller|chain binder|load binder|boomer)"
        r"|how (?:do|can|should) (?:i|we|you) (?:make|rig|build|set up) (?:a )?(?:pulley system|block and tackle)"
        r"|what(?:'s| is) mechanical advantage"
        r"|how (?:do|can|should) (?:i|we|you) (?:lift|move) (?:something|anything|a) heavy(?: [a-z]+)? (?:alone|by (?:my|your)self|on (?:my|your) own)"
        r"|what grade (?:of )?chain (?:should|do) (?:i|we) use(?: for [a-z ]{3,25})?"
        r"|what(?:'s| is) a carabiner rated (?:for|to)|how much (?:weight )?(?:can|does) a carabiner hold"
        r"|how (?:do|can|should) (?:i|we|you) use (?:a )?winch(?: safely)?"
        r")\s*[?.!]*\s*$", re.I), True),
    # compost and soil (a compost and soil sweep, 2026-12-12: 31 of 40 went to the model); core/crop_growing decides,
    # core/land_rules wood ash
    ("grow_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"what(?:'s| is) the (?:ratio|mix) of (?:greens? to browns?|browns? to greens?)(?: in compost)?|what(?:'s| is) the c:?n ratio(?: for compost)?"
        r"|why (?:does|is) (?:my |the )?compost (?:smell(?:ing|y)?|stink(?:ing|s)?)(?: (?:bad|so bad))?"
        r"|why (?:is|isn'?t|won'?t) (?:my |the )?compost (?:not )?(?:heating up|getting hot|heat up|get hot|breaking down)"
        r"|how hot should (?:my |the )?compost (?:pile )?get"
        r"|how often should (?:i|we|you) turn (?:my |the )?compost(?: pile)?"
        r"|can (?:i|we|you) compost (?:meat|bones|fish|dairy|cheese|grease|manure|horse manure|cow manure|dog poop|cat poop)"
        r"|is (?:dog|cat|pet) (?:poop|waste|feces) (?:safe|ok|okay|good) (?:to compost|for (?:the )?(?:compost|garden))"
        r"|how long should (?:chicken|horse|cow|goat) manure (?:age|sit|compost)"
        r"|how (?:do|can|should) (?:i|we|you) make compost tea|what(?:'s| is) compost tea"
        r"|what(?:'s| is) vermicompost(?:ing)?|how (?:do|can|should) (?:i|we|you) (?:start|make|set up) a worm (?:bin|farm)"
        r"|what(?:'s| is) biochar"
        r"|what(?:'s| is) hugelkultur|how (?:do|can|should) (?:i|we|you) (?:build|make) a hugelkultur(?: bed)?"
        r"|what(?:'s| is) sheet mulching|how (?:do|can|should) (?:i|we|you) (?:do )?(?:sheet mulch(?:ing)?|lasagna garden(?:ing)?)"
        r"|how (?:do|can|should) (?:i|we|you) raise (?:the |my )?soil(?:'s)? ph|how (?:do|can|should) (?:i|we|you) make (?:my )?soil less acid(?:ic)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:fix|improve|amend) sandy soil"
        r"|what does nitrogen do (?:for|to) plants"
        r"|what(?:'s| is) (?:a )?soil amendment|what(?:'s| is) green manure"
        r"|is sawdust (?:good|bad|ok|okay) for (?:the |my )?garden"
        r"|how (?:do|can|should) (?:i|we|you) use coffee grounds in (?:the |my )?garden|are coffee grounds good for (?:the |my )?garden"
        r"|what(?:'s| is) humus"
        r"|how (?:do|can|should) (?:i|we|you) (?:increase|build|add|improve) (?:the )?organic matter(?: in (?:my |the )?soil)?"
        r"|what(?:'s| is| are) mycorrhiza[el]?"
        r"|what(?:'s| is) bokashi|what(?:'s| is) (?:a )?cold compost(?: pile)?"
        r")\s*[?.!]*\s*$", re.I), True),
    ("grow_rule", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is| does) n-?p-?k(?: mean)?)\s*[?.!]*\s*$", re.I), True),
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|can|should) (?:i|we|you) use wood ashe?s? in (?:the |my )?garden)\s*[?.!]*\s*$", re.I), True),
    # small engines (a small engine sweep, 2026-12-12: 20 of 40 went to the model); core/equipment_rules decides
    ("equipment_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) (?:adjust|tune) (?:a |my |the )?chain ?saw(?:'s)? carb(?:uretor)?"
        r"|what (?:kind of |type of )?oil (?:goes in|does|do i use (?:in|for)|should i use (?:in|for)) (?:a |my |the )?(?:lawn ?mower|mower|riding mower|small engine|tiller|generator|snow ?blower)(?: take| use)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:clean|replace|change) (?:an? |my |the )?air (?:filter|cleaner)(?: on (?:a |my |the )?[a-z ]{3,20})?"
        r"|how (?:do|can|should) (?:i|we|you) (?:replace|change|fix) (?:a |my |the )?fuel lines?(?: on (?:a |my |the )?[a-z ]{3,20})?"
        r"|why (?:does|did|do) (?:my |the )?(?:engine|mower|lawn ?mower|chain ?saw|weed ?eater|trimmer|generator|tiller) (?:run|start)s? (?:and |then )+(?:die|stop|quit|stall)s?"
        r"|what(?:'s| is) (?:a )?primer bulb"
        r"|how (?:do|can|should) (?:i|we|you) (?:check|test) (?:the )?compression(?: on (?:a |my |the )?[a-z ]{3,20})?"
        r"|how (?:do|can|should) (?:i|we|you) (?:fix|unflood|clear) (?:a |my |the )?flooded (?:engine|mower|lawn ?mower|chain ?saw|small engine)"
        r"|how (?:do|can|should) (?:i|we|you) (?:change|replace) (?:a |my |the )?(?:riding mower|lawn tractor|mower deck|deck|drive) belt"
        r"|why (?:won'?t|doesn'?t|isn'?t) (?:my |the )?(?:riding mower|lawn tractor|zero[- ]turn)(?: mower)? (?:move|go|drive|moving)"
        r"|how (?:do|can|should) (?:i|we|you) jump(?: start)? (?:a |my |the )?(?:riding mower|lawn tractor)(?: battery)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:adjust|set|change|level) (?:the )?(?:riding mower |mower )?deck(?: height)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:maintain|service|take care of) (?:a |my |the )?(?:log splitter|snow ?blower)"
        r"|how (?:do|can|should) (?:i|we|you) (?:change|replace) (?:the )?tiller tines"
        r"|how (?:do|can|should) (?:i|we|you) (?:change|check) (?:the |my |a )?generator(?:'s)? oil"
        r"|how often (?:should|do) (?:i|we|you) (?:run|exercise|start) (?:a |my |the )?(?:portable )?generator"
        r"|what(?:'s| is) a (?:two|2)[- ]?(?:stroke|cycle) engine"
        r"|how (?:do|can) (?:i|we|you) tell if (?:an |my |the )?engine is (?:a )?(?:two|2)[- ]?(?:stroke|cycle) or (?:a )?(?:four|4)[- ]?(?:stroke|cycle)"
        r"|how (?:do|can|should) (?:i|we|you) fix (?:a |my |the )?leaking carb(?:uretor)?|why is (?:my |the )?carb(?:uretor)? leaking(?: gas)?"
        r")\s*[?.!]*\s*$", re.I), True),
    # buying land, starting out, and a farm as a business (a land and starting sweep, 2026-12-12: 31 of 40 went to the
    # model); core/land_rules decides the land's, core/money_rules the business's
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"what (?:should|do) (?:i|we|you) look for when buying (?:land|property|acreage|a homestead)"
        r"|what(?:'s| is) (?:a )?perc(?:olation)? test|what are mineral rights|what(?:'s| is) (?:an? )?(?:conservation )?easement"
        r"|what(?:'s| is) (?:a )?(?:land |property |boundary )?survey"
        r"|how (?:do|can) (?:i|we|you) (?:check|find out|look up) (?:the )?zoning(?: (?:for|on) (?:land|property|a property|my land))?"
        r"|how (?:do|can) (?:i|we|you) (?:check|tell|know|find out) if (?:the |a )?(?:land|property) floods"
        r"|how (?:do|can) (?:i|we|you) check (?:the )?water rights|what are water rights"
        r"|what(?:'s| is) a deed restriction|should (?:i|we) buy raw land"
        r"|how (?:do|can) (?:i|we|you) finance (?:land|acreage|a farm|raw land)|what(?:'s| is) (?:owner|seller) financing"
        r"|what does it cost to put in a driveway|how much does (?:a |it cost to put in a )?(?:gravel )?driveway cost"
        r"|how much does it cost to (?:run|bring|get) (?:power|electricity) to (?:land|my land|the property|a property)"
        r"|what should (?:i|we) do first on (?:a |my |our )?(?:new )?(?:homestead|land|farm)"
        r"|how (?:do|can|should) (?:i|we|you) (?:plan|design|lay out) (?:a |my |our )?homestead(?: layout)?"
        r"|what(?:'s| is| are) permaculture zon(?:ing|es)"
        r"|can (?:i|we|you) homestead on (?:one|an|1|half an|two|2) acres?"
        r"|what(?:'s| is) the hardest part of homesteading"
        r"|how (?:do|can) (?:i|we|you) homestead (?:while|and) work(?:ing)? (?:a )?full[- ]time(?: job)?"
        r"|how (?:do|can) (?:i|we|you) make money (?:homesteading|from (?:a |my )?homestead)"
        r"|how (?:do|can) (?:i|we|you) find land with (?:no|few) restrictions"
        r")\s*[?.!]*\s*$", re.I), True),
    ("money_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"what(?:'s| is) (?:an? )?(?:agricultural|farm|ag) (?:tax )?exemption"
        r"|how (?:do|can) (?:i|we|you) get a farm (?:tax ?id|ein)(?: number)?"
        r"|what(?:'s| is) a farm stand|how (?:do|can) (?:i|we|you) (?:start|set up) a farm stand"
        r"|how (?:do|can) (?:i|we|you) sell (?:meat|beef|pork|lamb) legally|can (?:i|we) sell (?:my own )?(?:meat|beef|pork) legally"
        r"|what(?:'s| is) (?:a )?(?:usda|state)[- ]inspected (?:processor|plant|butcher)|what(?:'s| is) (?:a )?custom[- ]exempt (?:processor|butcher)"
        r"|how (?:do|can) (?:i|we|you) get (?:farm|homestead) insurance|do (?:i|we) need farm insurance"
        r"|what(?:'s| is) an llc for a farm|should (?:my|our|a) farm be an llc"
        r"|how (?:do|should|can) (?:i|we|you) keep farm records"
        r"|what(?:'s| is) (?:a|the) homestead exemption"
        r")\s*[?.!]*\s*$", re.I), True),
    # fishing and trapping (a fishing sweep, 2026-12-12: 18 of 40 went to the model); core/woods_rules decides
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) catch (?:crappie|bluegill|bream|sunfish|panfish)"
        r"|what size hooks? (?:should|do) (?:i|we) use(?: for [a-z ]{3,20})?"
        r"|how (?:do|can|should) (?:i|we|you) cast (?:a )?(?:spinning|spincast|spin cast|baitcast(?:ing)?) reel"
        r"|what (?:pound|lb) (?:test )?(?:fishing )?line (?:should|do) (?:i|we) use(?: for [a-z ]{3,20})?"
        r"|how (?:do|can|should) (?:i|we|you) fish (?:a |my |the |our )?(?:farm )?pond"
        r"|how (?:do|can|should) (?:i|we|you) (?:set|run) (?:a |up a )?(?:trot ?line|jug ?lines?)"
        r"|how (?:do|can|should) (?:i|we|you) (?:dig|find|get|catch) (?:for )?(?:worms|nightcrawlers|crawlers)(?: for bait)?"
        r"|how (?:do|can|should) (?:i|we|you) keep (?:bait |my )?(?:worms|nightcrawlers|crawlers) alive(?: for bait)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:raise|farm|breed) (?:nightcrawlers|worms|red wigglers)(?: for bait)?"
        r"|how (?:do|can|should) (?:i|we|you) catch (?:minnows|(?:a )?(?:crawfish|crayfish|crawdads?))"
        r"|is it safe to walk on (?:the )?ice"
        r"|what traps? (?:should|do) (?:i|we) use for (?:a )?coyotes?"
        r"|how (?:do|can|should) (?:i|we|you) skin (?:a )?(?:raccoon|coon|muskrat|fox|possum|opossum)"
        r"|how (?:do|can|should) (?:i|we|you) stretch (?:a )?(?:fur|pelt|hide)"
        r"|how (?:do|can|should) (?:i|we|you) gig (?:for )?(?:bull)?frogs"
        r")\s*[?.!]*\s*$", re.I), True),
    # bees and honey, two (a bee sweep three, 2026-12-12: 19 of 40 went to the model); core/animal_facts decides
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can) (?:i|we|you) (?:tell|know) (?:if|when) (?:the |my )?(?:honey|frames?) (?:is|are) capped"
        r"|what(?:'s| is) (?:the )?(?:moisture|water) content (?:of|in) honey|how much (?:moisture|water) (?:is|should be) in honey"
        r"|how (?:do|can|should) (?:i|we|you) (?:bottle|jar) (?:my |the |our )?honey"
        r"|how (?:do|can|should) (?:i|we|you) make (?:creamed|whipped|spun) honey"
        r"|how (?:do|can|should) (?:i|we|you) (?:inspect|check) (?:a |my |the |our )?(?:bee ?)?hives?"
        r"|how (?:do|can|should) (?:i|we|you) (?:use|light) (?:a |my |the )?smoker(?: for (?:the )?bees)?"
        r"|what(?:'s| is| does) (?:a )?laying worker(?: mean)?"
        r"|how (?:do|can) (?:i|we|you) tell if (?:my |the )?(?:bees|hive) (?:is|are) (?:getting ready|about|going|preparing) to swarm"
        r"|how (?:do|can|should) (?:i|we|you) do (?:an? )?(?:alcohol wash|sugar roll|mite (?:wash|count))(?: for (?:varroa )?mites)?"
        r"|how (?:do|can|should) (?:i|we|you) treat (?:for )?(?:varroa|mites) with oxalic(?: acid)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:keep|get rid of) wax moths?(?: out)?"
        r"|what(?:'s| is) fondant(?: for bees)?"
        r"|how many (?:honey )?supers (?:do|should) (?:i|we) (?:need|have|use)"
        r"|what(?:'s| is) a queen excluder"
        r"|why (?:are|is) (?:my |the )?bees? robbing|how (?:do|can) (?:i|we|you) stop (?:bees )?robbing"
        r"|what (?:do|should) (?:i|we|you) do (?:if|when) (?:i|you) (?:get|got) stung(?: by (?:a )?bees?)?"
        r"|how (?:do|can|should) (?:i|we|you) combine (?:two )?(?:hives|colonies)"
        r"|where (?:should|do|can) (?:i|we) (?:put|place) (?:a |my |the )?(?:bee ?hives?|hives?|bees)"
        r"|how (?:do|can|should) (?:i|we|you) make (?:a )?(?:bee waterer|water source for (?:my |the )?bees)"
        r")\s*[?.!]*\s*$", re.I), True),
    # soap, candles, salves and the home apothecary (a home-making sweep, 2026-12-12: 27 of 40 went to the model);
    # core/craft_rules decides
    ("craft_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) make (?:hot[- ]process|cold[- ]process|liquid|lye|homemade) soap(?: safely)?"
        r"|what(?:'s| is) (?:the )?(?:superfat(?:ting)?|trace)(?: in soap(?: making)?)?"
        r"|how (?:do|can|should) (?:i|we|you) make lye (?:from|out of|with) (?:wood )?ashe?s?"
        r"|why is (?:my |the )?soap (?:soft|mushy|crumbly|cracked|cracking|brittle|sticky)"
        r"|what (?:oils?|fats?) (?:are|is) (?:the )?best (?:for|in) soap(?: making)?"
        r"|how (?:do|can|should) (?:i|we|you) make laundry (?:soap|detergent) (?:from|with|out of) (?:a )?bar soap"
        r"|how (?:do|can|should) (?:i|we|you) (?:add|use) essential oils? (?:to|in) soap|how (?:do|can|should) (?:i|we|you) scent soap"
        r"|how (?:do|can|should) (?:i|we|you) choose (?:a |the )?(?:candle )?wick(?: size)?"
        r"|why (?:does|is|did) (?:my |the )?candle tunnel(?:l?ing)?"
        r"|how (?:do|can|should) (?:i|we|you) infuse (?:an? )?oil with herbs|how (?:do|can|should) (?:i|we|you) make (?:an? )?(?:herbal|infused) oil"
        r"|how (?:do|can|should) (?:i|we|you) make (?:an? )?(?:lotion|body butter|deodorant|tincture|beeswax wraps?|shampoo bars?|tooth ?paste|tooth powder|bath bombs?|poultice|oil lamp|rush ?lights?|soap molds?|natural dyes?|fire cider)"
        r"|how (?:do|can|should) (?:i|we|you) make (?:beeswax|tallow|dipped|taper|hand[- ]dipped) candles"
        r"|how (?:do|can|should) (?:i|we|you) make (?:my own )?herbal tea(?: blends?)?"
        r"|how (?:do|can|should) (?:i|we|you) dry (?:fresh |my |garden )?herbs"
        r"|how (?:do|can|should) (?:i|we|you) dye (?:wool|yarn|fabric) (?:with plants|naturally)"
        r")\s*[?.!]*\s*$", re.I), True),
    # milk and cheese, the udder and the milk stand (a dairy sweep, 2026-12-12: 27 of 40 went to the model);
    # core/kitchen_making decides the kitchen's, core/animal_facts the herd's
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"is (?:drinking )?raw milk (?:safe|dangerous)(?: to drink)?|how long does (?:raw|fresh) (?:goat |cow )?milk (?:last|keep)(?: in the fridge)?"
        r"|how (?:do|should|can) (?:i|we|you) strain (?:the |fresh |raw )?milk"
        r"|how (?:do|should|can) (?:i|we|you) (?:cool|chill) (?:the |fresh |raw )?milk(?: fast| quickly)?"
        r"|how (?:do|can) (?:i|we|you) (?:keep|stop) (?:my )?goat milk (?:from )?(?:tasting )?goaty|why (?:does|is) (?:my )?goat milk (?:taste )?goaty"
        r"|how (?:do|can|should) (?:i|we|you) separate (?:the )?cream(?: from (?:the )?milk)?"
        r"|how (?:do|can|should) (?:i|we|you) make (?:cottage cheese|ch[eè]vre|paneer|sour cream|cheddar(?: cheese)?)"
        r"|what(?:'s| is) rennet"
        r"|how (?:do|can|should) (?:i|we|you) make ice cream (?:from|with) (?:fresh |raw |goat |our |my )?(?:own )?milk"
        r"|how (?:do|can|should) (?:i|we|you) (?:age|wax) (?:a |my |the )?(?:homemade )?cheese"
        r"|how (?:do|can) (?:i|we|you) (?:make (?:the )?(?:leftover )?whey useful|use (?:the )?(?:leftover )?whey)|what (?:do|can|should) (?:i|we|you) do with (?:the )?(?:leftover )?whey"
        r"|how (?:do|should|can) (?:i|we|you) (?:clean|wash|sanitize) (?:a |my |the )?milk(?:ing)? (?:pail|bucket|equipment|jars)"
        r"|how (?:do|can|should) (?:i|we|you) freeze (?:goat |cow |raw |fresh )?milk|can (?:i|we|you) freeze (?:goat |cow |raw )?milk"
        r"|how (?:do|can|should) (?:i|we|you) make goat(?:'?s)? milk soap"
        r")\s*[?.!]*\s*$", re.I), True),
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"what(?:'s| is) mastitis|what are the signs of mastitis"
        r"|how (?:do|can|should) (?:i|we|you) (?:test|check) (?:for )?mastitis|what(?:'s| is) (?:the |a )?(?:california mastitis test|cmt)"
        r"|(?:how|when) (?:do|should|can) (?:i|we|you) dry (?:off|up) (?:a |my |the |our )?(?:goats?|does?|cows?)"
        r"|how (?:do|should|can) (?:i|we|you) use (?:a )?milking machine|what(?:'s| is) (?:a )?milk(?:ing)? stand"
        r")\s*[?.!]*\s*$", re.I), True),
    # butchering and meat (a butchering sweep, 2026-12-12: 24 of 40 went to the model); core/kitchen_making decides
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"(?:what|which) (?:temperature|temp|heat) (?:to|should (?:i|we|you)|do (?:i|we|you)) scald (?:a |my |the )?(?:chickens?|birds?|turkeys?)(?: at)?"
        r"|how (?:do|should|can) (?:i|we|you) scald (?:a |my |the )?(?:chickens?|birds?)(?: for plucking)?"
        r"|how long should (?:a |my |the )?(?:chickens?|birds?|turkeys?) (?:rest|sit|age) before (?:freezing|cooking|eating)"
        r"|how (?:do|can|should) (?:i|we|you) (?:butcher|slaughter|process) (?:a |my |the |our )?(?:pig|hog)(?: at home)?"
        r"|how (?:do|can|should) (?:i|we|you) scrape (?:a |the )?(?:pig|hog)"
        r"|what(?:'s| is) (?:the )?hanging weight|what does hanging weight mean"
        r"|what(?:'s| is) dry[- ]aging(?: beef)?|how (?:do|can|should) (?:i|we|you) dry[- ]age beef"
        r"|what(?:'s| is) the (?:ratio|percentage) of fat to lean in sausage|how much fat (?:goes |should go )?in sausage"
        r"|how (?:do|can|should) (?:i|we|you) stuff (?:sausage )?casings|how (?:do|can|should) (?:i|we|you) stuff sausages?"
        r"|how (?:do|can|should) (?:i|we|you) cure (?:a |my |the )?(?:country |fresh )?ham"
        r"|what(?:'s| is) (?:pink curing salt|pink salt for curing|curing salt|prague powder(?: #?[12])?|cure #?[12])"
        r"|how much (?:pink |curing |pink curing )?(?:salt|cure)(?: #?[12])? (?:per|a) (?:pound|lb) (?:of meat)?"
        r"|how much curing salt per pound of meat"
        r"|how (?:do|can|should) (?:i|we|you) vacuum seal (?:meat|venison|beef|pork|chicken)"
        r"|how (?:do|can|should) (?:i|we|you) grind (?:my own |our own |your own )?(?:meat|beef|hamburger|venison|pork)"
        r"|what cuts (?:of beef are there|do (?:i|we|you) get from a (?:steer|cow|beef))"
        r"|what cuts (?:of pork are there|do (?:i|we|you) get from a (?:pig|hog))"
        r"|how (?:do|can|should) (?:i|we|you) make head cheese"
        r"|how (?:do|can|should) (?:i|we|you) (?:butcher|process|dress) (?:a |my |the )?(?:turkey|duck|goose|goat|lamb|sheep)"
        r"|how (?:do|can|should) (?:i|we|you) make (?:corned beef|pemmican|pastrami)"
        r"|how (?:do|can|should) (?:i|we|you) (?:salt[- ]?cure|cure) meat without (?:a )?(?:fridge|refrigerat\w*|power|electricity|freezer)"
        r")\s*[?.!]*\s*$", re.I), True),
    ("hang_time", re.compile(r"^\s*(?:hey mia,? )?how long (?:should|do|does) (?:i |we |you )?(?:let )?(?:a )?beef(?: carcass)? hang\s*[?.!]*\s*$", re.I), True),
    # hay, grain and field crops (a field crop sweep, 2026-12-11: 32 of 40 went to the model); core/land_rules decides
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how long (?:does|should) (?:the )?hay (?:need to )?dry(?: before (?:baling|i bale it))?"
        r"|why (?:does|do|can|did) (?:wet )?hay (?:catch fire|combust|burn|heat up)"
        r"|how (?:do|should) (?:i|we|you) store (?:hay|hay bales|round bales|square bales)"
        r"|how many bales(?: of hay)? (?:per|an|a) acre"
        r"|what(?:'s| is) the difference between grass hay and alfalfa|grass hay or alfalfa"
        r"|how (?:do|can) (?:i|we|you) tell if (?:the |my )?hay is (?:moldy|mouldy|bad)"
        r"|what(?:'s| is) (?:haylage|baleage|silage)|how (?:do|can) (?:i|we|you) make (?:silage|haylage|baleage)"
        r"|how much seed corn (?:per|an|a) acre|when should (?:i|we) plant field corn"
        r"|how (?:do|can) (?:i|we|you) grow (?:wheat|oats|barley|sorghum|buckwheat|alfalfa|hemp|popcorn|flax|milo)"
        r"|when (?:do|should) (?:i|we) plant (?:winter |spring )?(?:wheat|oats|barley)"
        r"|how (?:do|can) (?:i|we|you) harvest (?:wheat|oats|barley|grain) by hand"
        r"|how (?:do|can) (?:i|we|you) (?:thresh|winnow) (?:grain|wheat|oats|barley)"
        r"|what(?:'s| is) (?:a )?cover crop|how (?:do|should) (?:i|we|you) plant clover as (?:a )?cover crop"
        r"|how much nitrogen does corn need"
        r"|how (?:do|should) (?:i|we|you) store grain|how (?:do|can) (?:i|we|you) keep weevils out of (?:my )?(?:grain|flour|wheat)"
        r"|what(?:'s| is) no[- ]till(?: farming)?"
        r"|how (?:do|should) (?:i|we|you) (?:use|calibrate) (?:a )?(?:broadcast )?(?:seeder|seed spreader|spreader)"
        r"|what(?:'s| is) (?:a )?(?:grain|seed) drill"
        r"|how (?:do|can) (?:i|we|you) test (?:grain|corn|wheat) moisture"
        r")\s*[?.!]*\s*$", re.I), True),
    # the farm pond and its fish (a pond sweep, 2026-12-11: 35 of 40 went to the model); core/land_rules decides
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"what (?:fish|kind of fish) should (?:i|we) (?:stock|put) in (?:my |the |a |our )?(?:farm )?pond"
        r"|how many fish (?:per|an|a) acre(?: in (?:a |my )?pond)?"
        r"|how (?:do|can) (?:i|we|you) (?:get rid of|kill|control|stop) (?:the )?(?:algae|scum|cattails|weeds|duckweed) in "
        r"(?:my |the |a |our )?pond"
        r"|why is (?:my |the |our )?pond(?: water)? (?:green|muddy|cloudy|murky|brown)"
        r"|how (?:do|can) (?:i|we|you) clear (?:up )?(?:my |the )?(?:muddy |cloudy |murky )?pond(?: water)?"
        r"|what causes (?:a )?fish kills?(?: in (?:a |my )?pond)?"
        r"|how (?:do|should) (?:i|we|you) aerate (?:a |my |the |our )?pond|do (?:i|we) need (?:a )?pond aerator"
        r"|how (?:do|should|often) (?:i|we|you) feed (?:my |the )?pond fish|what do (?:bluegill|bass|catfish|sunfish) eat"
        r"|how (?:do|can) (?:i|we|you) (?:raise|grow|farm) (?:catfish|tilapia|trout|crawfish|crayfish|koi|perch)"
        r"(?: in (?:a |my )?pond)?"
        r"|what(?:'s| is) aquaponics|what fish (?:are|is) (?:the )?best for aquaponics"
        r"|how (?:do|should) (?:i|we|you) test (?:my |the )?pond water"
        r"|how (?:do|can) (?:i|we|you) (?:stop|fix|seal) (?:a |my |the )?pond (?:from )?leak(?:ing)?"
        r"|what(?:'s| is) (?:a )?pond liner"
        r"|how (?:do|can) (?:i|we|you) keep (?:my |the |a )?pond from freezing"
        r"|how (?:do|can) (?:i|we|you) keep (?:the )?herons? (?:away from|off|out of) (?:my |the )?pond"
        r"|how (?:do|should) (?:i|we|you) (?:keep|make|build) (?:a )?stock tank pond"
        r"|can (?:i|we|you) swim in (?:my |the |a |our )?(?:farm )?pond"
        r"|how (?:do|should) (?:i|we|you) stock (?:a |my |the )?pond(?: with (?:bass|bluegill|catfish|fish))?"
        r"|when should (?:i|we) stock (?:my |the |a )?pond"
        r"|what(?:'s| is) (?:a )?pond overflow pipe"
        r"|how (?:do|can) (?:i|we|you) (?:raise|grow) duckweed(?: for (?:feed|chickens|ducks|fish))?"
        r"|how (?:do|should) (?:i|we|you) fertili[sz]e (?:a |my |the )?pond"
        r"|what (?:are|is) (?:a )?grass carp"
        r"|how big should (?:a |my )?pond be"
        r"|how (?:do|can) (?:i|we|you) make (?:a )?(?:small )?(?:backyard |garden )?pond"
        r"|how (?:do|should) (?:i|we|you) harvest (?:the )?fish (?:from|in) (?:my |the )?pond"
        r")\s*[?.!]*\s*$", re.I), True),
    # the house's wiring, a second round (an electrical sweep, 2026-12-11: 23 of 40 went to the model);
    # core/house_fixes decides
    ("house_fix", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"what(?:'s| is| are) (?:an? )?(?:gfci|gfi|ground[- ]fault)(?: outlets?| breakers?| receptacles?)?"
        r"|where (?:do|does) (?:i|we|you|a house) need gfci(?: outlets?)?|where are gfci(?: outlets?)? required"
        r"|what(?:'s| is| are) (?:an? )?(?:afci|arc[- ]fault)(?: breakers?)?"
        r"|why (?:are|is|do) (?:my |the |our )?lights? (?:keep )?flicker(?:ing)?"
        r"|can (?:i|we|you) put (?:a )?20[- ]?amp (?:outlet|receptacle) on (?:a )?15[- ]?amp circuit"
        r"|how many (?:outlets|receptacles) (?:can|should) (?:be|go|i put) on (?:one|a|a single) circuit"
        r"|how (?:do|can) (?:i|we|you) (?:change|replace|swap|convert) (?:a )?(?:ceiling )?light (?:fixture )?(?:to|with|for) "
        r"(?:a )?(?:ceiling )?fan"
        r"|what does (?:a )?hot[- ](?:and[- ])?neutral reverse(?:d)? mean|what(?:'s| is) reverse(?:d)? polarity"
        r"|how (?:do|can) (?:i|we|you) test (?:an |my |the )?outlets?"
        r"|how (?:do|should) (?:i|we|you) use (?:a )?non[- ]?contact (?:voltage )?tester"
        r"|what(?:'s| is) (?:a )?ground(?:ing)? wire|why do (?:i|we) have (?:two|2)[- ]prong(?:ed)? outlets"
        r"|how (?:do|can) (?:i|we|you) (?:add|install|put in) (?:an? )?(?:new |extra )?outlet"
        r"|what(?:'s| is) (?:a )?sub[- ]?panel"
        r"|how (?:do|should) (?:i|we|you) label (?:my |the |a )?(?:breaker )?(?:panel|breakers)"
        r"|is it safe to use extension cords? (?:permanently|all the time|long[- ]term)"
        r"|what(?:'s| is) (?:a )?surge (?:protector|suppressor)|do (?:i|we) need (?:a )?whole[- ]house surge protector"
        r"|how (?:do|should) (?:i|we|you) install (?:a )?smoke (?:detector|alarm)"
        r"|why is (?:my |the )?smoke (?:detector|alarm) (?:chirping|beeping)"
        r"|what(?:'s| is) (?:a )?junction box"
        r"|how (?:do|can) (?:i|we|you) fix (?:a )?loose (?:outlet|receptacle)"
        r"|what(?:'s| is) knob[- ](?:and|&)[- ]tube(?: wiring)?"
        r")\s*[?.!]*\s*$", re.I), True),
    # plumbing, a second round (a plumbing sweep, 2026-12-11: 24 of 40 went to the model); core/house_fixes decides,
    # core/water_system an outdoor spigot, core/winter_house frozen pipes
    ("house_fix", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|should) (?:i|we|you) use (?:a )?(?:drain )?(?:snake|auger)"
        r"|how (?:do|can) (?:i|we|you) (?:adjust|lower|raise|set) the water level in (?:a |my |the )?toilet(?: tank)?"
        r"|why is (?:my |the )?toilet(?: tank)? sweating"
        r"|how (?:do|can) (?:i|we|you) (?:replace|change) (?:a |my |the )?toilet (?:fill valve|ballcock)"
        r"|how (?:do|can) (?:i|we|you) (?:replace|install|change) (?:a |my |the )?(?:kitchen |bathroom )?(?:sink )?faucet"
        r"|what(?:'s| is) (?:a )?p[- ]?trap|how (?:do|can) (?:i|we|you) fix (?:a )?(?:leaky|leaking) p[- ]?trap"
        r"|how (?:do|can) (?:i|we|you) (?:shut|turn) off (?:the )?water to (?:my |the |our )?(?:house|home)"
        r"|where(?:'s| is) (?:my |the |our )?main water (?:shut ?off|valve)"
        r"|how (?:do|should) (?:i|we|you) use (?:a )?(?:sharkbite|push[- ]?fit)(?: fittings?)?"
        r"|what(?:'s| is) the difference between pex[- ]?a and pex[- ]?b"
        r"|how (?:do|can) (?:i|we|you) fix low hot water pressure|why is (?:my )?hot water pressure (?:low|weak)"
        r"|why is there no hot water|why (?:don'?t|do) (?:i|we) (?:have|get) no hot water"
        r"|how long do (?:water heaters|hot water heaters|tank water heaters) last"
        r"|what size (?:hot )?water heater do (?:i|we) need"
        r"|should (?:i|we) get (?:a )?tankless(?: water heater)?|(?:is|are) (?:a )?tankless water heaters? worth it"
        r"|how (?:do|can) (?:i|we|you) (?:fix|stop) water hammer|why (?:are|do) (?:my |the )?pipes (?:bang|banging|knock|knocking)"
        r"|how (?:do|can) (?:i|we|you) (?:install|replace) (?:a )?(?:new )?shower (?:valve|mixing valve)"
        r"|how (?:do|can) (?:i|we|you) fix (?:a )?slow[- ]draining (?:sink|tub|bathtub|shower|drain)"
        r"|how (?:do|should) (?:i|we|you) clean (?:a |my |the )?shower ?head"
        r"|how (?:do|can) (?:i|we|you) (?:stop|fix) (?:a |my |the )?toilet (?:from )?rocking"
        r"|what(?:'s| is) (?:a )?backflow preventer"
        r")\s*[?.!]*\s*$", re.I), True),
    ("water_rule", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can) (?:i|we|you) fix (?:a |my |the )?running (?:outdoor|outside) "
                              r"(?:spigot|faucet|tap)\s*[?.!]*\s*$", re.I), True),
    ("keep_pipes", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can) (?:i|we|you) prevent frozen pipes\s*[?.!]*\s*$", re.I),
     True),
    # heating, cooling and the house's air (a heating and cooling sweep, 2026-12-11: 29 of 40 went to the model);
    # core/house_fixes decides
    ("house_fix", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"what merv(?: rating| filter)?(?: (?:filter|rating))? should (?:i|we) (?:use|buy|get)|what(?:'s| is) (?:a )?merv(?: rating)?"
        r"|why is (?:my |the )?furnace blowing (?:cold|cool) air"
        r"|what (?:temperature|temp) should (?:i|we) (?:set|keep) (?:my |the )?(?:thermostat|house|heat|ac)(?: (?:at|to))?"
        r"(?: in (?:the )?(?:winter|summer)| at night| when (?:i'?m|we'?re) away)?"
        r"|why (?:is|isn'?t) (?:my |the )?(?:ac|a/c|air conditioner|air conditioning|central air) (?:not )?(?:cooling|blowing cold"
        r"(?: air)?|freezing up|frozen|icing up)"
        r"|how (?:do|should) (?:i|we|you) clean (?:my |the |an? )?(?:ac |a/c |air conditioner )?(?:condenser|outside unit|"
        r"outdoor unit)|how (?:do|should) (?:i|we|you) clean (?:my |the |a )?window (?:ac|a/c|air conditioner|unit)"
        r"|what size (?:ac|a/c|air conditioner|window unit) do (?:i|we) need(?: for (?:a |my |the )?(?:room|bedroom|"
        r"living room))?"
        r"|what(?:'s| is| are) (?:a )?heat pumps?|what(?:'s| is) (?:a )?seer2?(?: rating)?"
        r"|how (?:do|can) (?:i|we|you) (?:lower|cut|reduce) (?:my |our |the )?(?:heating|electric|gas|energy|utility) bill"
        r"|how much (?:attic )?insulation do (?:i|we) need(?: in (?:my |the )?attic)?|what r[- ]?value(?: insulation)? do "
        r"(?:i|we) need(?: for (?:my |the )?(?:attic|walls?))?"
        r"|how (?:do|can) (?:i|we|you) (?:stop|fix) drafts (?:around|from|in) (?:my |the )?windows"
        r"|how (?:do|can|should) (?:i|we|you) insulate (?:my |the )?windows(?: for (?:the )?winter)?"
        r"|how (?:do|can) (?:i|we|you) seal (?:around )?(?:a |my |the )?(?:front |back )?door"
        r"|what(?:'s| is) (?:a )?(?:programmable|smart) thermostat|how (?:do|can) (?:i|we|you) install (?:a )?(?:smart|"
        r"programmable|new) thermostat"
        r"|why does (?:my |the )?(?:house|home|room|basement) feel (?:humid|damp|muggy|sticky)"
        r"|what humidity should (?:my |the )?(?:house|home) be(?: in (?:the )?(?:winter|summer))?"
        r"|do (?:i|we) need a dehumidifier"
        r"|how (?:do|can) (?:i|we|you) (?:get rid of|stop) condensation on (?:my |the )?windows"
        r"|how (?:do|can) (?:i|we|you) (?:keep|make) (?:a |my |the )?(?:room|house|bedroom) cool(?:er)? without (?:ac|a/c|"
        r"air conditioning)"
        r"|how (?:do|should) (?:i|we|you) (?:use|set|run) (?:a |my |the )?ceiling fan in (?:the )?winter|which way should "
        r"(?:a |my |the )?ceiling fan (?:turn|spin|go)(?: in (?:the )?(?:winter|summer))?"
        r"|what(?:'s| is) (?:a )?(?:mini[- ]?split|ductless (?:heat pump|mini[- ]?split|ac))"
        r"|how (?:do|can|should) (?:i|we|you) heat (?:a |my |the )?(?:garage|shop|workshop)"
        r"|how (?:do|can) (?:i|we|you) heat (?:a |one |my |the )?(?:room|bedroom|house) (?:cheaply|for less|on a budget)"
        r"|what(?:'s| is) radiant (?:floor )?heat(?:ing)?"
        r")\s*[?.!]*\s*$", re.I), True),
    # the lawn and the yard (a lawn and yard sweep, 2026-12-11: 33 of 40 went to the model); core/land_rules decides
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"when (?:should|do) (?:i|we) fertili[sz]e (?:my |the |our )?(?:lawn|grass|yard)"
        r"|how (?:high|short|tall|low) should (?:i|we) (?:mow|cut) (?:my |the |our )?(?:grass|lawn)"
        r"|how (?:often|much) should (?:i|we) water (?:my |the |our )?(?:lawn|grass|yard)"
        r"|how (?:do|can) (?:i|we|you) (?:get rid of|kill|stop|prevent) crab ?grass"
        r"|how (?:do|can) (?:i|we|you) (?:get rid of|kill) (?:the )?(?:dandelions|moss|clover|grubs)(?: in (?:my |the )?"
        r"(?:lawn|yard|grass))?"
        r"|how (?:do|can) (?:i|we|you) (?:fix|repair|patch) (?:the )?(?:bare|dead|brown|thin) (?:spots|patches)(?: in "
        r"(?:my |the )?(?:lawn|yard|grass))?"
        r"|what grass grows (?:well )?in (?:the )?shade|what(?:'s| is) the best grass for shade"
        r"|how (?:do|should) (?:i|we|you) aerate (?:my |the |a )?(?:lawn|yard)"
        r"|what(?:'s| is) (?:dethatching|thatch)|how (?:do|should) (?:i|we|you) dethatch (?:my |the |a )?lawn"
        r"|why is (?:my |the )?(?:grass|lawn) (?:turning |going )?(?:yellow|brown|dying)"
        r"|how (?:do|can) (?:i|we|you) kill weeds in (?:the )?(?:gravel|driveway|patio|pavers)(?: naturally)?"
        r"|how (?:do|should) (?:i|we|you) edge (?:a |my |the )?(?:lawn|flower beds?)"
        r"|how (?:do|should) (?:i|we|you) (?:prune|trim) (?:a |my |the )?hedges?"
        r"|how (?:do|should) (?:i|we|you) (?:trim|cut|prune) (?:a |the )?tree (?:branch|limb)(?: properly)?"
        r"|when should (?:i|we) plant trees|how deep (?:do|should) (?:i|we|you) plant (?:a )?trees?"
        r"|how much should (?:i|we) water (?:a )?new(?:ly planted)? trees?"
        r"|how (?:do|should) (?:i|we|you) mulch around (?:a |my |the )?trees?|what(?:'s| is) (?:a )?mulch volcano"
        r"|how (?:do|should) (?:i|we|you) (?:plant|sow) grass seed|how long does (?:it take )?grass seed(?: take)? to "
        r"(?:grow|germinate|come up)"
        r"|should (?:i|we) (?:bag|mulch) (?:or (?:bag|mulch) )?(?:my |the )?(?:grass )?clippings"
        r"|is clover (?:good|bad) for (?:a |my |the )?lawn"
        r"|how (?:do|can) (?:i|we|you) level (?:my |the |a )?(?:yard|lawn)"
        r"|how (?:do|can) (?:i|we|you) fix (?:a |my |the )?muddy (?:yard|lawn|backyard)"
        r"|how (?:do|can) (?:i|we|you) keep deer out of (?:my |the )?(?:yard|flowers|flower beds?)"
        r"|how (?:do|can) (?:i|we|you) (?:start|plant|make) (?:a )?wildflower meadow"
        r"|what(?:'s| is) (?:a )?rain garden"
        r"|how (?:do|can|should) (?:i|we|you) compost (?:the )?leaves|should (?:i|we) rake (?:my |the )?leaves"
        r")\s*[?.!]*\s*$", re.I), True),
    # foraging and mushrooms (a foraging sweep, 2026-12-11: 32 of 40 went to the model); core/woods_rules decides the
    # wild ones (never a mushroom identified from words), core/making_facts mushrooms on logs, core/crop_growing on straw
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"how (?:do|can|should) (?:i|we|you) (?:make|take|do) (?:a )?spore prints?"
        r"|are (?:wild )?morels? (?:mushrooms )?(?:safe|ok|okay) to eat|how (?:do|can) (?:i|we|you) find morels?"
        r"|where (?:do|can) (?:i|we) find morels?|when (?:do|should) (?:i|we) (?:look|hunt) for morels?"
        r"|what(?:'s| is| are) (?:a )?false morels?"
        r"|how (?:do|can) (?:i|we|you) tell (?:a )?chanterelles? from (?:a )?jack[- ]?o[- ]?lanterns?"
        r"|what (?:is|are) (?:a )?(?:chicken|hen) of the woods|is (?:a )?(?:chicken|hen) of the woods (?:edible|safe(?: to eat)?)"
        r"|what(?:'s| is) the (?:most|deadliest) (?:poisonous|deadly|toxic) mushroom|what does (?:a )?death cap(?: mushroom)? "
        r"look like|what(?:'s| is) (?:a )?(?:death cap|destroying angel)"
        r"|how (?:do|should) (?:i|we|you) clean (?:wild |foraged )?mushrooms"
        r"|what(?:'s| is) the universal edibility test"
        r"|how (?:do|can|should) (?:i|we|you) (?:eat|cook|harvest|pick) (?:stinging )?nettles?"
        r"|what(?:'s| is) purslane|is purslane (?:edible|safe)"
        r"|how (?:do|can) (?:i|we|you) find (?:wild )?ramps"
        r"|how (?:do|can|should) (?:i|we|you) harvest (?:wild garlic|ramps|wild leeks) sustainably"
        r"|what (?:wild )?berries are (?:poisonous|toxic)"
        r"|are (?:raw )?elderberries (?:safe|poisonous|toxic)(?: (?:raw|to eat raw))?"
        r"|what does (?:poison|water) hemlock look like|what(?:'s| is) the difference between (?:wild carrot|queen anne'?s lace) "
        r"and (?:poison )?hemlock"
        r"|can (?:i|we|you) tap (?:a )?birch(?: trees?)?"
        r"|how (?:do|can) (?:i|we|you) (?:identify|tell|spot) (?:a )?black walnuts?(?: trees?)?"
        r"|how (?:do|should|can) (?:i|we|you) (?:crack|hull|husk|process) black walnuts"
        r"|how (?:do|should|can) (?:i|we|you) (?:process|leach|prepare|eat) acorns"
        r"|how (?:do|can) (?:i|we|you) (?:eat|use) pine needles|can (?:i|we|you) eat pine needles"
        r"|what(?:'s| is) (?:broadleaf )?plantain(?: good for| used for)?"
        r"|what(?:'s| is| are) (?:a )?(?:good|the best) foraging (?:books?|guides?)"
        r")\s*[?.!]*\s*$", re.I), True),
    ("making_rule", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|should) (?:i|we|you) inoculate logs with (?:shiitake|oysters?)"
                               r"|what (?:logs|wood) (?:are|is) best for shiitake|how long until (?:my )?shiitake logs fruit"
                               r"|what(?:'s| is) mushroom spawn"
                               r")\s*[?.!]*\s*$", re.I), True),
    ("grow_rule", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can) (?:i|we|you) grow (?:oyster )?mushrooms on "
                             r"(?:straw|coffee grounds|sawdust|cardboard)\s*[?.!]*\s*$", re.I), True),
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?how (?:do|should|can) (?:i|we|you) (?:dry|dehydrate) mushrooms"
                               r"\s*[?.!]*\s*$", re.I), True),
    # welding and metalwork, a second round (a metalwork sweep, 2026-12-11: 31 of 40 went to the model);
    # core/shop_facts decides, and core/craft_rules for annealing and a forge's makeup
    ("shop_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"(?:a )?(?:mig|stick|tig|flux[- ]?core)(?: welder)? or (?:a )?(?:mig|stick|tig|flux[- ]?core)(?: welder)?"
        r"|what(?:'s| is) (?:a )?flux[- ]?core(?: welding| wire)?"
        r"|can (?:i|we|you) weld with (?:a )?(?:110|115|120)(?: ?v(?:olt)?)?(?: welder)?"
        r"|what(?:'s| is| are) (?:an? )?(?:60\d\d|70\d\d)(?: rods?| welding rods?)?(?: used for)?"
        r"|how (?:do|can|should) (?:i|we|you) (?:strike|start) an arc"
        r"|why (?:does|do|is) (?:my |the )?welds? (?:have|has|full of|getting|got) (?:holes|bubbles|pinholes|porosity)"
        r"(?: in (?:it|them))?"
        r"|what(?:'s| is) porosity(?: in (?:a )?welds?(?:ing)?)?"
        r"|what shade (?:of )?(?:welding )?(?:helmet|lens|hood)(?: do (?:i|we) need)?"
        r"|can (?:i|we|you) weld galvani[sz]ed(?: steel| metal| pipe)?"
        r"|how (?:do|can|should) (?:i|we|you) weld (?:thin |)(?:sheet metal|thin (?:steel|metal)|cast iron)"
        r"|what (?:gas|shielding gas) (?:do|should) (?:i|we|you) use for mig(?: welding)?"
        r"|how (?:do|should) (?:i|we|you) (?:set|set up|adjust) (?:my |a |the )?mig(?: welder)?"
        r"|what(?:'s| is) undercut(?: in welding)?"
        r"|how (?:do|should) (?:i|we|you) clean (?:metal|steel) before welding"
        r"|what(?:'s| is) (?:a )?welding blanket(?: for| used for)?"
        r"|how (?:do|can) (?:i|we|you) cut (?:steel|metal|iron) with (?:an? )?angle grinder"
        r"|what (?:grinding|grinder|cut[- ]?off|flap) (?:disc|wheel)s? (?:do|should) (?:i|we) (?:need|use)"
        r"|how (?:do|should) (?:i|we|you) use (?:a |an )?(?:cutting|oxy[- ]?acetylene) torch"
        r"|what(?:'s| is) (?:a )?plasma cutter"
        r"|what speed (?:should|do) (?:i|we|you) drill (?:metal|steel)(?: at)?"
        r"|how (?:do|should) (?:i|we|you) tap (?:a )?(?:threaded )?hole"
        r"|what size (?:drill|bit)(?: bit)? (?:for|do i need for) (?:a |an )?[\d/#-]+(?:-\d+)? tap"
        r"|how (?:do|can) (?:i|we|you) (?:remove|get out|take out) (?:a )?(?:broken|snapped|sheared) (?:bolt|screw|stud)"
        r"|how (?:do|should) (?:i|we|you) sharpen (?:a |my )?drill bits?"
        r"|how (?:do|can) (?:i|we|you) (?:keep|stop) (?:my )?tools (?:from )?rusting"
        r"|how (?:do|can) (?:i|we|you) bend (?:steel|metal|flat bar|rebar)(?: without (?:a )?bender)?"
        r")\s*[?.!]*\s*$", re.I), True),
    ("craft_rule", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) annealing|how (?:do|should) (?:i|we|you) anneal "
                              r"(?:steel|metal|copper|brass)|what(?:'s| is) (?:a )?forge made (?:of|from)"
                              r"|what (?:coal|fuel|charcoal) (?:do|should) (?:i|we) (?:need|use) (?:for|in) (?:a |my )?forge"
                              r")\s*[?.!]*\s*$", re.I), True),
    # solar, batteries and generators, a second round (an off-grid power sweep two, 2026-12-11: 25 of 40 went to the
    # model); core/offgrid_rules decides
    ("offgrid_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
        r"what(?:'s| is) the difference between (?:a )?(?:pure|true) sine and (?:a )?modified sine(?: inverters?)?"
        r"|(?:pure|true) sine or modified sine(?: inverter)?"
        r"|can (?:i|we|you) run (?:a |my |the )?(?:chest |upright )?(?:freezer|fridge|refrigerator) (?:on|off) "
        r"(?:solar|(?:a |my )?batter(?:y|ies)|(?:a |my )?power station)"
        r"|how (?:do|should) (?:i|we|you) size (?:a |my |the )?battery bank|how big (?:a |should my )?battery bank"
        r"(?: do i need| be)?"
        r"|(?:lithium|lifepo4) or lead[- ]acid(?: batter(?:y|ies))?(?: for solar)?"
        r"|what(?:'s| is| are) (?:a )?(?:lifepo4|lfp|lithium iron phosphate)(?: batter(?:y|ies))?"
        r"|how (?:deep|far|low) (?:can|should) (?:i|we|you) (?:discharge|drain|run down) (?:a |my )?(?:lead[- ]acid |"
        r"lithium |lifepo4 )?batter(?:y|ies)"
        r"|how (?:do|should) (?:i|we|you) (?:add water to|water|top (?:off|up)) (?:my |the )?(?:flooded |lead[- ]acid |"
        r"golf cart )?batter(?:y|ies)"
        r"|how (?:do|should) (?:i|we|you) equali[sz]e (?:my |the )?batter(?:y|ies)"
        r"|why (?:are|is) (?:my |the )?batter(?:y|ies)(?: bank)? not (?:holding|keeping) (?:a )?charge"
        r"|(?:which|what) (?:way|direction) should (?:my |the )?solar panels? (?:face|point)"
        r"|what angle should (?:my |the )?solar panels? be(?: at| tilted)?"
        r"|how (?:do|should) (?:i|we|you) clean (?:my |the )?solar panels?"
        r"|do solar panels? work (?:in (?:the )?(?:winter|cold|snow)|on cloudy days|when it'?s cloudy|in clouds)"
        r"|what(?:'s| is) (?:a )?(?:watt[- ]hours?|kilowatt[- ]hours?|kwh)"
        r"|how (?:do|can) (?:i|we|you) (?:convert|change) watts (?:to|into) amps"
        r"|what(?:'s| is) (?:a )?(?:transfer switch|generator interlock|breaker interlock)"
        r"|can (?:i|we|you) back ?feed (?:my |the )?house[^?]*"
        r"|how (?:do|should) (?:i|we|you) store (?:gas|gasoline|fuel) for (?:a |my |the )?generator"
        r"|(?:an? )?inverter generators? or (?:a )?(?:regular|conventional|normal|open[- ]frame) generators?"
        r"|how (?:do|should) (?:i|we|you) ground (?:a |my |the )?(?:portable )?generator"
        r"|what can (?:i|we|you) run on (?:a |my )?\d[\d,]* ?(?:watt|w) generator"
        r"|how (?:do|should) (?:i|we|you) keep (?:my |the )?batter(?:y|ies)(?: bank)? warm(?: in (?:the )?winter)?"
        r"|where should (?:i|we) (?:put|keep|install) (?:my |the |a )?battery bank"
        r"|how (?:do|can) (?:i|we|you) (?:reduce|cut|lower) (?:my |our )?(?:power|electricity|energy) use"
        r"(?: off[- ]grid)?"
        r")\s*[?.!]*\s*$", re.I), True),
    # tractors, implements and small engines, a second round (an equipment sweep two, 2026-12-11: 21 of 40 went to
    # the model); core/equipment_rules decides
    ("equipment_rule", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:a )?(?:three|3)[- ]point (?:hitch|linkage)|how (?:do|can|should) (?:i|we|you) (?:adjust|set|raise|lower) (?:a |my |the |our )?(?:bush ?hog|brush ?hog|rotary cutter)(?:'s)? (?:cutting )?height|how (?:do|can|should) (?:i|we|you) (?:adjust|set|raise|lower) (?:the )?(?:cutting )?height (?:on|of) (?:a |my |the |our )?(?:bush ?hog|brush ?hog|rotary cutter)|what size (?:bush ?hog|brush ?hog|rotary cutter) (?:for|do (?:i|we) need for|should (?:i|we) get for) (?:a |my |the |our )?tractor|why won'?t (?:a |my |the |our )?(?:diesel|tractor|diesel tractor|diesel truck) start (?:in|when it'?s) (?:the )?cold|what(?:'s| is) gell?ed diesel|how (?:do|can|should) (?:i|we|you) check (?:a |my |the |our )?tractor(?:'s)? hydraulic (?:fluid|oil)|how (?:do|can|should) (?:i|we|you) (?:change|replace|fix) (?:a |my |the |our )?tractor tire|what(?:'s| is) (?:a )?(?:front[- ]end )?loader(?: bucket)?|how (?:do|can|should) (?:i|we|you) use (?:a |my |the |our )?box (?:blade|scraper)|how (?:do|can|should) (?:i|we|you) (?:level|grade|fix) (?:a |my |the |our )?(?:gravel )?drive ?way with (?:a |my |the |our )?box blade|what(?:'s| is) (?:a )?(?:rear|grader|landscape) blade(?: used for| for)?|how (?:do|can|should) (?:i|we|you) till with (?:a |my |the |our )?tractor|what(?:'s| is) (?:a )?dis[ck] (?:harrow|plow)|how (?:do|can|should) (?:i|we|you) plow (?:a |my |the |our )?(?:field|garden|pasture|ground)|how (?:do|can|should) (?:i|we|you) clean (?:a |my |the |our )?carb(?:urett?or)?(?: on (?:a |my |the |our )?(?:small engine|lawn ?mower|mower|weed ?eater|chain ?saw|generator|snow ?blower|tiller))?|how (?:do|can|should) (?:i|we|you) (?:re-?string|re-?spool|put (?:new )?line (?:on|in)) (?:a |my |the |our )?(?:weed ?eater|weed ?wacker|string trimmer|trimmer)|how (?:do|can|should) (?:i|we|you) fix (?:a |my |the |our )?log splitter (?:that )?(?:won'?t|doesn'?t) (?:split|push)|what size log splitter (?:do (?:i|we) need|should (?:i|we) (?:get|buy))|how (?:do|can|should) (?:i|we|you) start (?:a |my |the |our )?snow ?blower|why (?:won'?t|doesn'?t|isn'?t) (?:a |my |the |our )?snow ?blower (?:throw(?:ing)?|blow(?:ing)?) (?:snow|anything)?|what(?:'s| is) ethanol[- ]free (?:gas|fuel|gasoline))\s*[?.!]*\s*$", re.I), True),
    # survival and bushcraft, a second round (a survival sweep, 2026-12-11: 10 of 40 went to the model);
    # core/woods_rules decides
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:a )?(?:ferro(?:cerium)? ?rod|fire ?steel)|how (?:do|can|should) (?:i|we|you) use (?:a )?(?:ferro(?:cerium)? ?rod|fire ?steel)|how (?:do|can|should) (?:i|we|you) make (?:a )?char ?cloth|what(?:'s| is) the (?:survival )?rule of (?:threes?|3s?)(?: in survival)?|how (?:do|can) (?:i|you) (?:identify|recognize|tell|find) (?:a )?cattails?|(?:is|are) (?:an )?acorns? (?:edible|safe to eat|good to eat)|can (?:i|you|we|people) eat acorns?|what(?:'s| is) (?:the |a )?(?:best|good) (?:survival|bushcraft|camping|outdoor) knife|how (?:do|can|should) (?:i|we|you) (?:stay|keep) warm (?:in|during) (?:a )?(?:snow ?storm|blizzard)(?: in (?:a |my |the |our )?(?:car|truck|vehicle))?|how (?:do|can|should) (?:i|we|you) (?:build|make|dig) (?:a )?(?:quinzh?ee|snow (?:cave|shelter|trench))|how (?:do|can) (?:i|you|we) find water in the desert|what(?:'s| is) (?:a )?faraday (?:cage|bag|box)|how (?:do|can|should) (?:i|we|you) (?:make|build) (?:a )?faraday (?:cage|bag|box))\s*[?.!]*\s*$", re.I), True),
    # the vegetable garden, a second round (a garden sweep two, 2026-12-11: 8 of 40 went to the model);
    # core/garden_trouble and core/crop_growing decide
    ("garden_trouble", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is| are) (?:a |an )?(?:blossom[- ]end rot|squash bugs?|squash vine borers?|hornworms?|cucumber beetles?|potato beetles?|early blight|late blight|powdery mildew|cutworms?|flea beetles?)|why (?:is|are) (?:a |my |the |our )?(?:lettuce|spinach|cilantro|broccoli)(?: plants?)? bolting|why (?:aren'?t|won'?t|don'?t|are|do) (?:a |my |the |our )?(?:bell )?peppers (?:not )?(?:turning|turn|ripening|ripen|getting) (?:red|yellow|orange|ripe))\s*[?.!]*\s*$", re.I), True),
    ("grow_rule", re.compile(r"^\s*(?:hey mia,? )?(?:should (?:i|we) prune (?:a |my |the |our )?tomato(?:es| plants?)|how (?:do|can|should) (?:i|we|you) (?:make|start|build) (?:a |my |the |our )?compost(?: pile| heap)?|how (?:do|can|should) (?:i|we|you) compost|should (?:i|we) water (?:the |my |our )?(?:vegetable )?(?:garden )?(?:in the )?(?:morning|evening|night) or (?:in the )?(?:morning|evening|night)|how (?:do|can|should) (?:i|we|you) mulch (?:a |my |the |our )?(?:vegetable )?garden)\s*[?.!]*\s*$", re.I), True),
    # everyday home repair, a second round (a home-repair sweep two, 2026-12-11: 10 of 40 went to the model, and a
    # house door's latch went to a car's); core/house_fixes decides
    ("house_fix", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|can|should) (?:i|we|you) fix (?:a |my |the |our )?(?:house |front |back |bedroom |bathroom )?door (?:that )?(?:won'?t|doesn'?t|will not) (?:latch|catch|stay (?:shut|closed))|how (?:do|can|should) (?:i|we|you) fix (?:a |my |the |our )?(?:drywall )?nail pops?|how (?:do|can|should) (?:i|we|you) (?:remove|get rid of|get off|strip|scrape off) (?:the )?(?:old )?(?:caulk|silicone)(?: (?:from|around|in|on) (?:a |my |the |our )?(?:tub|bathtub|shower|sink|window|counter))?|how (?:do|can|should) (?:i|we|you) paint (?:a |my |the |our )?(?:room|bedroom|walls?|ceiling|kitchen|bathroom|living room)|what (?:paint )?(?:finish|sheen)(?: (?:of )?paint)? (?:should (?:i|we) use )?(?:for|in) (?:a |my |the |our )?(?:bathroom|kitchen|trim|ceiling|bedroom|living room|walls?|doors?)|how (?:do|can|should) (?:i|we|you) fix (?:a |my |the |our )?(?:loose|wobbly|shaky) (?:stair |hand ?)?rail(?:ing)?|how (?:do|can|should) (?:i|we|you) (?:replace|fix|repair) (?:a |my |the |our )?(?:missing |damaged |broken |torn |cracked )?(?:roof )?shingles?|how (?:do|can|should) (?:i|we|you) fix (?:a |my |the |our )?(?:sagging|loose|drooping) gutters?|how (?:do|can|should) (?:i|we|you) (?:fix|repair|patch) (?:a |my |the |our )?(?:cracked|chipped|broken|crumbling) concrete (?:steps?|stairs?|stoop)|how (?:do|can|should) (?:i|we|you) seal (?:a |my |the |our )?(?:asphalt |blacktop )?drive ?way|how (?:do|can|should) (?:i|we|you) fix (?:the )?(?:peeling|flaking|chipping|blistering) paint(?: on (?:a |my |the |our )?(?:porch|deck|house|siding|trim|windows?|ceiling|walls?))?)\s*[?.!]*\s*$", re.I), True),
    # canning, freezing and storing food (a food preservation sweep, 2026-12-11: 10 of 40 went to the model);
    # core/kitchen_making, core/canning_times and core/kitchen_sums decide
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:foods?|vegetables?) (?:need|require|have to be) (?:a )?pressure[- ]?cann(?:er|ed|ing)|which (?:foods?|vegetables?) (?:need|require) (?:a )?pressure[- ]?cann(?:er|ing)|what(?:'s| is) botulism|what are the (?:symptoms|signs) of botulism|why (?:is|did) (?:my |the )?(?:jam|jelly)(?: (?:is|turn out))? (?:so )?(?:runny|not set(?:ting)?|didn'?t set|too thin)|why didn'?t (?:my |the )?(?:jam|jelly) set|what are oxygen absorbers(?: for| used for)?|how (?:do|should) (?:i|we) use oxygen absorbers|how long (?:do|should) (?:i|you|we) blanch [a-z ]{3,25}?(?: (?:for|before) freezing)?|how (?:do|can|should) (?:i|we|you) (?:prevent|avoid|stop) freezer burn|(?:how (?:do|can|should) (?:i|we|you)|can (?:i|we|you)) freeze (?:fresh |whole |raw |my |the |garden )?tomatoes)\s*[?.!]*\s*$", re.I), True),
    ("canning_time", re.compile(r"^\s*(?:hey mia,? )?how much (?:bottled )?(?:lemon juice|citric acid) (?:do (?:i|you) (?:add|put|need) )?(?:in|to|for) (?:canned |canning )?(?:tomatoes|tomato sauce|crushed tomatoes)\s*[?.!]*\s*$", re.I), True),
    ("jerky_time", re.compile(r"^\s*(?:hey mia,? )?what (?:temperature|temp|heat) (?:should i |do i |to )?(?:dehydrate|dry|make) (?:beef |venison |deer )?jerky(?: at)?\s*[?.!]*\s*$", re.I), True),
    ("root_cellar", re.compile(r"^\s*(?:hey mia,? )?what(?:'s| is) (?:a )?root cellar\s*[?.!]*\s*$", re.I), True),
    # rabbits, ducks, turkeys, quail, guineas and geese (a small stock sweep, 2026-12-11: 28 of 40 went to the
    # model); core/animal_facts decides (STOCK first, the space table, each kind's profile)
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:how many (?:rabbits?|bunn(?:y|ies)) should (?:i|we) (?:start with|get)|how many (?:ducks|turkeys|quail|geese|guinea(?: fowl|s)?) should (?:i|we) (?:start with|get)|how big should (?:a |my |the |our )?(?:rabbit )?(?:hutch|cage)(?: for (?:a |my |the |our )?rabbits?)? be|what (?:do|should) (?:rabbits?|bunn(?:y|ies)) eat|how often (?:can|should|do) (?:rabbits?|bunn(?:y|ies)) (?:breed|be bred|have babies|have litters)|how (?:do|can) (?:i|you) (?:sex|tell the sex of) (?:a |my |the |our )?(?:rabbits?|bunn(?:y|ies)|kits?)|what(?:'s| is) (?:gi|gut) stasis(?: in (?:rabbits?|bunn(?:y|ies)))?|how (?:do|can|should) (?:i|we|you) keep (?:a |my |the |our )?(?:rabbits?|bunn(?:y|ies)) cool(?: in (?:the )?summer)?|what(?:'s| is) (?:a )?rabbit colony|what are the best meat rabbit(?: breed)?s?|what(?:'s| is) the best meat rabbit(?: breed)?|what (?:do|should) (?:ducks|ducklings|turkeys|poults|quail|geese|goslings) eat|how (?:do|can|should) (?:i|we|you) keep (?:a |my |the |our )?ducks warm(?: in (?:the )?winter)?|what(?:'s| is| are) the best (?:laying|egg[- ]laying) ducks?(?: breeds?)?|how (?:do|can) (?:i|you) (?:sex|tell the sex of) (?:a |my |the |our )?ducks?(?:lings)?|why is (?:a |my |the |our )?duck limping|what(?:'s| is) angel wing(?: in (?:a |my |the |our )?(?:ducks?|geese))?|do (?:ducks|ducklings|geese|turkeys) need (?:a )?heat lamps?|when (?:do|will) turkeys (?:start )?lay(?:ing)?(?: eggs)?|can turkeys (?:live|be kept) with chickens|what(?:'s| is) blackhead(?: (?:in|disease in) turkeys)?|how long (?:does it take )?to raise (?:a |my |the |our )?turkeys? (?:for meat|to butcher(?: weight)?)|how much (?:space|room) do quail need|how many guinea(?: fowl|s| hens)? should (?:i|we) (?:start with|get)|do geese make good (?:guard animals|guards|watch ?dogs)|how (?:do|can|should) (?:i|we|you) (?:keep predators away from|protect) (?:a |my |the |our )?(?:birds|chickens|ducks|flock|poultry|geese|turkeys)(?: from predators)?)\s*[?.!]*\s*$", re.I), True),
    # fencing, gates, pasture and clearing land (a fencing and pasture sweep, 2026-12-11: 29 of 40 went to the
    # model); core/shop_facts, core/land_rules and core/animal_facts (each kind's fence) decide
    ("shop_rule", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|can|should) (?:i|we|you) (?:set|install|put in) (?:a |my |the |our )?(?:corner|end|brace|gate) posts?|how (?:tight|much tension) should (?:the )?barb(?:ed)? ?wire be|what(?:'s| is) (?:a )?high[- ]tensile(?: wire)?(?: fence| fencing)?|can (?:i|we|you) use t[- ]?posts? (?:for|as|on) (?:the )?(?:corners?|ends?|braces?)|how (?:do|can|should) (?:i|we|you) (?:drive|pound|install|set|put in) t[- ]?posts?|how (?:do|can|should) (?:i|we|you) (?:pull|remove|get out) t[- ]?posts?|what(?:'s| is| are) (?:a )?(?:cattle|hog|livestock|combo) panels?|how (?:do|can|should) (?:i|we|you) (?:hang|install|mount|put up) (?:a |my |the |our )?(?:farm |tube |steel |metal |pasture )?gate|how (?:do|can|should) (?:i|we|you) fix (?:a |my |the |our )?(?:sagging|dragging) gate|what (?:kind of )?fenc(?:e|ing) (?:keeps|will keep|stops) deer out|how (?:tall|high) (?:should|does|do) (?:a |my |the |our )?deer fenc(?:e|ing) (?:be|need to be)|how (?:do|can|should) (?:i|we|you) (?:keep|stop) (?:a |my |the |our )?dogs? (?:from )?digg?ing under (?:a |my |the |our )?fence|how many ground rods (?:do (?:i|we) need )?(?:for (?:an |my |the |our )?electric fence)?|what(?:'s| is) (?:an? )?h[- ]brace|what (?:size |joule |kind of )?(?:fence )?(?:charger|energi[sz]er)(?: size)? do (?:i|we) need|what joule (?:fence )?(?:charger|energi[sz]er) do (?:i|we) need|how (?:do|can|should) (?:i|we|you) (?:build|install|put in) (?:a |my |the |our )?culvert|how (?:do|can|should) (?:i|we|you) fix (?:a |my |the |our )?muddy (?:paddock|sacrifice area|dry lot|barnyard)|how (?:do|can|should) (?:i|we|you) fix (?:a |my |the |our )?washed[- ]?out (?:drive ?way|drive|lane|road))\s*[?.!]*\s*$", re.I), True),
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:rotational|management[- ]intensive|mob) grazing|how (?:do|can|should) (?:i|we|you) (?:re-?seed|overseed|renovate|improve) (?:a |my |the |our )?pastures?|when (?:should|do) (?:i|we|you) (?:mow|bush ?hog|clip|brush ?hog) (?:a |my |the |our )?pastures?|how (?:do|can|should) (?:i|we|you) (?:get rid of|kill|control|stop) (?:the )?(?:thistles?|weeds?)(?: in (?:a |my |the |our )?pastures?)?(?: without (?:chemicals|herbicides?|spray(?:ing)?))?|what(?:'s| is) frost seeding|how (?:do|can|should) (?:i|we|you) lime (?:a |my |the |our )?(?:pastures?|hay ?fields?)|what fertili[sz]er (?:should (?:i|we) use )?(?:for|on) (?:a |my |the |our )?(?:pastures?|hay ?fields?)|how (?:do|can|should) (?:i|we|you) clear (?:the )?(?:brush|underbrush|overgrown land|briars|brambles)|how (?:do|can|should) (?:i|we|you) (?:remove|get rid of|pull|dig out|kill|rot) (?:a |my |the |our )?(?:tree )?stumps?)\s*[?.!]*\s*$", re.I), True),
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:how many strands(?: of (?:electric |barbed )?(?:fence|wire))? (?:for|do (?:i|we) need for) (?:cattle|cows|beef|steers|sheep|pigs|hogs|horses|goats)|what (?:kind of )?fenc(?:e|ing) (?:for|do (?:i|we) need for) (?:cattle|cows|beef|steers|sheep|pigs|hogs|horses))\s*[?.!]*\s*$", re.I), True),
    # wells, septic and plumbing (a well and septic sweep, 2026-12-11: 30 of 40 went to the model);
    # core/house_fixes (SEPTIC first) and core/water_system decide
    ("house_fix", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:can|should) (?:i|we|you) (?:put|flush|pour) (?:down|in|into) (?:a |my |the |our )?septic(?: tank| system)?|is (?:bleach|drain cleaner|(?:antibacterial )?soap|laundry detergent) (?:bad|ok|okay|safe) for (?:a |my |the |our )?septic(?: tank| system)?|what(?:'s| is) (?:a |the )?(?:leach|drain|septic) field|how (?:does|do) (?:a |the )?(?:leach|drain) field work|can (?:i|we|you) (?:plant|grow|put) (?:trees?|shrubs?|bushes|a garden|vegetables?|flowers) (?:over|on|near) (?:a |my |the |our )?(?:septic|leach|drain) (?:field|system|tank)|do (?:septic )?(?:additives?|treatments?|enzymes?|rid-?x)(?: for (?:a |my |the )?septic(?: tank| system)?)? (?:work|help)|(?:do (?:i|we) need|should (?:i|we) use) (?:a )?septic (?:additives?|treatments?)|why does (?:a |my |the |our )?(?:yard|lawn|backyard) smell (?:like|of) (?:sewage|sewer|septic)|how (?:do|can|should) (?:i|we|you) (?:find|locate) (?:a |my |the |our )?septic (?:tank )?lid|how (?:do|can|should) (?:i|we|you) (?:fix|remove|clean|get rid of) hard water (?:stains?|spots?|build ?up)(?: (?:on|in|from) (?:a |my |the |our )?[a-z ]{3,20})?)\s*[?.!]*\s*$", re.I), True),
    ("water_rule", re.compile(r"^\s*(?:hey mia,? )?(?:what should (?:i|we) test (?:a |my |the |our )?well(?: water)? for|why is (?:a |my |the |our )?(?:well )?water (?:orange|rusty|red|brown)|what causes (?:low|weak) (?:water )?pressure(?: (?:from|on|with) (?:a |my |the |our )?well)?|how does (?:a |my |the |our )?(?:well )?pressure tank work|what(?:'s| is) (?:a )?(?:well )?pressure (?:tank|switch)|what should (?:a |my |the |our )?pressure tank(?:'s pressure| pressure| pre-?charge)? be(?: set (?:at|to))?|how long (?:should|does|do|will|can) (?:a |my |the |our )?(?:well |submersible |jet )?pumps? last|how (?:do|can|should) (?:i|we|you) reset (?:a |my |the |our )?(?:well )?(?:pump(?:'s)? )?pressure switch|what does (?:a )?(?:water )?softener do|do (?:i|we) need (?:a )?(?:water )?softener|what(?:'s| is) (?:a )?(?:whole[- ]house )?sediment filter|how (?:do|can|should) (?:i|we|you) winterize (?:a |my |the |our )?(?:cabin|camp|house)(?:'s)? (?:plumbing|pipes|water lines?)|what(?:'s| is) (?:a )?frost[- ]?(?:free|proof) (?:hydrant|spigot|faucet)|why is (?:a |my |the |our )?frost[- ]?(?:free|proof) (?:hydrant|spigot|faucet) (?:leaking|dripping|running)|how (?:do|can|should) (?:i|we|you) fix (?:a |my |the |our )?(?:leaking|leaky|dripping) (?:outdoor|outside) (?:faucet|spigot|tap)|what(?:'s| is) pex(?: pipe| pipes| tubing)?|how (?:do|can|should) (?:i|we|you) find (?:a )?leak in (?:a |my |the |our )?(?:buried|underground) (?:water )?(?:line|pipe)|what(?:'s| is) (?:a )?check valve(?: (?:on|in|for) (?:a |my |the |our )?well)?|how (?:do|can|should) (?:i|we|you) prime (?:a |my |the |our )?(?:jet |shallow[- ]well |well )?pump|what(?:'s| is) (?:a )?(?:water )?cistern)\s*[?.!]*\s*$", re.I), True),
    # wood heat, a second round (a firewood sweep, 2026-12-11: each went to the model); offgrid_rules and
    # equipment_rules (chainsaw safety) decide
    ("offgrid_rule", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|can) (?:i|you) (?:know|tell) (?:if|when) (?:my |the )?(?:fire ?wood|wood) is (?:dry|seasoned)(?: enough)?|should (?:i|we) cover (?:a |my |the |our )?(?:fire ?wood|wood ?pile|fire ?wood pile|wood ?stack)|(?:what(?:'s| is) )?the best (?:splitting )?maul(?: for splitting(?: wood)?)?|how (?:do|can|should) (?:i|we|you) (?:do|build|make|start|light) (?:a |my |the |our )?top[- ]down (?:fire|burn)|how (?:do|can|should) (?:i|we|you) (?:prevent|stop|avoid|reduce) creosote(?: build ?up)?(?: in (?:a |my |the |our )?(?:chimney|stove ?pipe|flue|(?:wood ?stove|wood[- ]burning stove|stove)))?|how (?:do|should) (?:i|we|you) use the (?:damper|air control) on (?:a |my |the |our )?(?:wood ?stove|wood[- ]burning stove|stove)|how hot should (?:a |my |the |our )?(?:stove ?pipe|flue|chimney|(?:wood ?stove|wood[- ]burning stove|stove)) (?:be|get|run)|what(?:'s| is) (?:a )?(?:stove ?pipe|magnetic|stove ?top|flue) thermometer|how (?:do|can|should) (?:i|we|you) clean the glass (?:on|of) (?:a |my |the |our )?(?:(?:wood ?stove|wood[- ]burning stove|stove)|fireplace)(?: door)?|what (?:do|should|can) (?:i|we) do with (?:a |my |the |our )?(?:(?:wood ?stove|wood[- ]burning stove|stove) |fireplace )?ash(?:es)?|what(?:'s| is) (?:a )?hearth (?:pad|board|protector)|what (?:goes|do i put|should go) under (?:a |my |the |our )?(?:wood ?stove|wood[- ]burning stove|stove)|how (?:do|can|should) (?:i|we|you) replace the (?:gasket|rope seal|door seal) on (?:a |my |the |our )?(?:wood ?stove|wood[- ]burning stove|stove)(?: door)?|what(?:'s| is) (?:a )?catalytic (?:wood ?stove|wood[- ]burning stove|stove)|can (?:i|we|you) burn pallets?(?: wood)? in (?:a |my |the |our )?(?:wood ?stove|wood[- ]burning stove|stove)|can (?:i|we|you) cook on (?:a |my |the |our )?(?:wood ?stove|wood[- ]burning stove|stove)|how (?:do|can|should) (?:i|we|you) (?:store|keep) (?:fire ?wood|wood) (?:inside|indoors|in the house)(?: without (?:bugs|insects|termites))?|what(?:'s| is) (?:a )?(?:stove ?pipe|magnetic|stove ?top|flue) thermometer|how (?:do|can) (?:i|you) tell (?:if|when) (?:my |the )?(?:fire ?wood|wood) is dry)\s*[?.!]*\s*$", re.I), True),
    ("equipment_rule", re.compile(r"^\s*(?:hey mia,? )?(?:(?:what(?:'s| is) )?(?:a )?kickback on (?:a |my |the |our )?chain ?saw|what (?:chain ?saw )?(?:safety gear|ppe|protective gear) (?:do (?:i|we) need|should (?:i|we) wear)(?: for (?:a |my |the |our )?chain ?saw| (?:to|when) (?:run|us)\w* (?:a |my |the |our )?chain ?saw)?|what should (?:i|we) wear (?:to|when) (?:run|us)\w* (?:a |my |the |our )?chain ?saw)\s*[?.!]*\s*$", re.I), True),
    ("offgrid_rule", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can|should) (?:i|we|you) clean (?:a |my |the )?(?:wood ?stove|stove|fireplace)(?: door)?(?:'s)? glass\s*[?.!]*\s*$", re.I), True),
    # the house's systems (a home-systems sweep, 2026-12-11: 20 of 40 went to the model); core/house_fixes decides
    ("house_fix", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"what (?:can'?t|cannot|shouldn'?t|should(?:n'?t| not)|never) (?:go|be put|i put|i flush|be flushed) (?:in|into|down) (?:a |my |the )?septic(?: system| tank)?"
                             r"|what(?:'s| is) (?:bad for|safe for) (?:a |my |the )?septic(?: system| tank)?"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:find|locate) (?:my |the |a )?septic (?:tank|lid|system)|where(?:'s| is) my septic tank"
                             r"|(?:what are the )?signs (?:my |a |the )?septic (?:is|system is|tank is) failing|how (?:do|can) (?:i|we|you) (?:tell|know) if (?:my |the )?septic (?:is|system is) failing"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:flush|drain) (?:a |my |the )?water heater"
                             r"|why is my water heater (?:making (?:a )?(?:noise|noises|popping|rumbling|banging)|popping|rumbling|banging|so loud)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:replace|change|test) (?:a |the |my )?(?:water heater )?(?:heating )?element(?: (?:in|on) (?:a |my |the )?water heater)?"
                             r"|why (?:is|does) my furnace (?:short[- ]?cycl(?:e|ing)|keep (?:turning|shutting) (?:on and )?off|turn on and off)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:clean|sweep) (?:a |my |the )?(?:chimney|stove ?pipe|flue)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:check|test) (?:a |my |the )?sump pump"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:adjust|set|change) (?:a |my |the )?(?:well )?pressure switch"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:replace|install|change) (?:a |my |the )?(?:well )?pressure tank"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:find|locate|track down) (?:a |the )?(?:water )?leak(?: in (?:my|the) (?:house|home|plumbing|walls?))?"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:replace|install|change) (?:a |the |my )?(?:door ?knob|door ?handle)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:fix|stop) (?:a |the |my )?running faucet"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:replace|install|change|hang) (?:a |the |my )?(?:light fixture|ceiling light)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:install|replace|hang|put up) (?:a |the |my )?ceiling fan"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:lower|reduce|bring down|control) (?:the )?humidity(?: in (?:my|the|our) (?:house|home|basement))?"
                             r"|how (?:do|can|should|would) (?:i|we|you) keep (?:mice|rats|rodents) out(?: of (?:my|the|our) (?:house|home|kitchen|garage|basement))?"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:seal|winterize|insulate) (?:my |the )?windows(?: for (?:the )?winter)?"
                             r")\s*[?.!]*\s*$", re.I), True),
    # building, fencing and the lane (a building sweep, 2026-12-11: 28 of 40 went to the model); core/shop_facts decides
    # building, a second round (a building sweep two, 2026-12-11: 18 of 40 went to the model); shop_facts decides
    ("shop_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"how (?:do|can|should) (?:i|we|you) (?:test|check) (?:an |my |the )?electric fence"
                             r"|how many joules (?:does|do|should) (?:my |a |the )?(?:fence )?(?:charger|energi[sz]er) (?:need|have|be)"
                             r"|how (?:do|can|should) (?:i|we|you) ground (?:an |my |the )?electric fence"
                             r"|how (?:do|can|should) (?:i|we|you) (?:build|make) (?:a |an )?(?:wooden |wood |farm |garden )?gate"
                             r"|how (?:do|can|should) (?:i|we|you) hang a gate so it (?:doesn'?t|won'?t) sag"
                             r"|how (?:do|can|should) (?:i|we|you) square (?:a |the |my )?(?:foundation|footings?|slab|layout|shed)"
                             r"|how (?:do|can|should) (?:i|we|you) calculate (?:the )?stair rise and run"
                             r"|how (?:do|can|should) (?:i|we|you) (?:lay|build|make) (?:a )?(?:brick|paver|flagstone|stone) (?:path|walk|walkway|patio)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:build|make|put up) (?:a )?(?:hoop ?house|high tunnel|polytunnel)"
                             r"|how (?:do|can|should) (?:i|we|you) (?:build|make) (?:a )?compost bin"
                             r"|how (?:do|can|should) (?:i|we|you) (?:build|make) (?:a )?rain barrel stand"
                             r"|how (?:do|can|should) (?:i|we|you) fix (?:a |my |the )?muddy (?:driveway|drive|lane|gateway)"
                             r"|how (?:do|can|should) (?:i|we|you) grade (?:a |my |the )?(?:yard|lot) for drainage"
                             r"|how (?:do|can|should) (?:i|we|you) (?:build|make|put in|install) (?:a )?french drain"
                             r"|how (?:do|can|should) (?:i|we|you) (?:dig|build|make) (?:a )?(?:farm |small |fish )?pond"
                             r"|how (?:do|can|should) (?:i|we|you) (?:build|make) (?:a )?(?:wood ?shed|firewood shed)"
                             r"|how (?:do|can|should) (?:i|we|you) put (?:up |on )?(?:a )?metal roof"
                             r"|how (?:do|can|should) (?:i|we|you) (?:build|make) (?:a )?(?:goat|sheep) (?:shelter|shed|barn|house)"
                             r")\s*[?.!]*\s*$", re.I), True),
    ("shop_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"how (?:do|can|should|would) (?:i|we|you) (?:set|install|put in) (?:a |my |the )?(?:fence |gate |wood |corner )?posts? in concrete"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:stretch|tighten) (?:a |my |the )?(?:woven |field |page |goat |sheep )?(?:wire|fence|fencing)(?: fence)?"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:build|make|set|do) (?:an? )?h[- ]?brace(?: for (?:a )?(?:fence|corner))?"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:install|put up|build|set up|run) (?:an? )?electric fenc(?:e|ing)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:mix|hand mix) concrete(?: by hand| in a wheel ?barrow)?"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:pour|form|build) (?:a )?(?:concrete )?slab"
                             r"|how thick should (?:a |my |the )?(?:shed |garage |concrete |barn )?slab be"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:build|make|do) (?:a )?(?:shed|barn|coop|cabin) foundation|what (?:kind of )?foundation (?:for|does) (?:a |my )?shed(?: need)?"
                             r"|how (?:do|can|should|would) (?:i|we|you) frame (?:a |the )?walls?"
                             r"|how far apart (?:are|should) (?:rafters|trusses|purlins)(?: be)?"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:put on|install|lay) (?:a )?metal roof(?:ing)?|how much overhang (?:on|for) (?:a )?metal roof"
                             r"|how (?:do|can|should|would) (?:i|we|you) insulate (?:a |my |the )?(?:shed|barn|workshop|shop|garage|cabin)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:hang|put up|install) (?:drywall|sheet ?rock)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:replace|fix|change) (?:a |the )?toilet flapper"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:use|install|connect|crimp) pex(?: fittings| pipe)?"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:run|get|bring) (?:power|electricity) (?:out )?to (?:a |my |the )?(?:shed|barn|shop|garage|coop|workshop)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:build|frame) (?:a )?deck"
                             r"|how (?:do|can|should|would) (?:i|we|you) level (?:a |my |the )?(?:concrete |wood |sub ?)?floor"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:build|lay out|cut) (?:a set of )?(?:stairs|steps|stringers)|what(?:'s| is| are) the rise and run (?:for|of) (?:stairs|steps)"
                             r"|how (?:do|can|should|would) (?:i|we|you) build (?:a )?retaining wall"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:build|make) (?:a )?gate that (?:doesn'?t|won'?t) sag|how (?:do|can|should|would) (?:i|we|you) (?:fix|stop) (?:a )?(?:sagging gate|gate from sagging)"
                             r"|how (?:do|can|should|would) (?:i|we|you) build (?:a )?pole (?:barn|building|shed)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:lay|build|put in|make) (?:a )?gravel (?:driveway|drive|road|lane)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:fix|fill|patch) (?:a |the )?pot ?holes?(?: in (?:a |the |my )?(?:gravel )?(?:road|driveway|drive|lane))?"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:install|put in) (?:a )?culvert"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:build|make) (?:a )?(?:chicken|hen) run"
                             r")\s*[?.!]*\s*$", re.I), True),
    # the shop and the machines (a shop sweep, 2026-12-11: 25 of 40 went to the model, 2 to the wrong answer); the
    # tables (core/equipment_rules, core/shop_facts) decide, the routes need the subject's own words
    ("equipment_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                  r"how (?:do|can|should|would) (?:i|we|you) (?:keep|stop|prevent) (?:my |the |our )?diesel (?:fuel )?(?:from )?gell?ing|how (?:do|can|should|would) (?:i|we|you) thaw gell?ed diesel"
                                  r"|what(?:'s| is) the (?:gas|fuel|mix) (?:to oil )?ratio for (?:a |my |the )?(?:2|two)[- ]?(?:stroke|cycle)(?: engine)?"
                                  r"|what(?:'s| is) the (?:2|two)[- ]?(?:stroke|cycle) (?:mix|ratio|oil ratio)"
                                  r"|how (?:do|can|should|would) (?:i|we|you) (?:change|replace|drain|flush) (?:the )?hydraulic (?:fluid|oil)(?: (?:on|in) (?:a |my |the )?tractor)?"
                                  r"|what (?:does|is) (?:a |the )?(?:pto )?shear (?:pin|bolt)(?: (?:do|for))?"
                                  r"|how (?:do|can|should|would) (?:i|we|you) use (?:a )?fuel stabili[sz]er|(?:what|how much) fuel stabili[sz]er (?:do|should) (?:i|we) (?:use|add)"
                                  r"|how (?:tight|loose) should (?:a |my |the )?chain ?saw chain be|how (?:do|can|should|would) (?:i|we|you) (?:tighten|tension|adjust) (?:a |my |the )?chain ?saw chain"
                                  r"|how (?:do|can|should|would) (?:i|we|you) (?:replace|fix|restring) (?:a |the |my )?(?:pull (?:cord|rope|start)|recoil starter|starter (?:cord|rope))(?: on (?:a |my |the )?[a-z ]{3,20})?"
                                  r"|why (?:is|does) (?:my |the )?(?:small engine|(?:lawn ?|riding )?mower|weed ?eater|trimmer|chain ?saw|tiller|snow ?blower|leaf blower|pressure washer)(?: engine)? (?:smoking|smoke|blowing (?:blue |black |white |gr[ae]y )?smoke)"
                                  r"|how (?:do|can|should|would) (?:i|we|you) (?:check|clean|gap|change|replace|read) (?:a |my |the )?spark ?plugs?"
                                  r"|how (?:do|can|should|would) (?:i|we|you) (?:charge|jump|jump ?start) (?:a |my |the )?(?:dead )?tractor(?:'s)? battery|my tractor(?:'s)? battery is dead"
                                  r"|what (?:kind of |type of )?grease (?:do|should) (?:i|we) use (?:on|in|for) (?:a |my |the )?(?:tractor|loader|equipment)"
                                  r"|my tractor (?:won'?t|will not) start in the cold|why (?:won'?t|will not) my tractor start in the cold"
                                  r"|how (?:do|can|should|would) (?:i|we|you) (?:fix|patch|repair) (?:a |the |my )?(?:flat (?:tire )?on (?:a |my |the )?wheel ?barrow|wheel ?barrow(?:'s)? (?:flat|tire))"
                                  r"|what (?:kind of |type of )?bar (?:and chain )?oil (?:can|should|do) (?:i|we) use(?: (?:in|on|for) (?:a |my |the )?chain ?saw)?|can (?:i|we) use [a-z ]{3,20} (?:as|for) bar oil"
                                  r"|how (?:do|can|should|would) (?:i|we|you) bleed (?:the )?air (?:out of|from) (?:a |my |the )?diesel(?: engine| tractor| fuel system)?"
                                  r"|how (?:do|can|should|would) (?:i|we|you) sharpen (?:a |my |the )?(?:shovel|spade|hoe)"
                                  r"|how (?:do|can|should|would) (?:i|we|you) (?:replace|fix|hang|put on) (?:a |an |my |the )?(?:new )?(?:axe|hatchet|maul|sledge ?hammer) handle"
                                  r")\s*[?.!]*\s*$", re.I), True),
    ("shop_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"how (?:do|can|should|would) (?:i|we|you) weld (?:two|2) (?:pieces of )?(?:steel|metal|iron)(?: together)?|how (?:do|can|should|would) (?:i|we|you) weld (?:steel|metal)(?: together)?"
                             r"|what(?:'s| is) the difference between (?:mig|stick|tig|flux ?core)(?: welding)? and (?:mig|stick|tig|flux ?core)(?: welding)?"
                             r"|(?:mig|stick) (?:or|vs\.?|versus) (?:mig|stick|tig)(?: welding)?(?: which is better)?"
                             r"|how (?:do|can|should|would) (?:i|we|you) cut (?:metal|steel|angle iron|rebar|sheet metal|pipe)(?: without (?:a )?torch)?"
                             r"|what (?:kind of )?drill bits? (?:do|should) (?:i|we) use (?:for|on) (?:metal|steel|stainless|iron)|how (?:do|can|should|would) (?:i|we|you) drill (?:through )?(?:metal|steel)"
                             r"|how (?:do|can|should|would) (?:i|we|you) tap (?:threads|a thread|a hole)(?: in (?:steel|metal))?"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:remove|get out|take out) (?:a )?stripped screw|how (?:do|can|should|would) (?:i|we|you) get (?:a )?stripped screw out"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:get|break) (?:a )?(?:rusted|rusty|seized|stuck) (?:bolt|nut)(?: loose| free| off)?|how (?:do|can|should|would) (?:i|we|you) loosen (?:a )?(?:rusted|rusty|seized|stuck) (?:bolt|nut)"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:patch|fix|repair) (?:a )?(?:hole|tear|rip) in (?:a |my |the )?tarp|how (?:do|can|should|would) (?:i|we|you) (?:patch|fix|repair) (?:a |my |the )?tarp"
                             r"|how (?:do|can|should|would) (?:i|we|you) splice (?:a |two )?ropes?|how (?:do|can|should|would) (?:i|we|you) do an eye splice"
                             r"|how (?:do|can|should|would) (?:i|we|you) (?:fix|repair|patch) (?:a |my |the )?(?:leaking |leaky )?(?:garden )?hose|my (?:garden )?hose (?:is leaking|leaks)"
                             r")\s*[?.!]*\s*$", re.I), True),
    ("shop_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             # a welder, a crack, a workbench (a whole-turn sweep, 2026-12-03: they went to the model)
                             r"(?:what|which) (?:kind of |type of )?welder (?:should|do) (?:i|we) (?:buy|get|need)(?: for "
                             r"(?:the |a |my )?(?:farm|homestead|shop))?|what(?:'s| is) (?:the |a )?(?:best|good) welder"
                             r"(?: for [a-z ]{3,30}?)?|how (?:do|should|can) (?:i|we) weld (?:a |the )?crack(?! in (?:my |the |a )?(?:windshield|window|glass|"
                             r"concrete|plastic|poly\w*|cast iron|engine|block|aluminum|skillet|pan|tank))(?: in [a-z ]{3,30}?)?|"
                             r"what(?:'s| is) the best wood for (?:a |my )?workbench(?: top)?|"
                             # a sweep, 2026-12-02: fence posts' spacing, stickering and drying lumber went to the model
                             r"how far apart (?:should|do|are|can) (?:the |my )?(?:fence |t-? ?)posts(?: (?:be|go))?(?: "
                             r"(?:for|on) (?:a |my )?(?:fence|barbed wire|woven wire|electric fence))?|how far apart "
                             r"(?:should|do|are|can) (?:the |my )?posts(?: (?:be|go))? (?:for|on) (?:a |my )?(?:fence|"
                             r"barbed wire|woven wire|electric fence)|what(?:'s| is) "
                             r"(?:the )?(?:fence|t-? ?post) (?:post )?spacing|how (?:do|should|can) (?:i|we) sticker "
                             r"(?:my |the )?(?:lumber|boards|wood|slabs)|how long (?:does it take )?to (?:air[- ]?)?dry "
                             r"(?:green |fresh[- ]cut |rough[- ]?sawn? )?(?:lumber|boards|slabs)|how long does it take "
                             r"(?:green |fresh[- ]cut )?(?:lumber|boards|slabs) to (?:air[- ]?)?dry|how long does "
                             r"(?:green|fresh[- ]cut|rough[- ]?sawn?) (?:lumber|boards|slabs) (?:take to |need to )?"
                             r"(?:air[- ]?)?dry|"
                             r"how far apart (?:should|do|are) (?:the |my )?studs(?: be| go)?|what(?:'s| is) "
                             r"(?:the )?(?:standard )?stud spacing|what (?:size |kind of )?nails? (?:for|do i use for|should i use "
                             r"for) (?:framing|studs|a stud wall)|what (?:kind of |size )?(?:screws?|fasteners?) (?:for|do i use "
                             r"for|should i use (?:for|on)) (?:a |my |the )?(?:deck|decking|treated lumber|pressure[- ]treated(?: "
                             r"lumber)?)|how long should (?:a|the|my) screws? be(?: for [^?]{3,40}?)?|what(?:'s| is) the (?:slope|"
                             r"fall|pitch|grade) (?:for|of|on) (?:a )?(?:drain(?: pipe)?|sewer(?: line| pipe)?|waste (?:line|"
                             r"pipe))|how much (?:slope|fall) (?:does|do|should) (?:a )?(?:drain(?: pipe)?|sewer(?: line)?) "
                             r"(?:need|have)|how much (?:does|do) (?:a )?(?:sheet of )?(?:\d/\d\"? (?:in(?:ch)? )?)?(?:plywood|osb|"
                             r"drywall|sheetrock)(?: sheets?)? weigh|what grit (?:sandpaper |paper )?(?:for|to use for|should i "
                             r"use for|before) [^?]{3,30}?|"
                             # the shop's next (a making sweep, 2026-12-02: each went to the model)
                             r"what (?:size|kind of|type of) welder (?:do|should) (?:i|we) (?:need|get|buy)(?: for [^?]{3,30}?)?|"
                             r"what (?:size |kind of |type of )?(?:welding )?rods? (?:for|to use for|should i use for) "
                             r"[^?]{3,30}?|how long (?:does|do|will|should|to) (?:the )?(?:(?:wood |pva |titebond |"
                             r"carpenter'?s? |yellow )?glue|titebond(?: i{1,3})?) (?:take to |need to |)?(?:dry|set|cure|"
                             r"harden|stay clamped)(?: before (?:sanding|unclamping|removing (?:the )?clamps|i can "
                             r"[a-z ]{2,20}))?|"
                             r"how long (?:should|do) (?:i|you|we) (?:clamp|leave) (?:the )?(?:wood )?glue(?: (?:clamped|"
                             r"to dry))?|how long (?:does|do|will|should) (?:the )?concrete (?:take to |need to )?(?:cure|"
                             r"set|dry|harden)(?: before [^?]{3,30}?)?|how many bags of (?:concrete|quikrete|sakrete) "
                             r"(?:for|per|in) (?:a |each |one )?(?:post ?hole|fence post|post|mailbox post)|how long (?:does|"
                             r"do|will|should) (?:lumber|boards|wood|slabs) (?:take to |need to )?(?:air[- ]?dry|dry)|how "
                             r"much (?:does|do) (?:an? )?(?:8 ?(?:ft|foot) )?(?:2x4|2x6|4x4|2x8|2x10|2x12)s? weigh|how far apart "
                             r"(?:should|do|are) (?:the |my )?(?:deck |floor )?joists(?: be| go)?|how (?:do|can|should) (?:i|you|we) "
                             r"(?:calculate|figure|work out) board (?:feet|foot)|how long (?:does it take |will it take )?"
                             r"(?:to charge|does) (?:a |my |the )?(?:dead |flat )?(?:car|truck|tractor|12 ?v(?:olt)?) battery(?: take to "
                             r"charge)?)"
                             r"\s*[?.!]*\s*$", re.I), True),
    # keeping food (core/kitchen_sums, a sweep 2026-12-02)
    ("freezer_life", re.compile(r"^(?!.*\b(?:ice ?cream|power|outage|went out|thaw\w*|refr[eo]z\w*|left out)\b)\s*(?:hey mia,? )?"
                                r"(?:how long (?:can|will|do|does|should) (?:i |we |you )?(?:keep |store )?(?:my |the |our |a |an )?"
                                r"(?:frozen )?[a-z ]{3,30}? (?:keep |last |stay good |be good )?in (?:the |a |my )?(?:deep |chest )?"
                                r"freezer|how long (?:does|do|will|is) (?:frozen )[a-z ]{3,30}? (?:last|keep|good)|can (?:i|you|we) "
                                r"freeze (?:raw |fresh |farm |my |the )?eggs)\s*[?.!]*\s*$", re.I), True),
    # dry staples stored long (a sweep, 2026-12-03: it went to the model)
    ("dried_life", re.compile(r"^\s*(?:hey mia,? )?how long (?:does|do|will|can) (?:white |brown |dry |dried )?(?:rice|beans|"
                              r"wheat|oats|flour|pasta) (?:last|keep)(?: (?:in storage|stored|in mylar|long[- ]term|in a "
                              r"bucket|in the pantry))?\s*[?.!]*\s*$", re.I), True),
    ("dried_life", re.compile(r"^\s*(?:hey mia,? )?how long (?:does|do|will|can) (?:home ?made |homemade |my |the )?(?:(?:dehydrated|"
                              r"dried|freeze[- ]?dried) (?:food|foods|fruit|fruits|vegetables?|veggies|meat|apples?|tomatoes|"
                              r"beef|venison|meals?)|freeze[- ]?dried|(?:beef |venison |deer |turkey )?jerky)(?: (?:last|keep|be "
                              r"good|stay good))?\s*[?.!]*\s*$", re.I), True),
    ("root_cellar", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:temperature|temp|humidity) (?:should|does|do) (?:a|my|the|our) "
                               r"root cellar (?:be|need to be|need|stay)(?: at)?|how (?:cold|warm|humid) (?:should|does) (?:a|my|"
                               r"the|our) root cellar (?:be|need to be|stay))(?: for [a-z ]{3,25}?)?\s*[?.!]*\s*$", re.I), True),
    # winter's own questions (a winter sweep two, 2026-12-11: 28 of 40 went to the model); offgrid_rules.WINTER decides
    ("offgrid_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"how (?:do|can|should) (?:i|we|you) (?:winterize|protect|shut off) (?:an |my |the )?(?:outdoor|outside) (?:faucet|spigot|hose bib)s?"
                                r"|how (?:do|can|should) (?:i|we|you) keep (?:a |my |the )?(?:stock|water) (?:tank|trough) from freezing"
                                r"|how (?:do|can|should) (?:i|we|you) (?:heat|keep warm) one room (?:in|during) a power outage"
                                r"|is it safe to (?:use|run) a (?:propane|kerosene|buddy) heater (?:indoors|inside|in the house)"
                                r"|how (?:do|can|should) (?:i|we|you) (?:keep|stop) my (?:car|truck) from freezing"
                                r"|how (?:do|can|should) (?:i|we|you) drive on (?:ice|snow|icy roads)"
                                r"|what (?:do|should) (?:i|you) do if (?:my|your|the) (?:car|truck) (?:slides|skids|starts sliding) on ice"
                                r"|how (?:do|can|should) (?:i|we|you) melt ice on (?:my |the )?(?:driveway|sidewalk|steps|walk) without salt"
                                r"|is (?:rock )?salt bad for (?:my )?concrete"
                                r"|how (?:do|can|should) (?:i|we|you) (?:prevent|stop|get rid of) ice dams"
                                r"|how (?:do|can|should) (?:i|we|you) (?:remove|get|clear) (?:the )?snow (?:off|from) (?:my |the )?roof"
                                r"|how much snow can (?:a|my|the) roof (?:hold|take)"
                                r"|what are the (?:signs|symptoms) of hypothermia"
                                r"|how (?:do|can|should) (?:i|we|you) dress for (?:cold|winter|freezing) weather|how (?:do|can|should) (?:i|we|you) layer (?:my )?clothes for (?:winter|cold weather|the cold)"
                                r"|how (?:do|can|should) (?:i|we|you) warm up (?:my )?cold (?:hands|fingers)(?: fast| quickly)?"
                                r"|how (?:do|can|should) (?:i|we|you) keep my feet warm(?: in (?:the )?winter)?"
                                r"|how (?:do|can|should) (?:i|we|you) start (?:a|my) (?:car|truck) in (?:extreme|very|bitter) cold"
                                r"|how (?:do|can|should) (?:i|we|you) keep my phone(?:'s)? battery from dying in the cold"
                                r"|how (?:do|can|should) (?:i|we|you) keep pipes from freezing in a (?:mobile|manufactured|trailer) home"
                                r"|how (?:do|can|should) (?:i|we|you) overwinter (?:a |my )?(?:fig(?: tree)?|geraniums?)"
                                r"|how (?:do|can|should) (?:i|we|you) (?:store|overwinter) (?:my )?dahlia(?: tubers|s)?"
                                r"|how (?:do|can|should) (?:i|we|you) mulch for winter"
                                r"|how (?:do|can|should) (?:i|we) (?:prepare|get ready) for (?:a )?power outages?(?: in (?:the )?winter)?"
                                r")\s*[?.!]*\s*$", re.I), True),
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"how (?:do|can|should) (?:i|we|you) (?:care for|take care of) (?:my )?(?:goats|sheep) in (?:the )?winter"
                                r"|do horses need blankets(?: in (?:the )?winter)?"
                                r"|how (?:do|can|should) (?:i|we|you) keep (?:my )?bees warm in (?:the )?winter"
                                r"|do chickens need heat in (?:the )?winter"
                                r")\s*[?.!]*\s*$", re.I), True),
    # the house through a freeze (core/winter_house, a sweep 2026-12-02)
    ("drip_tonight", re.compile(r"^\s*(?:hey mia,? )?(?:should (?:i|we) (?:drip|let drip|leave dripping) (?:the |my |our )?(?:faucets?|"
                                r"taps?|pipes|water)(?: (?:tonight|overnight))?|(?:will|are) (?:my |the |our )?pipes (?:going to |"
                                r"gonna )?freeze tonight|do (?:i|we) need to drip (?:the |my |our )?(?:faucets?|taps?)(?: "
                                r"tonight)?|is it cold enough (?:tonight )?to drip (?:the |my )?(?:faucets?|taps?))\s*[?.!]*\s*$",
                                re.I), True),
    ("keep_pipes", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can|should) (?:i|we) (?:keep|stop|prevent) (?:my |the |our )?(?:water "
                              r")?pipes (?:from )?freezing(?: (?:this winter|in (?:the )?winter|tonight))?\s*[?.!]*\s*$", re.I),
     True),
    ("keep_well", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can|should) (?:i|we) (?:keep|stop) (?:my |the |our )?(?:well(?: pump)?|"
                             r"well house|pump house|pressure tank|well (?:pipes?|lines?)) from freezing\s*[?.!]*\s*$", re.I),
     True),
    ("freeze_point", re.compile(r"^\s*(?:hey mia,? )?(?:(?:what|at what) temp(?:erature)? (?:do|will|does|can) (?:water )?pipes "
                                r"freeze(?: at)?|how cold (?:does it have to get|before) (?:for )?(?:the )?pipes (?:to )?freeze)"
                                r"\s*[?.!]*\s*$", re.I), True),
    # never its shelf life, a tank's expiry, a price, or a percent left with no size (his own tank's: propane_tank)
    # when to order propane, from his tank's readings (winter_house.propane_order; a sweep, 2026-12-03), gated on them
    ("propane_lasts", re.compile(r"^\s*(?:hey mia,? )?(?:when (?:do|should|will) (?:i|we) (?:need to )?order (?:more )?propane|"
                                 r"when (?:do|should) (?:i|we) (?:call|get) (?:for |a )?(?:propane|the propane (?:truck|"
                                 r"guy|company))|do (?:i|we) need to order propane(?: yet)?)\s*[?.!]*\s*$", re.I), True),
    # a winter's propane (winter_house.propane_winter; a whole-turn sweep, 2026-12-03: it went to the model)
    ("propane_lasts", re.compile(r"^\s*(?:hey mia,? )?how much (?:propane|lp)(?: gas)? (?:will|would|do|does|should|might) "
                                 r"(?:i|we|my house|the house|a house|our house) (?:use|burn|go through|need)(?: to heat)?"
                                 r"(?: (?:the|my|our|a) house)?(?: (?:this|in a|for the|a|each|per|over the) (?:winter|"
                                 r"year|heating season|season))\s*[?.!]*\s*$", re.I), True),
    ("propane_lasts", re.compile(r"^(?![^?]*(?:\$|\b(?:storage|stored|expir\w*|shelf|go bad|goes bad|requalif\w*|cost|price|"
                                 r"per gallon)\b))(?:(?=[^?]*\b\d+ ?(?:gallons?|gal)\b)|(?![^?]*%))"
                                 r"(?=[^?]*\b\d)\s*(?:hey mia,? )?how long (?:will|would|does|do|should) (?:a |an |my |the |our )?(?:\d[\d,.]* ?"
                                 r"(?:gallons?|gal|lbs?|pounds?) (?:of )?)?(?:propane|lp)(?: tank)?(?: of)?(?: (?:at|that's|thats) \d{1,3} ?(?:%|percent)"
                                 r"(?: full)?)? (?:last|run|go)"
                                 r"[^?]{0,40}?\s*[?.!]*\s*$", re.I), True),
    ("bank_stove", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|should|can) (?:i|we) bank (?:a |my |the |our )?(?:wood ?stove|"
                              r"stove)(?: fire)?(?: (?:overnight|for the night|at night))?|how (?:do|can) (?:i|we) (?:make|keep) (?:a |my |"
                              r"the |our )?(?:wood ?stove|stove)(?: fire)? (?:burn|going|last) (?:all night|overnight|through the night))"
                              r"\s*[?.!]*\s*$", re.I), True),
    # off-grid power's sizing (core/power_sums, a sweep 2026-12-02), the runtime and controller gated on their parse
    ("battery_run", re.compile(r"^(?=[^?]*\b\d+\s*-?\s*(?:ah|amp ?hours?)\b)(?=[^?]*\b\d+\s*-?\s*(?:w|watts?)\b)\s*(?:hey "
                               r"mia,? )?how (?:long|many hours) [^?]{5,90}?\s*[?.!]*\s*$", re.I), True),
    # an appliance named with no watts (a sweep, 2026-12-02: "how long will a 100ah battery run a fridge?")
    ("battery_run", re.compile(r"^\s*(?:hey mia,? )?how (?:long|many hours) (?:will|would|can|does|could) (?:a|an|my|the|"
                               r"one|two|\d+) [^?]{0,30}?\b\d+\s*-?\s*(?:ah|amp ?hours?)\b[^?]{0,30}? (?:batter(?:y|ies)|"
                               r"bank)s? (?:run|power|keep|last (?:on|with)) (?:a|an|my|the|our) [a-z ]{2,30}?(?: (?:on|for))?"
                               r"\s*[?.!]*\s*$", re.I), True),
    ("charge_controller", re.compile(r"^\s*(?:hey mia,? )?(?:what size|how big (?:of )?a|how many amps?) (?:mppt |pwm |solar )?"
                                     r"(?:charge )?controller (?:do (?:i|we) need |should (?:i|we) get )?(?:for|with|to "
                                     r"handle) [^?]{3,60}?\s*[?.!]*\s*$", re.I), True),
    ("inverter_size", re.compile(r"^\s*(?:hey mia,? )?(?:what size|how big (?:of )?an?|how many watts?) (?:of )?(?:an? )?(?:solar "
                                 r")?inverter (?:do (?:i|we) need|should (?:i|we) get|for|to run)[^?]{0,60}?\s*[?.!]*\s*$",
                                 re.I), True),
    # other power sources and a battery's years (a sweep, 2026-12-02: these went to the model); never a price or a permit
    # what his land could give him from his records (core/land_options, DEC-0310): his well, creek, wind, roof and sun
    ("land_options", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:could|can|would|might) (?:my|our|the) (?:land|property|"
                                r"place|homestead|acreage) (?:give|do for|offer|provide)(?: (?:me|us))?|what (?:can|could) "
                                r"(?:i|we) (?:do|make|get|build|power|run) (?:with|from|off) (?:my|our|what my|what our) "
                                r"(?:land|property|place|homestead|acreage|land has|property has|creek and (?:the )?wind|"
                                r"natural resources)|what (?:natural )?resources (?:does|do) (?:my|our) (?:land|property|"
                                r"place|homestead) have|how (?:can|could) (?:i|we) use (?:my|our) (?:land|creek and "
                                r"(?:the |my )?wind|natural resources))\s*[?.!]*\s*$", re.I), False),
    # power from a creek built from salvage (core/hydro_power.rig_hydro, DEC-0310), only when it answers: building one
    # or a salvaged generator named; how much a creek could give stays micro_hydro's
    ("rig_hydro", re.compile(r"^[^?]{0,160}\b(?:micro ?hydro|hydro|water ?wheel|creek|stream|brook|pelton)\b[^?]{0,160}"
                             r"\s*[?.!]*\s*$", re.I), True),
    ("micro_hydro", re.compile(r"^(?=[^?]*\b(?:micro ?hydro|hydro ?(?:turbine|power|electric\w*|generator)|water ?(?:wheel|"
                               r"turbine)|creek|stream|brook)\b)(?=[^?]*\b(?:power|electricity|watts?|kwh|hydro)\b)"
                               r"(?![^?]*\b(?:cost|costs|price|buy|permit|legal|fish\w*|pump\w*|deeper|ponds?|money|lose|"
                               r"loses|lost|use|uses|used|water (?:my|the) (?:garden|animals|cattle))\b)\s*(?:hey mia,? )?(?:how much|how many|"
                               r"can (?:i|we)|could (?:i|we)|is it worth)\b[^?]{0,140}\s*[?.!]*\s*$", re.I), True),
    ("wind_power", re.compile(r"^(?=[^?]*\bwind ?(?:turbines?|generators?|mills?|power)\b)(?=[^?]*\b(?:power|electricity|"
                              r"watts?|kwh|energy|make|makes|produce|generate|worth it)\b)(?![^?]*\b(?:cost|costs|price|"
                              r"buy|permit|pump water|water pump|knock\w*|blow\w*|trees?|cit(?:y|ies)|towns?|countr(?:y|"
                              r"ies)|states?|damage\w*)\b)\s*(?:hey mia,? )?(?:how much|how many|can (?:i|we)|"
                              r"could (?:i|we)|is (?:a |it )?)\b[^?]{0,140}\s*[?.!]*\s*$", re.I), True),
    ("battery_life", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:long|many years) (?:does|do|will|would|should|can) (?:a |an |"
                                r"my |the |our )?(?:deep[- ]cycle|lead[- ]acid|agm|gel|lithium|lifepo4|lfp|solar|golf cart|"
                                r"flooded|off[- ]grid)(?: \w+)? batter(?:y|ies)(?: bank)? (?:last|live)(?: in years)?|how "
                                r"many (?:cycles|years) (?:does|do|will|can) (?:a |an |my |the )?(?:\w+ ){0,2}batter(?:y|"
                                r"ies) (?:last|get|have|give)|what(?:'s| is) the (?:life ?span|life|lifetime) of (?:a |an |"
                                r"my |the )?(?:deep[- ]cycle|lead[- ]acid|agm|gel|lithium|lifepo4|lfp|solar|golf cart|"
                                r"flooded|off[- ]grid)(?: \w+)? batter(?:y|ies)(?: bank)?)\s*[?.!]*\s*$", re.I), True),
    ("amp_hours_needed", re.compile(r"^\s*(?:hey mia,? )?how many (?:amp ?hours?|ah) (?:of (?:battery|batteries|storage) )?(?:do "
                                    r"(?:i|we) need|should (?:i|we) have|for)[^?]{0,60}?\s*[?.!]*\s*$", re.I), True),
    # the kitchen's figures (core/kitchen_sums, a sweep 2026-12-02); a safe temperature only with a food it knows
    ("safe_temp", re.compile(r"^(?!.*\b(?:smoke|smoker|smoking|oven|fry|fryer|oil|dehydrat\w*|can|canner|canning|freezer|"
                             r"fridge|outside|weather|water|room|house|coop|brooder|incubat\w*|hatch\w*|stor(?:e|ed|age|"
                             r"ing)|kept|keep|thaw\w*|defrost\w*|winter|summer|cold|heat lamp|grill set|set (?:the|my))\b)"
                             # "roasted at", "cook a chicken at": an oven's setting, never the meat's own (the review)
                             r"(?!.*\b(?:roast(?:ed)?|bak(?:e|ed)|cook(?:ed)?|grill(?:ed)?|broil(?:ed)?)\b[^?]*\bat\s*[?.!]*\s*$)"
                             r"\s*(?:hey mia,? )?(?:what (?:internal "
                             r")?temp(?:erature)? (?:is|should|does|do|for|to cook)(?: (?:a|my|the))? [^?]{2,40}?|(?:what(?:'s| "
                             r"is) )?(?:the )?safe (?:internal )?temp(?:erature)? (?:for|of|to cook) [^?]{2,40}?|how (?:hot|done) "
                             r"(?:does|should|do) [^?]{2,40}? (?:need to be|have to be|be)(?: inside)?)\s*[?.!]*\s*$",
                             re.I), True),
    # a cup's weight and a kitchen substitution (core/kitchen_swaps, a sweep 2026-12-02)
    ("cup_weight", re.compile(r"^\s*(?:hey mia,? )?(?:how many (?:grams?|g|ounces?|oz) (?:are |is )?(?:in|of) (?:a|one|1) cup "
                              r"of [^?]{2,40}?|how (?:much does|heavy (?:does|is)) (?:a|one|1) cup of [^?]{2,40}?(?: weigh)?|"
                              r"what does (?:a|one|1) cup of [^?]{2,40}? weigh|how many cups (?:are |is )?(?:in|of) (?:an? "
                              r")?(?:one |\d+(?:\.\d+)? ?)?[- ]?(?:pounds?|lbs?|kilos?|kilograms?|kg)(?: bag)? of [^?]{2,40}?)"
                              r"\s*[?.!]*\s*$", re.I), True),
    ("kitchen_swap", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:can|could|should) (?:i|we) (?:use|substitute) (?:instead of|"
                                r"in place of|for) [^?]{2,40}?|(?:what(?:'s| is) )?(?:an? |the )?(?:good )?(?:substitute|"
                                r"replacement|sub) (?:for|of) [^?]{2,40}?|[^?]{2,30}? (?:substitute|replacement)(?: for "
                                r"[^?]{2,30}?)?|can (?:i|we) (?:use|substitute) [^?]{2,30}? (?:instead of|for|in place of) "
                                r"[^?]{2,30}?|(?:i'?m (?:all )?|i (?:ran|am) )out of [^?]{2,30}?,? what (?:can|do|should) "
                                r"(?:i|we) use(?: instead)?|how (?:do|can|would) (?:i|you|we) make (?:my own |homemade |"
                                r"a )?(?:buttermilk|self[- ]rising flour|cake flour|brown sugar|powdered sugar|"
                                r"confectioners'? sugar|icing sugar))\s*[?.!]*\s*$", re.I), True),
    ("kraut_salt", re.compile(r"^\s*(?:hey mia,? )?how much salt (?:do (?:i|we) (?:need|use) )?(?:for|in|to make|per) [^?]{0,30}?"
                              r"\b(?:sauerkraut|kraut|cabbage)\b[^?]{0,20}?\s*[?.!]*\s*$", re.I), True),
    ("jerky_time", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:long|many hours) (?:does it take to|do (?:i|you|we)|should (?:i|you|"
                              r"we)|to) (?:dehydrate|dry|make) (?:\w+ )?jerky(?: in (?:a|the|my) (?:dehydrator|oven))?|how "
                              r"long does (?:\w+ )?jerky take(?: to (?:dry|dehydrate|make))?)\s*[?.!]*\s*$", re.I), True),
    ("bread_yeast", re.compile(r"^\s*(?:hey mia,? )?how much yeast (?:do (?:i|we) (?:need|use) )?(?:for|in|per|to make) (?:a|one|"
                               r"\d+|two|three|four) (?:loaf|loaves)(?: of bread)?\s*[?.!]*\s*$", re.I), True),
    ("from_milk", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:butter|cheese|mozzarella|ricotta|cheddar) (?:can (?:i|we) "
                             r"(?:make|get) |do (?:i|you) get |does |will )?(?:from|out of|with) (?:a|one|\d+(?:\.\d+)?) (?:gallons?|"
                             r"quarts?) of (?:milk|cream|heavy cream|goat milk|whole milk|raw milk)(?: make)?|how much milk "
                             r"(?:does it take |do (?:i|you) need )?(?:to make|for) (?:a|one|\d+) (?:pounds?|lbs?) of (?:cheese|"
                             r"cheddar|mozzarella|ricotta))\s*[?.!]*\s*$", re.I), True),
    ("honey_a_frame", re.compile(r"^\s*(?:hey mia,? )?how much honey (?:is |do (?:i|you) get |does |comes? )?(?:from|in|per|out of|"
                                 r"on) (?:a|one|each|\d+|two|three|four|five|ten) (?:full |capped |deep |medium |shallow )*"
                                 r"frames?(?: of honey)?(?: hold| have| give| make)?\s*[?.!]*\s*$", re.I), True),
    # sums and money math said in words (core/money_math, a sweep 2026-12-02), each gated on its parse
    ("arithmetic", re.compile(r"^\s*(?:hey mia,? )?(?:(?:what(?:'s| is)|how much is|calculate|compute|work out) [\d$(.\-]"
                              r"[^?]{0,80}?|what (?:percent|percentage) (?:is|of) \d[^?]{0,40}?|\d[\d,.]* (?:is|out of) what "
                              r"(?:percent|percentage) of \d[\d,.]*)\s*[?.!=]*\s*$", re.I), True),
    ("markup", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is| would be) (?:the |my )?(?:markup|margin|profit margin|profit)|"
                          r"how much (?:profit|do i make|would i make))(?: is it| would it be)?(?: if| when) (?:i|we) (?:buy|"
                          r"pay|get) [^?]{1,40}? (?:and|then|,) (?:i |we )?sell [^?]{1,40}?\s*[?.!]*\s*$", re.I), True),
    ("interest", re.compile(r"^\s*(?:hey mia,? )?(?:(?:what(?:'s| is| would be)|how much (?:is|would be|will be)?) ?(?:the )?"
                            r"(?:compound |simple )?interest (?:on|for) \$?\d[^?]{3,60}?|how much (?:will|would) \$?\d[\d,.]* "
                            r"(?:grow to|be worth|become|make) [^?]{3,40}?)\s*[?.!]*\s*$", re.I), True),
    ("loan_payoff", re.compile(r"^\s*(?:hey mia,? )?how (?:long|many months|many years) (?:to|will it take (?:me |us )?to|would "
                               r"it take (?:me |us )?to|does it take to|until (?:i|we)) pay (?:off|down|back) (?:a |an |my |the )?"
                               r"\$?\d[^?]{3,80}?\s*[?.!]*\s*$", re.I), True),
    ("sales_needed", re.compile(r"^\s*(?:hey mia,? )?how many [a-z' ]{2,40}? (?:do|would|will|should|must) (?:i|we) (?:need to "
                                r"|have to )?sell(?: (?:each|a|per|every) (?:week|month|day))? (?:to|in order to) (?:make|earn|net|"
                                r"clear|bring in|cover|pay for) (?:a |an |the )?\$?\d[^?]{0,60}?"
                                r"\s*[?.!]*\s*$", re.I), True),
    ("savings_growth", re.compile(r"^\s*(?:hey mia,? )?(?:if (?:i|we) (?:save|put away|put aside|invest|set aside) \$?\d[^?]{3,40}?"
                                  r",? how much will (?:i|we|it) (?:have|be|grow to)[^?]{0,40}?|how much will (?:i|we) have if "
                                  r"(?:i|we) (?:save|put away|invest|set aside) \$?\d[^?]{3,60}?)\s*[?.!]*\s*$", re.I), True),
    ("drywall_needed", re.compile(r"^\s*(?:hey mia,? )?how (?:much|many (?:sheets|panels|pieces)(?: of)?) (?:drywall|"
                                  r"sheetrock|gypsum(?: board)?|wallboard)(?: (?:do|will|would) (?:i|we) need)?(?: (?:for|to "
                                  r"(?:do|hang|finish|cover)) [^?]{3,60}?)?\s*[?.!]*\s*$", re.I), True),
    ("gravel_needed", re.compile(r"^(?![^?]*\b(?:aquariums?|fish ?tanks?|tanks?|terrariums?|pots?|planters?|gallons?|"
                                 r"vivariums?|bonsai)\b)\s*(?:hey mia,? )?how (?:much|many (?:yards|tons|cubic yards|loads)(?: of)?) (?:gravel|"
                                 r"crushed stone|crusher run|road base|crushed rock)(?: (?:do|will|would) (?:i|we) need)? "
                                 r"(?:for|to (?:do|cover|fill)) [^?]{3,60}?\s*[?.!]*\s*$", re.I), True),
    ("blocks_needed", re.compile(r"^\s*(?:hey mia,? )?(?=[^?]*\b(?:walls?|foundation|footing|mortar|cinder|concrete|cmu)\b)"
                                 r"how (?:many (?:(?:cinder|concrete|cmu) )?blocks|much mortar|many bags of mortar)(?: (?:do|"
                                 r"will|would) (?:i|we) need)? (?:for|to (?:build|lay)) [^?]{2,60}?\s*[?.!]*\s*$", re.I),
     True),
    ("shingles_needed", re.compile(r"^\s*(?:hey mia,? )?how many (?:bundles of |squares of )?shingles(?: (?:do|will|would) "
                                   r"(?:i|we) need)? (?:for|to (?:do|cover|roof)) [^?]{3,60}?\s*[?.!]*\s*$", re.I), True),
    ("house_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                              # a woodshed's size (a sweep, 2026-12-02: it went to the model)
                              r"how (?:big|large) (?:a |of a )?(?:wood ?shed|firewood shed|wood shelter) (?:do|should|would) "
                              r"(?:i|we) (?:need|build|have)(?: for (?:\d{1,2}(?:\.\d+)? (?:face |rick |stove )?cords?|"
                              r"[^?]{3,30}))?|what size "
                              r"(?:wood ?shed|firewood shed|wood shelter) (?:(?:do|should) (?:i|we) (?:need|build) )?(?:for|"
                              r"to hold) \d{1,2}(?:\.\d+)? (?:face |rick |stove )?cords?(?: of (?:fire)?wood)?|what size "
                              r"(?:wood ?shed|firewood "
                              r"shed|wood shelter) (?:do|should) (?:i|we) (?:need|build)|"
                              # a greenhouse's heat (a sweep, 2026-12-02: these went to the model), a greenhouse named
                              r"(?=[^?]*\b(?:greenhouse|hoop ?house|high tunnel|poly ?tunnel)\b)(?![^?]*\b(?:fish ?tanks?|"
                              r"aquariums?|brooders?|chicks|heat mats?|seedling mats?|tanks?|pools?|coops?|water)\b)(?:how "
                              r"(?:much|many btus?) "
                              r"(?:does it (?:take|cost) to heat|(?:propane|wood|fuel|heat) (?:does it take |do (?:i|we) "
                              r"need |will it take )?to (?:heat|keep (?:warm|from freezing|(?:a|my|the|our) (?:greenhouse|"
                              r"hoop ?house|high tunnel)))|(?:propane|wood|heat) "
                              r"(?:does|will) (?:a|my|the|our) (?:\d{1,3} ?(?:x|by) ?\d{1,3} )?(?:greenhouse|hoop ?house|"
                              r"high tunnel) (?:need|take|use|burn))(?: [^?]{0,120})?|how much (?:does|will|would) (?:a|"
                              r"my|the|our) (?:\d{1,3} ?(?:x|by) ?\d{1,3} )?(?:greenhouse|hoop ?house|high tunnel) cost "
                              r"to heat(?: [^?]{0,60})?|how (?:do|can|should) (?:i|we) "
                              r"(?:size|figure) (?:a |the )?(?:greenhouse )?heater(?: for (?:a |my |the )?[^?]{0,40})?|"
                              r"what size heater (?:do (?:i|we) need )?for (?:a |my |the )?[^?]{0,50})|how deep (?:should|do|does) (?:i |we )?(?:set |put |bury |dig )?(?:a |"
                              r"my |the )?(?:fence |gate |corner )?posts?(?: holes?)?(?: (?:be|go))?(?: (?:set|buried|in the "
                              r"ground))?(?: for [^?]{3,30}?)?|what (?:pressure|psi) (?:should|do) (?:my |the )?tires? (?:be|"
                              r"have)(?: at)?|what(?:'s| is| should be) (?:the |my )?tire pressure(?: be)?|how (?:do|should|can) (?:i|you|we) "
                              r"check (?:my |the |our )?tire pressure|how many (?:outlets|"
                              r"receptacles|plugs) (?:can|should) (?:i|we|you) (?:put|have) on (?:a|one) \d{2} ?(?:-)?amp "
                              r"circuit|how much (?:attic )?insulation (?:do|should) (?:i|we) (?:need|have|put) (?:for|in) "
                              r"(?:my|the|our|an) attic|what r-?value (?:for|should) (?:my |the |an )?attic(?: be)?|"
                              r"(?:do|should) (?:i|we) (?:need|get) (?:a )?(?:transfer switch|interlock)(?: for (?:a |my |the |"
                              r"our )?generator)?|how (?:do|should|can) (?:i|we) (?:hook|tie|wire|connect) (?:up )?(?:a |my |the "
                              r"|our )?generator (?:up )?to (?:my |the |our )?(?:house|home|panel|cabin)|how much (?:food|food "
                              r"and water) should (?:i|we) (?:have|keep|store) for (?:an )?(?:emergenc(?:y|ies)|outages?|"
                              r"disasters?)|"
                              r"how (?:many gallons(?: of water)?|much water) (?:does|do|should|will) (?:a|one|each) (?:person|"
                              r"people) (?:need|use|drink)(?: (?:a|per|each) day)?|how much (?:fire)?wood (?:does|will|would) "
                              r"(?:a|my|the|our) (?:wood ?stove|stove|fire ?place) (?:burn|use|go through)(?: (?:a|per|in a) "
                              r"(?:day|night|week))?|"
                              # an insulation's R-value for its inches, or the inches for an R (a sweep, 2026-12-03)
                              r"what(?:'s| is) the r[- ]?value of (?:\d+(?:\.\d+)?|an?|one|two|three|four|five|six|eight|ten|"
                              r"twelve) ?(?:inch(?:es)?|in|\")(?: of)? [a-z -]{3,30}?|how many inches of [a-z -]{3,30}? (?:for|to "
                              r"get|do (?:i|we) need for) (?:an? )?r[- ]?\d{1,2}|"
                              # walls' R-value, a house's BTU, a wood stove's size (a sweep, 2026-12-02)
                              r"what r[- ]?values? (?:for|should|do (?:i|we) (?:need|want) (?:for|in)) (?:my |the |exterior |"
                              r"outside |2x[46] )*walls?(?: be)?|how many btus? (?:to|do (?:i|we) need to|does it take to) heat "
                              r"(?:a|my|the|our|an?) (?:\d[\d,]* ?(?:square ?(?:foot|feet)|sq\.? ?ft) )?(?:house|home|cabin)|"
                              r"what size (?:of )?wood ?stove (?:do (?:i|we) need |for |to heat )(?:for |to heat )?(?:a |my |the "
                              r"|our )?(?:house|home|cabin)|how big (?:a|of a) wood ?stove (?:do (?:i|we) need|for)"
                              r"(?![^?]*\d)[^?]{0,40})"
                              r"\s*[?.!]*\s*$", re.I), True),
    ("cut_yield", re.compile(r"^\s*(?:hey mia,? )?how many [^?]{0,40}?(?:pieces?|cuts?|cutting boards?|blanks?|boards?|"
                             r"lengths?|parts?|shelves|slats?) (?:can|could|will|would|do) (?:i|we) (?:get|cut|make)? ?(?:out "
                             r"of|from) (?:a|an|one|my|the) [^?]{0,30}?(?:board|plank|1x\d{1,2}(?:x\d{1,2})?|2x\d{1,2}"
                             r"(?:x\d{1,2})?)\s*[?.!]*\s*$|^\s*(?:hey mia,? )?how many [^?]{0,40}?(?:pieces?|cuts?|cutting "
                             r"boards?|blanks?|lengths?|parts?|slats?) (?:out of|from) (?:a|an|one|my|the) [^?]{0,30}?"
                             r"(?:board|plank|1x\d{1,2}(?:x\d{1,2})?|2x\d{1,2}(?:x\d{1,2})?)\s*[?.!]*\s*$", re.I), True),
    # the jars a bushel makes, and a soap batch's lye (a sweep, 2026-12-01: both went to the model)
    ("canning_yield", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                 # a weight of it (a whole-turn sweep, 2026-12-03: it went to the model)
                                 r"how many (?:quarts|pints|jars) (?:do|will|would) (?:i|we) (?:need|get) (?:for|from|out of) "
                                 r"\d+(?:\.\d+)? ?(?:lbs?|pounds?) of [a-z ]{3,20}?|how many (?:quarts|pints|jars) (?:does|will|"
                                 r"would) \d+(?:\.\d+)? ?(?:lbs?|pounds?) of [a-z ]{3,20}? (?:make|fill|give|yield)|"
                                 r"how many (?:quarts|pints|jars)(?: of [a-z ]{3,20}?)? (?:does|will|"
                                 r"would|can) (?:a|one|\d+(?:\.\d+)?|two|three|half a) bushels? (?:of [a-z ]{3,20}? )?"
                                 r"(?:make|give|yield|fill|put up)|how many (?:quarts|pints|jars) (?:do|will|would) (?:i|we) "
                                 r"(?:need|get) (?:for|from) (?:a|one|\d+(?:\.\d+)?|two|three|half a) bushels? of "
                                 r"[a-z ]{3,20}?|how many (?:quarts|pints|jars) of [a-z ]{3,20}? (?:from|out of|in) (?:a|one|"
                                 r"\d+(?:\.\d+)?|two|three|half a) bushels?|how many (?:quarts|pints|jars) (?:from|out of|in) (?:a|one|\d+(?:\.\d+)?|"
                                 r"two|three|half a) bushels? of [a-z ]{3,20}?|how many bushels? of [a-z ]{3,20}? (?:do|"
                                 r"will|would|should) (?:i|we) need (?:for|to (?:can|put up|make)) \d+ (?:quarts|pints|"
                                 r"jars)(?: of [a-z ]{3,20}?)?|how many bushels? of [a-z ]{3,20}? for \d+ (?:quarts|"
                                 r"pints|jars))\s*[?.!]*\s*$", re.I), True),
    ("soap_lye_said", re.compile(r"^\s*(?:hey mia,? )?(?:how much lye (?:do|would|should|will) (?:i|we) (?:need|use)|how "
                                 r"much lye (?:for|goes in|in)|what(?:'s| is) (?:a|the) (?:lye|soap) (?:calculation|recipe)"
                                 r"(?: for)?|work out (?:the |my )?lye(?: for)?|lye calculation for|"
                                 # a bar's cure (a sweep, 2026-12-01: it went to the model)
                                 r"how long (?:do|does|should|will|to) (?:i |my |the |homemade |cold process )?(?:soap|soap "
                                 r"bars|bars of soap|bars|let (?:my |the )?soap) (?:need to |have to |take to |to )?cure)"
                                 r"[^?]{0,120}\s*[?.!]*"
                                 r"\s*$", re.I), True),
    # his gas mileage from his fill-ups (core/fuel_log; a sweep, 2026-12-01: the model had nothing to read)
    ("gas_mileage", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:my|the|our) (?:[a-z]+ )?(?:'s )?(?:gas mileage|mileage|"
                               r"mpg|fuel economy)|how (?:many|much) (?:miles|mpg) (?:a|per) gallon (?:am i|is (?:my|the|our) "
                               r"[a-z]+|does (?:my|the|our) [a-z]+) (?:getting|get)|how(?:'s| is) (?:my|the|our) (?:[a-z]+ )?"
                               r"(?:gas mileage|mileage|mpg)|what (?:mileage|mpg) (?:am i|is (?:my|the|our) [a-z]+) getting)"
                               r"(?: lately| these days| now)?\s*[?.!]*\s*$", re.I), True),
    # what firewood sells for (a sweep, 2026-12-01: the model had it); his own firewood product's price stays
    # price_my_goods' (earlier), and "how much firewood do I need" the winter's
    ("firewood_price", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:is|are|does|do|would|could|can) (?:a |one |my |our )?"
                                  r"(?:full |face )?(?:(?:cords?|bundles?) of (?:fire ?wood|wood|split wood|hardwood)|ricks?"
                                  r"(?: of (?:fire ?wood|wood|split wood|hardwood))?) (?:worth|sell for|go for|cost|bring)|"
                                  r"how much is (?:a |one )?(?:full |face )?cord of (?:fire ?)?wood|how much (?:is|are) "
                                  r"(?:my|our) (?:fire ?wood|cords? of (?:fire ?)?wood) worth|what(?:'s| is) (?:a |one )?(?:full |face )?"
                                  r"(?:cord|rick) of (?:fire ?wood|wood|hardwood) (?:worth|going for|selling for)|how much "
                                  r"(?:should|can|could) (?:i|we) (?:sell|charge for) (?:a cord of )?(?:fire ?wood|a cord|a "
                                  r"face cord)(?: for)?|what(?:'s| is) (?:the )?(?:going )?(?:price|rate) (?:of|for) "
                                  r"(?:fire ?wood|a cord(?: of (?:fire ?)?wood)?)|can (?:i|we) make money (?:selling|"
                                  r"cutting) fire ?wood|is (?:selling|cutting) fire ?wood worth it|"
                                  # delivered (a sweep, 2026-12-02: "charge for firewood delivery" went to the model)
                                  r"how much (?:(?:should|can|do|could) (?:i|we) |to )charge (?:for|to deliver) (?:a |one )?(?:full |face )?"
                                  r"(?:cord (?:of )?(?:fire ?)?wood|fire ?wood|cord)(?: split)?(?: and)?(?: delivery| delivered)?|"
                                  # sell it or burn it (a sweep of decisions, 2026-12-01)
                                  r"should (?:i|we) (?:sell|burn|use|keep) (?:my |our |the )?(?:fire ?wood|wood|cords?)"
                                  r"(?: or (?:sell|burn|use|keep)(?: it| them)?(?: myself| ourselves)?)|is it better to "
                                  r"(?:sell|burn) (?:my |our )?(?:fire ?wood|wood)(?: or (?:sell|burn|use) it)|"
                                  r"how much (?:money )?"
                                  r"(?:can|could|would|will) (?:i|we) make (?:selling|cutting(?: and selling)?|from) "
                                  r"(?:fire ?wood(?: bundles)?|bundles(?: of (?:fire ?)?wood)?|cords?(?: of (?:fire ?)?"
                                  r"wood)?))\s*[?.!]*\s*$", re.I), True),
    # the homestead's machines (core/equipment_rules, a sweep 2026-12-02: each went to the model): specific shapes only
    # the shop, a second round (a shop sweep two, 2026-12-11: 17 of 40 went to the model); equipment_rules decides
    ("equipment_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                  r"what(?:'s| is) the (?:gas|fuel)[- ](?:to[- ])?oil (?:mix|ratio) for (?:a |my )?(?:chain ?saw|trimmer|weed ?eater|leaf blower|blower)"
                                  r"|how (?:do|can|should) (?:i|we|you) change the oil (?:in|on) (?:my |a |the )?(?:lawn ?mower|riding mower|mower|tractor|generator|chain ?saw)"
                                  r"|why (?:does|is) (?:my |the )?(?:small engine|lawn ?mower|mower|generator) surg(?:e|ing)"
                                  r"|what does a fouled spark plug look like|what is (?:a )?fuel stabili[sz]er"
                                  r"|how (?:do|can|should) (?:i|we|you) (?:run|use|operate) (?:a |my |the )?generator safely"
                                  r"|how (?:do|can|should) (?:i|we|you) check (?:the )?hydraulic (?:fluid|oil)(?: (?:on|in) (?:a |my |the )?tractor)?"
                                  r"|how (?:do|can|should) (?:i|we|you) (?:use|run|drive|operate) (?:a |my |the )?tractor safely"
                                  r"|what(?:'s| is) (?:a |the )?pto|what does (?:a |the )?pto do"
                                  r"|how (?:do|can|should) (?:i|we|you) (?:hook up|attach|connect) (?:a |my |the )?(?:brush ?hog|bush ?hog|rotary cutter)"
                                  r"|how (?:do|can|should) (?:i|we|you) sharpen (?:a |my |the )?(?:brush ?hog|bush ?hog|rotary cutter) blades?"
                                  r"|how (?:do|can|should) (?:i|we|you) (?:change|fix|replace) (?:a |the )?tire on (?:a |my |the )?(?:riding mower|lawn tractor)"
                                  r"|how (?:do|can|should) (?:i|we|you) (?:patch|plug|fix) (?:a |my |the )?tractor tire"
                                  r"|why (?:does|is) (?:my |the )?(?:diesel|tractor|engine) smok(?:e|ing)"
                                  r"|how (?:do|can|should) (?:i|we|you) start (?:a |my |the )?diesel in the cold"
                                  r"|what(?:'s| is) (?:a |an engine )?block heater"
                                  r")\s*[?.!]*\s*$", re.I), True),
    ("equipment_rule", re.compile(r"^\s*(?:hey mia,? )?(?:what size tractor (?:do|should) (?:i|we) (?:need|get|buy)(?: for "
                                  r"[^?]{3,30}?)?|how (?:big|much horsepower|many horsepower) (?:of )?(?:a )?(?:tractor )?(?:do|"
                                  r"should) (?:i|we) (?:need|get) (?:for (?:a |my )?(?:\d+ acres?|(?:brush|bush) ?hog|rotary cutter|tiller|post hole "
                                  r"digger|baler|backhoe|loader|my land|my place|homestead|farm|hay|[a-z ]{0,10}acres))?|what "
                                  r"(?:attachments|implements) "
                                  r"(?:should|do) (?:i|we) (?:get|buy|need) for (?:my |a |the )?tractor|how (?:do|should|can) "
                                  r"(?:i|we|you) grease (?:my |a |the )?(?:tractor|loader|equipment)|why (?:is|does) (?:my |"
                                  r"the )?(?:tractor|diesel|truck|engine) (?:smoking|smoke|blowing) white(?: smoke)?|why is (?:my "
                                  r"|the )?diesel hard to start(?: in (?:the )?(?:cold|winter))?|what(?:'s| is) the difference "
                                  r"between (?:gas|gasoline) and diesel|how (?:do|can|should) (?:i|we|you) bleed (?:a |my |the )?"
                                  r"(?:diesel(?: engine)?|fuel (?:system|lines?|filter)|injectors?)|how (?:do|should|can) (?:i|we) "
                                  r"(?:store|winterize) (?:a |my |the )?(?:lawn ?mower|mower|tiller|small engine|chain ?saw|"
                                  r"generator)(?: for (?:the )?winter)?|how (?:do|can|should) (?:i|we|you) sharpen (?:a |my |the )?"
                                  r"(?:lawn ?)?mower blades?|what(?:'s| is) (?:the )?(?:best )?bar (?:and chain )?oil(?: for (?:a |"
                                  r"my )?chain ?saw)?|how much (?:weight )?can (?:a |my |the )?(?:3|three)[- ]point (?:hitch )?lift|"
                                  r"what(?:'s| is) (?:the )?pto (?:horsepower|hp)|how (?:do|can) (?:i|we|you) check (?:my |the )?"
                                  r"transmission fluid|how (?:do|can|should) (?:i|we|you) (?:add|top off|top up) (?:my |the |some )?transmission fluid|(?:why is|what does) (?:my |the |a )?check engine light (?:on|mean)|how "
                                  r"(?:do|can) (?:i|we|you) (?:replace|change) (?:a |my |the )?serpentine belt|how (?:do|can) (?:i|"
                                  r"we|you) (?:change|do) (?:my |the |our )?(?:own )?oil|how (?:do|can) (?:i|we|you) (?:change|fix) "
                                  r"(?:a |my |the )?(?:flat )?tire on (?:a |my |the )?tractor|how (?:do|can) (?:i|we|you) (?:fix|"
                                  r"find|stop) (?:a |my |the )?hydraulic leak)\s*[?.!]*\s*$", re.I), True),
    # crafts and trades (core/craft_rules, a sweep 2026-12-02: each went to the model): specific shapes only
    # the wood shop (a woodworking sweep, 2026-12-11: 29 of 40 went to the model); core/craft_rules.WOOD_HOW decides
    # mending and making (a mending sweep, 2026-12-11: 31 of 40 went to the model); craft_rules.MEND_HOW decides
    ("craft_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                              r"how (?:do|can|should) (?:i|we|you) (?:fix|patch|repair|mend) (?:a )?(?:hole|tear|rip) in (?:my |a |the )?(?:jeans|pants|jacket|coat|shirt|sweater|socks?|tent|work gloves|gloves)"
                              r"|how (?:do|can|should) (?:i|we|you) patch (?:my )?(?:jeans|work gloves|gloves|a jacket)"
                              r"|how (?:do|can|should) (?:i|we|you) darn (?:a |my )?(?:socks?|sweater)"
                              r"|how (?:do|can|should) (?:i|we|you) hem (?:my )?(?:pants|jeans|trousers|a skirt|curtains)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:fix|replace) (?:a |my |the )?(?:broken |stuck )?zipper"
                              r"|how (?:do|can|should) (?:i|we|you) thread (?:a |my |the )?sewing machine|why (?:does|is) my sewing machine (?:keep )?(?:jamming|bunching|skipping)"
                              r"|how (?:do|can|should) (?:i|we|you) sew a straight (?:seam|line)|how (?:do|can|should) (?:i|we|you) (?:fix|repair|mend) a (?:ripped|split|torn) seam"
                              r"|how (?:do|can|should) (?:i|we|you) waterproof (?:my )?(?:boots|shoes|a jacket|my jacket|a coat)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:repair|fix|resole) (?:a |my )?(?:leather )?(?:boots?|shoes)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:clean|condition) (?:my )?leather(?: boots| jacket| saddle)?"
                              r"|how (?:do|can|should) (?:i|we|you) sharpen scissors"
                              r"|how (?:do|can|should) (?:i|we|you) crochet(?: a granny square)?"
                              r"|how (?:do|can|should) (?:i|we|you) make a rag rug"
                              r"|how (?:do|can|should) (?:i|we|you) fix a snag in (?:a |my )?sweater"
                              r"|how (?:do|can|should) (?:i|we|you) (?:shrink|stretch|unshrink) (?:a |my )?(?:wool )?sweater(?: back)?"
                              r"|how (?:do|can|should) (?:i|we|you) (?:fix|repair) a (?:torn|broken|ripped) (?:backpack|bag) strap"
                              r"|how (?:do|can|should) (?:i|we|you) make a canvas tarp|how (?:do|can|should) (?:i|we|you) (?:sew|make) a feed sack (?:bag|tote)"
                              r"|how (?:do|can|should) (?:i|we|you) make (?:my own |homemade )?(?:soap|lip balm|a salve|an herbal salve)"
                              r"|how (?:do|can|should) (?:i|we|you) start (?:a |my first )?quilt"
                              r"|how (?:do|can|should) (?:i|we|you) make cordage(?: from plants)?"
                              r")\s*[?.!]*\s*$", re.I), True),
    ("craft_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                              r"how (?:do|can|should) (?:i|we|you) carve (?:a )?(?:wooden )?spoon"
                              r"|what (?:kind of )?wood is (?:the )?best for (?:a )?(?:spoons?|utensils?|spatulas?)|what woods? (?:should|can) (?:i|you) (?:use for|carve) spoons?"
                              r"|how (?:do|can|should) (?:i|we|you) (?:finish|oil|seal) (?:a |my )?(?:wooden |wood )?(?:spoons?|utensils?|spatulas?)"
                              r"|is (?:food[- ]grade )?mineral oil (?:food[- ]safe|safe for (?:food|cutting boards?|spoons?))"
                              r"|how (?:do|can|should) (?:i|we|you) sharpen (?:a |my )?(?:carving|whittling|sloyd|mora|hook|spoon) knife"
                              r"|how (?:do|can|should) (?:i|we|you) sharpen (?:a |my )?(?:carving |turning |bowl )?gouges?"
                              r"|how (?:do|can|should) (?:i|we|you) turn (?:a )?(?:wooden )?bowl(?: on (?:a |the |my )?lathe)?"
                              r"|why (?:is|are|did|does) (?:my |the )?(?:wooden )?(?:bowls?|blanks?) (?:keep )?(?:crack\w*|split\w*)"
                              r"|how (?:do|can|should) (?:i|we|you) dry (?:a |my )?(?:green(?: wood)?|wet|rough[- ]turned) (?:wood )?bowl"
                              r"|how (?:do|can|should) (?:i|we|you) (?:stop|keep|prevent) (?:my )?(?:wood|logs?|lumber|boards?|slabs?|cookies) (?:from )?(?:crack\w*|split\w*|check\w*)"
                              r"|how (?:do|can|should) (?:i|we|you) seal (?:the )?end ?grain"
                              r"|what(?:'s| is| should be) the moisture content (?:of|for) (?:dry|dried|kiln[- ]dried|seasoned) (?:wood|lumber)|how dry should (?:the )?(?:wood|lumber) be"
                              r"|how (?:do|can|should) (?:i|we|you) use (?:a )?(?:wood )?moisture meter"
                              r"|how (?:do|can|should) (?:i|we|you) make (?:a )?(?:end[- ]grain |edge[- ]grain )?(?:cutting|butcher|chopping|charcuterie) (?:board|block)"
                              r"|how (?:do|can|should) (?:i|we|you) glue up (?:a )?(?:panel|table ?top)"
                              r"|what glue is food[- ]?safe|is (?:titebond|wood glue) food[- ]?safe"
                              r"|how (?:do|can|should) (?:i|we|you) sand (?:wood )?smooth|what grit (?:sandpaper )?should (?:i|you) use"
                              r"|how (?:do|can|should) (?:i|we|you) apply (?:oil[- ]based |water[- ]based )?(?:polyurethane|poly|varnish)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:fix|stop|prevent|avoid) tear[- ]?out"
                              r"|how (?:do|can|should) (?:i|we|you) (?:use|set up|adjust) (?:a )?(?:hand |bench |block |jack |smoothing )?plane"
                              r"|how (?:do|can|should) (?:i|we|you) joint (?:a )?(?:board|edge)"
                              r"|how (?:do|can|should) (?:i|we|you) flatten (?:a )?(?:board|slab) (?:without a jointer|with a router|by hand)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:prevent|avoid|stop) kickback(?: on (?:a |the )?table saw)?"
                              r"|what(?:'s| is) a riving knife(?: for)?"
                              r"|how (?:do|can|should) (?:i|we|you) (?:make|carve) (?:a )?(?:wooden )?bowl without a lathe"
                              r"|how (?:do|can|should) (?:i|we|you) make (?:a )?(?:spoon|board|wood) butter|how (?:do|can|should) (?:i|we|you) make (?:a )?beeswax (?:finish|polish)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:burn|wood ?burn) (?:a )?(?:design|pattern|picture|name|letters) (?:in|into|on|onto) (?:wood|a board)|how (?:do|can|should) (?:i|we|you) get started (?:in|with) (?:wood ?burning|pyrography)"
                              r"|how (?:do|can|should) (?:i|we|you) mill (?:a )?(?:log|tree) (?:in)?to (?:lumber|boards|slabs)"
                              r"|how (?:do|can|should) (?:i|we|you) stabilize (?:spalted|punky|soft) wood"
                              r")\s*[?.!]*\s*$", re.I), True),
    ("craft_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                              # a forge to build (a whole-turn sweep, 2026-12-03: it went to the model)
                              r"how (?:do|can|should) (?:i|we) (?:build|make) (?:a |my own |an? simple |a simple |a "
                              r"homemade )?(?:propane |coal )?forge|"
                              # a sweep, 2026-12-02: a forge's heat and fuel, a wick, a quilt's price, a board's wood
                              r"how hot (?:does|should|do|must) (?:a |my |the )?forge (?:need to |have to )?(?:be|get|run)|"
                              r"what(?:'s| is) (?:a |the )?(?:forging|forge|welding) (?:temperature|temp|heat)|what(?:'s| is) "
                              r"the best (?:charcoal|coal|fuel) for (?:a |my )?forge|what (?:charcoal|coal|fuel) (?:should|do) "
                              r"(?:i|we|you) (?:use|burn) (?:for|in) (?:a |my )?forge|what (?:size )?wick (?:size )?(?:for|do "
                              r"i need for|should i use for) (?:a |an |my )?[\d.]+ ?(?:inch|in|\")? ?(?:candle|jar|container)|"
                              r"how (?:much|many dollars) (?:can|could|should) (?:i|we|you) (?:sell|charge for|get for) (?:a |"
                              r"an |my )?(?:handmade |hand ?made )?(?:baby |queen |king |throw )?quilts?(?: for)?|"
                              # selling online (a sweep, 2026-12-03)
                              r"what (?:sells|things sell|items sell|products sell) (?:well |best |the most )?on etsy|"
                              r"what(?:'s| are) the best (?:things|items) to sell on etsy|how much (?:can|could|do) (?:i|"
                              r"we|you|people|sellers) (?:make|earn) (?:on|from|selling on) etsy|(?:how much )?(?:are|"
                              r"what are) etsy(?:'s)? fees|is (?:selling on )?etsy worth it|how (?:do|can|should) (?:i|we) "
                              r"sell (?:things |stuff |items )?on (?:facebook )?marketplace|how "
                              r"(?:do|should|can) (?:i|we) price (?:my|our) (?:woodworking|wood ?work|crafts?|wooden "
                              r"\w+|furniture|carvings?|pottery|turnings?)|what (?:do|does) "
                              r"(?:a |an )?(?:handmade )?quilts? sell for|what wood (?:is (?:the )?best|should (?:i|we|you) "
                              r"use|do (?:i|we|you) use) for (?:a |my )?cutting boards?|"
                              r"how (?:do|can|should) (?:i|we|you) (?:get started|start|begin|get into) "
                              r"(?:in |with )?blacksmith\w*|what (?:do|will) (?:i|we|you) need (?:for|to (?:build|make|start)) "
                              r"(?:a |my )?(?:forge|blacksmith\w*)|how (?:do|can|should) (?:i|we|you) (?:build|make) (?:a |my )?"
                              r"(?:propane |coal |gas )?forge|how (?:do|can|should) (?:i|we|you) (?:harden|heat treat|quench) "
                              r"(?:a |my |the )?(?:knife|blade|steel|chisel)|how (?:do|can|should) (?:i|we|you) temper (?:a |my "
                              r"|the )?(?:steel|knife|blade|chisel|spring)|how (?:do|can|should) (?:i|we|you) (?:bark|veg|"
                              r"vegetable)[- ]?tan(?: (?:a |my )?(?:hide|leather|deer ?skin))?|how (?:do|can|should) (?:i|we|you) "
                              r"tan (?:a |my )?(?:hide|leather|deer ?skin) with (?:bark|tannins?|oak)|how (?:do|can|should) (?:i|"
                              r"we|you) (?:sew|stitch|hand sew|hand stitch) leather|what(?:'s| is) the best leather for (?:a )?"
                              r"belts?|what leather (?:should i use )?for (?:a )?belts?|how (?:do|can|should) (?:i|we|you) "
                              r"(?:build|make) (?:a |my )?work ?bench|what(?:'s| is) the best wood for (?:a )?cutting boards?|"
                              r"what (?:oil|finish|wax) (?:for|on|should i use (?:for|on)) (?:a |my )?cutting boards?|how "
                              r"(?:do|can) (?:i|we|you) (?:make|carve) (?:a )?wooden spoons?|what(?:'s| is) the best wood for "
                              r"(?:carving|whittling)|how (?:do|can) (?:i|we|you) (?:spin|felt) (?:wool|yarn|fleece)|how (?:do|"
                              r"can) (?:i|we|you) (?:learn to )?knit|how (?:do|can) (?:i|we|you) sew (?:on )?a button|how (?:do|"
                              r"can) (?:i|we|you) (?:make|sew) (?:a |my first )?quilt|how (?:do|can) (?:i|we|you) (?:weave|make) "
                              r"a basket|how (?:do|can) (?:i|we|you) make soap without lye|how (?:do|can) (?:i|we|you) make "
                              r"(?:my own |homemade )?paper|how (?:do|can) (?:i|we|you) braze(?: [a-z ]{3,25}?)?|how (?:do|can) "
                              r"(?:i|we|you) (?:solder|sweat) (?:a )?copper (?:pipe|fittings?|joint))\s*[?.!]*\s*$", re.I),
     True),
    # the woods, the wild and the hunt (core/woods_rules, a sweep 2026-12-02: each went to the model); the table decides,
    # the route needs the subject's own word
    # specific shapes only: "how many rabbits do I have" or "my apple trees" are their own (the suite)
    # the outdoors (an outdoors sweep, 2026-12-11: 14 of 40 went to the model); core/woods_rules decides
    # the hunt and the water (a hunting and fishing sweep, 2026-12-11: 21 of 40 went to the model); woods_rules decides
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                              r"how (?:do|can|should) (?:i|we|you) (?:skin|take the hide off) (?:a |my |the )?deer"
                              r"|how (?:do|can|should) (?:i|we|you) cure (?:venison|deer meat)|how (?:do|can|should) (?:i|we|you) make (?:venison )?(?:summer sausage|corned venison)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:set up|string|rig|spool) (?:a |my |the )?fishing (?:rod|pole|line|reel)"
                              r"|what (?:bait|baits|lures?) (?:should (?:i|we) use |do (?:i|we) use |is best |works? best )?(?:for|to catch) (?:bass|catfish|cats|trout)|what (?:should|do) (?:i|we) use (?:to catch|for) (?:bass|catfish|trout)"
                              r"|how (?:do|can|should) (?:i|we|you) catch (?:a )?trout"
                              r"|how thick (?:does|should|must) (?:the )?ice (?:be|need to be)(?: (?:to walk on|to stand on|for ice fishing|to drive on|for a (?:truck|car|snowmobile|atv)))?|is (?:the )?ice (?:on (?:the |my )?(?:pond|lake) )?(?:thick enough|safe)(?: to (?:walk|stand|fish|drive) on)?|how (?:do|can|should) (?:i|we|you) (?:go )?ice fish(?:ing)?(?: safely)?"
                              r"|how (?:do|can|should) (?:i|we|you) keep (?:a |my |the )?fish (?:fresh|cold|good)(?: after (?:catching(?: (?:it|them))?|i catch (?:it|them)))?"
                              r"|how (?:do|can|should) (?:i|we|you) (?:clean|pluck|dress|skin|process) (?:a |my |the )?(?:wild )?(?:ducks?|geese|goose|pheasants?|grouse)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:use|set up|place|hang|put up) (?:a |my |the )?trail cam(?:era)?s?"
                              r"|how (?:do|can|should) (?:i|we|you) (?:track|trail|find|recover) (?:a |my |the )?(?:wounded|hit|shot) deer"
                              r"|where (?:should|do) (?:i|we|you) (?:aim|shoot) (?:on |at )?(?:a |the )?deer|where(?:'s| is) the (?:best )?(?:shot|kill zone|vitals?) on a deer"
                              r"|how (?:do|can|should) (?:i|we|you) (?:hang|put up|set up|climb (?:into|up to)|use) (?:a |my |the )?(?:tree ?stand|deer stand|climbing stand|ladder stand)(?: safely)?"
                              r"|how (?:do|can|should) (?:i|we|you) clean (?:a |my |the )?(?:rifle|gun|shotgun|pistol|handgun|firearm)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:store|keep|lock up) (?:my |the |our )?(?:guns?|rifles?|shotguns?|firearms?) safely|how (?:do|can|should) (?:i|we|you) safely store (?:my |the |our )?(?:guns?|rifles?|firearms?)"
                              r"|what (?:do|can|should) (?:i|we|you) do with (?:a |my |the )?(?:deer ?hide|deer ?skin)"
                              r"|(?:can|should) (?:i|we|you) eat (?:a |my |the )?deer (?:with|that has|that tested positive for) (?:chronic wasting disease|cwd)|what is (?:chronic wasting disease|cwd)"
                              r"|how (?:do|can|should) (?:i|we|you) check (?:a |my |the )?deer for ticks|(?:do|can) (?:i|we) get ticks from (?:a |my |the )?deer"
                              r"|how (?:do|can|should) (?:i|we|you) (?:age|tell the age of) (?:a |my |the )?deer(?: by (?:its|the) (?:teeth|jaw))?|how old is (?:a |my |the )?deer"
                              r")\s*[?.!]*\s*$", re.I), True),
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                              r"how (?:do|can|should) (?:i|we|you) (?:read|use) a (?:topo(?:graphic(?:al)?)? )?(?:topo|contour) ?map|how (?:do|can|should) (?:i|we|you) read a topographic map|how (?:do|can|should) (?:i|we|you) read contour lines"
                              r"|how (?:do|can|should) (?:i|we|you) (?:stay|keep) warm if (?:i'?m|i am|we'?re|we are|i get|we get) (?:stranded|stuck) in (?:the )?(?:cold|snow|winter)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:keep|avoid) (?:from )?getting lost in the (?:woods|forest|wilderness)"
                              r"|what (?:should|do) (?:i|we) do if (?:i|we) (?:get|am|are|got) lost(?: in the (?:woods|forest|wilderness))?"
                              r"|how (?:do|can|should) (?:i|we|you) bank (?:a|the|my) (?:fire|wood ?stove|stove)(?: (?:overnight|for the night))?"
                              r"|what plants are (?:edible|safe to eat) in the (?:woods|forest|wild)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:identify|recogni[sz]e|spot) poison (?:ivy|oak|sumac)|what does poison (?:ivy|oak|sumac) look like"
                              r"|how (?:do|can|should) (?:i|we|you) (?:avoid|prevent|keep off) ticks|how (?:do|can|should) (?:i|we|you) keep ticks off(?: me)?"
                              r"|how (?:do|can|should) (?:i|we|you) hang a bear (?:bag|hang)"
                              r"|what (?:do|should) (?:i|we|you) do if (?:i|we|you) (?:see|meet|encounter|run into) a (?:black |brown |grizzly )?bear"
                              r"|what (?:do|should) (?:i|we|you) do if (?:i|we|you) (?:see|meet|encounter|run into) a (?:mountain lion|cougar|puma)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:make|build) a solar still"
                              r"|how (?:do|can|should) (?:i|we|you) dig a cat ?hole"
                              r"|how (?:do|can|should) (?:i|we|you) (?:collect|catch|harvest) rain ?water"
                              r")\s*[?.!]*\s*$", re.I), True),
    # the field: hunting, fishing, foraging and getting found (a field sweep, 2026-12-11: 20 of 40 went to the model,
    # two to the wrong answer); the table (core/woods_rules) decides, the route needs the subject's own words
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                              r"how long (?:should|do|can) (?:i|we|you) (?:hang|age) (?:a|the|my|our) (?:deer|venison|buck|doe|elk)(?: before (?:butchering|processing|cutting)(?: it)?)?"
                              r"|how (?:do|can|would) (?:i|we|you) (?:tell|know) (?:if|whether) (?:a |wild )?mushrooms? (?:is|are) "
                              r"(?:poisonous|safe|edible|toxic)|are (?:wild )?mushrooms? (?:safe|edible|poisonous)"
                              r"|(?:are|is) dandelions? (?:edible|safe to eat)|can (?:i|you|we) eat (?:dandelions?|acorns?|cattails?)"
                              r"|are (?:acorns?|cattails?) (?:edible|safe to eat)"
                              r"|what (?:wild )?(?:plants?|greens|foods?) can (?:i|we|you) (?:eat|forage)(?: in (?:the )?(?:spring|summer|fall|autumn|winter))?"
                              r"|what(?:'s| is| can (?:i|we)) (?:in season to )?forage(?: in (?:the )?(?:spring|summer|fall|autumn|winter))?"
                              r"|what(?:'s| is) in season to forage(?: in (?:the )?(?:spring|summer|fall|autumn|winter))?"
                              r"|how (?:do|can|should) (?:i|we|you) (?:make|harvest) cattail(?: flour)?|how (?:do|can|should) (?:i|we|you) "
                              r"leach acorns|how (?:do|can|should) (?:i|we|you) (?:make|use) acorn (?:flour|meal)"
                              r"|how (?:do|can) (?:i|we|you) (?:find|tell) (?:north|which way is north|direction) without (?:a )?(?:compass|gps|phone)"
                              r"|how (?:do|can) (?:i|we|you) navigate without (?:a )?(?:compass|gps)"
                              r"|how (?:do|can|should) (?:i|we|you) set (?:a |up a )?snares?(?: for (?:a )?(?:rabbits?|squirrels?))?"
                              r"|how (?:do|can|should) (?:i|we|you) (?:sight in|zero) (?:a|my|the) (?:rifle|scope|gun)"
                              r"|how (?:do|can|should) (?:i|we|you) render (?:deer|venison|elk) (?:fat|tallow|suet)"
                              r"|how (?:do|can|should) (?:i|we|you) pluck (?:a|the|my) (?:wild )?turkey"
                              r"|how (?:do|can) (?:i|we|you) (?:find|get|harvest) wild honey"
                              r"|what knots (?:do (?:i|we) need|should (?:i|we) know)(?: for (?:camping|the outdoors|survival))?"
                              r"|how (?:do|can|should) (?:i|we|you) signal for (?:help|rescue)(?: if (?:i'?m|i am|we'?re|we are) lost)?"
                              r"|how (?:do|can) (?:i|we|you) (?:keep|stay) warm (?:sleeping|camping) (?:outside|outdoors|out) in (?:the )?winter"
                              r"|how (?:do|can|should) (?:i|we|you) make char ?cloth"
                              r"|how (?:do|can|should) (?:i|we|you) (?:hot )?smoke (?:fish|trout|salmon|catfish)"
                              r"|how (?:do|can|should) (?:i|we|you) (?:make|build) a fish trap"
                              r"|what(?:'s| is) (?:the )?best bait for (?:channel |blue |flathead )?cat ?fish"
                              r"|how (?:do|can|should) (?:i|we|you) make (?:a )?fish(?:ing)? hooks?(?: from scratch| in the wild| by hand)?"
                              r")\s*[?.!]*\s*$", re.I), True),
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|can|should) (?:i|we|you) (?:safely )?(?:fell|cut down|drop) "
                              r"(?:a|the|this|that|my) (?:big |dead |leaning )?tree(?: safely)?|which way (?:will|does|is) (?:a|"
                              r"the|this|that|my) tree (?:going to )?fall|how (?:do|can|should) (?:i|we) (?:manage|improve|thin|"
                              r"take care of) (?:my|the|our|a) (?:woodlot|woods|forest|timber|wood ?land)|"
                              # a whole-turn sweep, 2026-12-03: these went to the model
                              r"how many acres(?: of (?:woods|woodlot|forest|timber|trees|hardwoods?))? (?:do (?:i|we) need |"
                              r"does it take )?(?:for|to (?:heat with|supply|cut)) (?:my )?firewood|how many trees "
                              r"(?:are |make |does it take to make |for )?(?:in )?(?:a|one) (?:full )?cord(?: of (?:fire)?wood)?|"
                              r"how many cords (?:are |"
                              r"is )?(?:per|an|in an|in a|each|to an|to the) acre(?: of [a-z ]{3,20}?)?|when(?:'s| is) the (?:best|"
                              r"right|good) time to (?:cut|fell|split) (?:fire ?)?wood|when (?:should|do) (?:i|we) cut (?:my )?"
                              r"(?:fire ?)?wood|how (?:do|can|should) (?:i|we|you) tap (?:a|my|the|our) maple(?: trees?)?|what "
                              r"wild (?:plants|greens|foods?|edibles?|berries) (?:can|are|is) (?:i |we |you )?(?:eat|safe to eat|"
                              r"edible)|how (?:do|can|should) (?:i|we) (?:start )?forag\w*(?: for [a-z ]{3,20}?)?|when (?:do|does|"
                              r"are) ramps (?:come up|in season|ready|grow)|where do ramps grow|how (?:do|can) (?:i|we|you) make "
                              r"dandelion (?:tea|coffee)|how (?:do|can|should) (?:i|we|you) (?:clean|dress|skin|gut|butcher|"
                              r"process) (?:a|the) (?:wild )?(?:rabbit|squirrel)|how (?:do|can|should) (?:i|we|you) field "
                              r"dress (?:a|my|the) (?:deer|elk|buck|doe)|what (?:caliber|calibre|cartridge|rifle)(?: is best)? "
                              r"(?:for|should i use for|do i need for) (?:a )?(?:deer|elk|hogs?|bear)|when (?:is|does) (?:deer|"
                              r"turkey|duck|elk|bear|hunting) season(?: open| start| begin)?|how (?:do|can|should) (?:i|we|you) "
                              r"sharpen (?:an?|my|the) (?:knife|knives|axe|hatchet|machete|blade)|how (?:do|can|should) (?:i|we|you) "
                              r"store (?:my )?(?:ammo|ammunition)|how (?:do|can|should) (?:i|we|you) (?:trap|snare|catch) (?:a |an )?"
                              r"(?:wild )?(?:rabbits?|squirrels?|raccoons?|coons?)|how (?:do|can) (?:i|we|you) set (?:a|up a) "
                              r"snare|how long can (?:you|a person|someone|people) (?:survive|live|go|last) without (?:water|"
                              r"food))\s*[?.!]*\s*$", re.I), True),
    # getting ready and getting through (a preparedness sweep, 2026-12-11: 16 of 40 went to the model);
    # core/offgrid_rules.PREPARE decides; a danger now is the floors' and core/storm_ready's first
    ("offgrid_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"how (?:do|can|should) (?:i|we|you) (?:make|pack|build|put together) (?:a |my |an )?(?:bug[- ]?out|go|get[- ]?home|grab[- ]and[- ]go|evacuation) bag"
                                r"|what (?:should|goes) (?:be )?in (?:a |my )?(?:bug[- ]?out|go|get[- ]?home|evacuation) bag"
                                r"|what (?:should|do) (?:i|we|you) do (?:in|during) (?:a )?power (?:outage|failure|cut)"
                                r"|how (?:do|can|should) (?:i|we|you) (?:safely )?(?:use|run) (?:a |my |the )?(?:portable )?generator(?: safely)?"
                                r"|where (?:should|do|can) (?:i|we|you) (?:put|place|set up|run) (?:my |the |a )?(?:portable )?generator"
                                r"|what (?:should|do) (?:i|we|you) do (?:in|during) (?:a |an )?(?:tornado|flood|earthquake)"
                                r"|how (?:do|can|should) (?:i|we|you) find water (?:in the wild|in the woods|outdoors|in the wilderness)"
                                r"|how (?:do|can|should) (?:i|we|you) store propane(?: (?:safely|tanks?|cylinders?))?"
                                r"|how much food (?:should|do) (?:i|we) (?:store|keep|stock|have)(?: on hand)?"
                                r"|what foods? (?:lasts?|keeps?|stores?) (?:the )?longest"
                                r"|how (?:do|can|should) (?:i|we|you) rotate (?:my |our )?(?:food storage|food stores|pantry|stockpile|canned goods)"
                                r"|what should (?:i|we) (?:have|keep|carry) in (?:my |the |our )?(?:car|truck|vehicle) for (?:the )?winter"
                                r"|how (?:do|can|should) (?:i|we|you) (?:make|create|write) (?:a |our |my )?(?:family |household )?emergency plan"
                                r"|what (?:documents|papers) should (?:i|we) (?:keep|have|save)(?: (?:in|for) (?:an |a )?(?:emergency|disaster))?"
                                r"|how (?:do|can|should) (?:i|we|you) store (?:my |spare |extra )?batteries"
                                r"|how (?:do|can|should) (?:i|we|you) (?:prepare|get ready) for (?:a )?(?:wildfire|forest fire)(?: season)?"
                                r"|how (?:do|can|should) (?:i|we|you) (?:protect|fireproof) (?:my )?(?:house|home|property) (?:from|against) (?:a )?wildfires?"
                                r")\s*[?.!]*\s*$", re.I), True),
    # off-grid systems (core/offgrid_rules, a sweep 2026-12-02: each went to the model); the table decides, the route
    # needs the system's own word
    ("offgrid_rule", re.compile(r"^(?=[^?]*\b(?:compost(?:ing)? toilets?|bucket toilets?|humanure|gr[ae]y ?water|rain ?water|"
                                r"wood[- ]?(?:burning )?stoves?|woodstoves?|lithium|lifepo4|lead[- ]?acid|series|parallel|"
                                r"net[- ]?meter\w*|off[- ]?grid|without (?:a fridge|electricity|power|refrigeration)|spring ?house|"
                                r"root cellar|cords?|sunlight|sodis|find\w* water|how deep[^?]*\bwells?|dig a well|drill a well|outhouses?|privy|pit toilets?|latrines?|gasoline|diesel|"
                                r"solar (?:oven|cooker)|rocket (?:stove|mass heater)|cheapest|permits?)\b)\s*(?:hey mia,? )?"
                                r"(?:how (?:do|does|can|should|would|far|big|many|much|deep) |what(?:'s| is| are) |can (?:i|we|you) |"
                                r"is |should (?:i|we) |do (?:i|we) need )[^?]{3,70}?\s*[?.!]*\s*$", re.I), True),
    # the barrel, the tank, the roof's first flush, the creek and the well's shock (a water sweep, 2026-12-10): each
    # question's own shape, never the bare noun ("how much water do we keep in the rain barrels" is her records')
    ("offgrid_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"(?:is|can (?:i|we|you)) [^?]{0,30}\b(?:drink\w*|potable)\b[^?]{0,30}\b(?:rain ?barrels?|"
                                r"roofs?)\b[^?]*|is (?:my |the )?rain ?barrel water (?:safe|ok|okay|good) to drink|"
                                r"how (?:big|long|much) [^?]{0,30}\bfirst[- ]?flush\b[^?]*|"
                                r"how many (?:rain )?(?:barrels|drums) [^?]{0,40}\broof\b[^?]*|"
                                # never "the water tank" or "the tank": on a homestead with fish it can be the aquaponics tank, where
                                # bleach kills them (the everyday corpus keeps "how do I clean the water tank" out)
                                r"how (?:do|should|often should) (?:i|we|you) clean (?:a|my|the|our) (?:rain ?barrel|rain(?:water)? tank|(?:water )?storage tank|drinking water tank|(?:water )?cistern|tote)s?|"
                                r"(?:my|the|our) (?:rain ?barrel|rain(?:water)? tank|(?:water )?storage tank|drinking water tank|cistern|tote)s? (?:has|have|is full of|is "
                                r"crawling with) (?:mosquito\w*|wigglers|larvae)|"
                                r"(?:the water in )?(?:my|the|our) (?:rain ?barrel|rain(?:water)? tank|(?:water )?storage tank|drinking water tank|cistern|tote)s? (?:is|are|has|"
                                r"have|turned|went|going|is turning) (?:green|slimy|full of algae)|"
                                r"how (?:do|can|should) (?:i|we) keep (?:my|the|our) (?:rain ?barrel|(?:water )?tank|cistern|"
                                r"tote)s? from freezing|"
                                r"can (?:i|we|you) drink (?:the )?water (?:from|out of|in) (?:the|a|my|our) (?:creek|stream|"
                                r"river|pond|lake)|"
                                r"how (?:do|should|often should) (?:i|we|you) (?:shock|chlorinate|disinfect|sanitize) "
                                r"(?:chlorinate )?(?:my|the|a|our) well)\s*[?.!]*\s*$", re.I), True),
    # the seasons' own shapes (a weather sweep, 2026-12-10)
    ("offgrid_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"how (?:do|can|should) (?:i|we) (?:protect|cover) (?:my |the |our )?(?:plants|garden|crops|"
                                r"beds|tomatoes|seedlings) (?:from|against) (?:a |the )?frost|when should (?:i|we) cover (?:my|"
                                r"the|our) (?:garden|plants|beds|crops)|"
                                r"how (?:do|should|can) (?:i|we) (?:prepare|prep|get|put) (?:my |the |our )?garden (?:ready )?"
                                r"(?:for winter|to bed)|"
                                r"what (?:should|do) (?:i|we) do to (?:get|be) ready for winter|how (?:do|should|can) (?:i|we) "
                                r"(?:get|be) ready for winter|"
                                r"how (?:do|can|should) (?:i|we) keep (?:my |the |our )?(?:animals|livestock|chickens|hens|goats|"
                                r"pigs|rabbits|cows|cattle|horses) cool(?: in (?:a|the) (?:heat wave|heat|hot weather))?|"
                                r"how (?:do|can|should) (?:i|we) keep (?:my |the |our )?(?:barn|coop|stable) warm|"
                                r"how (?:do|should|can) (?:i|we) winterize (?:my |the |our |a )?(?:house|home|cabin)|"
                                r"how (?:do|can|should) (?:i|we) keep (?:the )?snow off (?:my |the |our )?greenhouse)"
                                r"\s*[?.!]*\s*$", re.I), True),
    # power's own shapes (a power sweep, 2026-12-10)
    ("offgrid_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"how much (?:gas|fuel|gasoline) (?:does|will|would) (?:a|my|the) (?:portable |inverter )?"
                                r"generator (?:use|burn)[^?]{0,25}|"
                                r"can (?:i|we|you) run (?:a|my|the) (?:space )?heater (?:on|off|from) (?:a|my|the) power "
                                r"station|"
                                r"why (?:is|does) (?:my|the|our) generator (?:keep )?(?:surg\w*|hunt\w*|revving)[^?]{0,20}|"
                                r"how many (?:batteries|lithium batteries) (?:do|would|will) (?:i|we) need for (?:a|an|my) "
                                r"[\d,.]+ ?k?(?:w|watts?)(?: \w+)? inverter|"
                                r"what(?:'s| is) the difference between (?:a )?(?:pwm and (?:an? )?mppt|mppt and (?:a )?pwm)"
                                r"(?: charge controllers?| controllers?)?|"
                                r"how (?:do|should|can) (?:i|we) wire (?:up )?(?:a |an |my )?12 ?v(?:olt)? (?:led )?"
                                r"(?:lights?|lamps?|bulbs?)|"
                                r"can (?:i|we|you) charge (?:a|my|the) (?:car|truck|tractor) battery (?:with|from|off) (?:a |my "
                                r"|the )?solar(?: panels?)?|"
                                r"what (?:gauge|size) (?:of )?wire (?:do (?:i|we) need )?(?:from|for) (?:my |the )?solar "
                                r"panels?(?: to (?:my |the )?(?:charge )?controller)?)\s*[?.!]*\s*$", re.I), True),
    # firewood and wood heat (a sweep, 2026-12-10: each went to the model), only these question shapes
    ("offgrid_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"how (?:do|can) (?:i|you) (?:know|tell) (?:if|when) (?:my |the )?(?:fire ?wood|wood) is "
                                r"(?:dry|seasoned)(?: enough)?(?: to burn)?|"
                                r"(?:what(?:'s| is)|how big is) (?:a |one )?(?:full )?cord(?: of (?:fire ?)?wood)?|"
                                r"(?:can|should) (?:i|we|you) burn (?:pine|softwood|fir|spruce|cedar)(?: wood)? in (?:a |my |"
                                r"the |our )?(?:wood ?stove|stove|fireplace)|"
                                r"how (?:do|can) (?:i|we) split (?:fire ?)?wood (?:easier|faster|better|by hand)|"
                                r"how (?:do|should) (?:i|we) stack (?:my |the )?(?:fire ?)?wood(?: so it dries)?|"
                                r"what(?:'s| is) creosote|"
                                r"how (?:do|should|can) (?:i|we|you) (?:start|light|build|get) (?:a |the )?fire (?:going )?in (?:a |"
                                r"my |the |our )?(?:wood ?stove|stove|firebox)|"
                                r"how (?:do|can) (?:i|we) keep (?:my |the |our )?(?:wood ?stove|fire) (?:going|burning|lit) "
                                r"(?:all night|overnight|through the night)|"
                                r"(?:why does |why is )?(?:my|the|our) (?:wood ?stove|stove|fireplace) glass (?:keeps? "
                                r"getting|keeps? going|is|turns?|getting) (?:black|dirty|sooty)|"
                                r"what (?:size|gauge) extension cord (?:do|should) (?:i|we) (?:need|use|get) for (?:my |a |the )?"
                                r"(?:table saw|miter saw|saw|compressor|air compressor|power tools?|tools?|welder))"
                                r"\s*[?.!]*\s*$", re.I), True),
    # what she knows about a topic, from her own tools (core/capabilities.know_about, a sweep 2026-12-02: "about
    # goats" had asked which person)
    ("know_about", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:do|else do) you know about|what can you tell me about|what "
                              r"(?:can|could) you help (?:me )?with (?:on|for|about|in)(?: the| my| our)?|what (?:all )?do you "
                              r"have (?:on|about|for)) (?![^?]*\b(?:why|how|what|when|where|and|or)\b)[a-z' -]{3,30}?"
                              r"\s*[?.!]*\s*$", re.I), True),  # "teach me about" is her courses' (never this)
    # a kitchen sweep (2026-12-11: 12 of 40 went to the model); core/kitchen_making's last rows decide
    # the everyday kitchen (a kitchen sweep three, 2026-12-11: 28 of 40 went to the model; plain recipes stay its own)
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?(?:"
                               r"how (?:do|can|should) (?:i|we|you) cook (?:a |the )?steaks?"
                               r"|how (?:do|can|should) (?:i|we|you) (?:cook|soak) (?:dry|dried) beans"
                               r"|how (?:do|can|should) (?:i|we|you) (?:cook|make) (?:a )?(?:pot |chuck |beef |pork |venison )?roast"
                               r"|how (?:do|can|should) (?:i|we|you) use a (?:slow cooker|crock ?pot)"
                               r"|how (?:do|can|should) (?:i|we|you) sear (?:meat|a steak|a roast|chicken)"
                               r"|how (?:do|can|should) (?:i|we|you) make (?:stock|broth) from (?:scraps|vegetable scraps|veggie scraps)"
                               r"|how (?:do|can|should) (?:i|we|you) (?:substitute|replace|make) buttermilk|what can (?:i|we) (?:use|substitute) (?:for|instead of) buttermilk"
                               r"|how (?:do|can|should) (?:i|we|you) feed (?:a |my )?sourdough starter"
                               r"|how (?:do|can|should) (?:i|we|you) thicken (?:a |my |the )?(?:soup|stew|chili|sauce)"
                               r"|how (?:do|can|should) (?:i|we|you) make (?:a )?roux"
                               r"|how (?:do|can|should) (?:i|we|you) carameli[sz]e onions"
                               r"|how (?:do|can|should) (?:i|we|you) roast (?:vegetables|veggies)"
                               r")\s*[?.!]*\s*$", re.I), True),
    # putting food by (a putting-by sweep, 2026-12-11: 13 of 40 went to the model); kitchen_making decides
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?(?:"
                               r"how (?:do|can|should) (?:i|we|you) (?:know|tell) if (?:my |the )?(?:jars?|lids?) (?:sealed|are sealed|is sealed)|how (?:do|can|should) (?:i|we|you) check (?:my |the )?(?:jar|canning) seals|what (?:do|should) (?:i|we) do (?:if|when|with) (?:a |my |the )?jars? (?:didn'?t|did not|don'?t|that didn'?t) seal"
                               r"|can (?:i|you|we) freeze tomatoes whole"
                               r"|how (?:do|can|should) (?:i|we|you) store carrots in (?:sand|sawdust)"
                               r"|how (?:do|can|should) (?:i|we|you) cure (?:my )?(?:garlic|winter squash|squash|pumpkins|butternut squash)"
                               r"|how (?:do|can|should) (?:i|we|you) make freezer jam"
                               r"|how (?:do|can|should) (?:i|we|you) (?:make|can) salsa (?:for|to) can(?:ning)?|how (?:do|can|should) (?:i|we|you) can (?:my own |homemade )?salsa"
                               r"|how (?:do|can|should) (?:i|we|you) (?:make|can) (?:sweet |pickle |corn |zucchini )?relish"
                               r"|how (?:do|can|should) (?:i|we|you) freeze milk|can (?:i|you|we) freeze milk"
                               r"|how (?:do|can|should) (?:i|we|you) smoke (?:meat|a pork shoulder|pork|a brisket|ribs|chicken|a turkey)"
                               r")\s*[?.!]*\s*$", re.I), True),
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?(?:"
                               r"why (?:is|are|did) (?:my |the )?(?:sauerkraut|kraut|kimchi) (?:so |turn |go |get |turning |going )?(?:slimy|soft|mushy|pink)"
                               r"|why (?:are|did) (?:my |the )?pickles (?:so |turn |go |get )?(?:soft|mushy|limp|hollow)|how (?:do|can|should) (?:i|we|you) keep (?:my )?pickles (?:crunchy|crisp)"
                               r"|why (?:is|was) my (?:bread|loaf|sourdough) (?:so )?(?:dense|heavy|gummy)"
                               r"|(?:do|should) (?:i|we|you) (?:need to |have to )?blanch (?:vegetables|veggies|[a-z]+(?: beans)?) before freezing(?: (?:them|it))?"
                               r"|how (?:do|can|should) (?:i|we|you) store (?:flour|rice|white rice) (?:long[- ]term|for years|for a long time)"
                               r"|how (?:do|can|should) (?:i|we|you) water ?glass (?:eggs|my eggs)"
                               r"|how (?:do|can|should) (?:i|we|you) make (?:jam|jelly|preserves) without pectin"
                               r"|how (?:do|can|should) (?:i|we|you) make (?:ghee|clarified butter)"
                               r"|how (?:do|can|should) (?:i|we|you) (?:make|brew) kombucha"
                               r"|how (?:do|can|should) (?:i|we|you) smoke (?:a |the )?brisket"
                               r"|how (?:do|can|should) (?:i|we|you) sharpen (?:a |my |the )?(?:kitchen |chef'?s? )?knife"
                               r")\s*[?.!]*\s*$", re.I), True),
    # putting food by and making it (core/kitchen_making, a sweep 2026-12-02: each went to the model); the table decides
    # specific shapes only: "quit smoking", water for the chickens and a jar of honey are never these (the suite)
    # everyday cooking and keeping (a cooking sweep, 2026-12-10: each went to the model), only these shapes
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?(?:"
                               r"how long (?:can|does|do|will|is) (?:cooked )?rice (?:stay|last|keep|be good|good)(?: in the "
                               r"fridge)?|"
                               r"how (?:do|should|can) (?:i|we|you) (?:thaw|defrost) (?:a |the |my )?(?:frozen )?turkey|"
                               r"how long (?:do|does|will|are|can) (?:hard[- ]?boiled|boiled) eggs (?:last|keep|be good|good|stay "
                               r"good)(?: in the fridge)?|"
                               r"can (?:i|you|we) freeze (?:milk|cream|raw milk|half and half)|"
                               r"how (?:do|can) (?:i|we) (?:make|get) (?:my |the )?(?:bread|dough) (?:to )?rise (?:faster|"
                               r"quicker)|"
                               r"how long (?:do|should) (?:i|you|we) (?:boil|cook) (?:the )?corn(?: on the cob)?|"
                               r"how long (?:is|does|will|can) (?:raw )?ground (?:beef|pork|turkey|meat|venison) (?:good|last|"
                               r"keep|stay good)(?: in the fridge)?|"
                               r"how (?:do|can) (?:i|we) keep (?:my |the )?brown sugar (?:soft|from (?:getting|going) hard)|"
                               r"how (?:do|can|should) (?:i|we|you) make (?:a |the |some )?(?:pan )?gravy(?: from drippings)?|"
                               r"how (?:do|should|can) (?:i|we|you) cook (?:venison|deer meat|elk)(?: so it (?:isn'?t|is not|"
                               r"won'?t be) (?:tough|gamey|dry))?|"
                               r"how long can (?:i|you|we) leave (?:the |my |cooked )?(?:chili|soup|stew|leftovers|food|pizza|"
                               r"casserole|chicken|rice|meat) out|"
                               r"(?:can|should) (?:i|you|we) (?:re-?freeze|freeze again) (?:thawed |defrosted )?(?:meat|chicken|"
                               r"beef|pork|venison|turkey|fish)|"
                               r"how much (?:dry |uncooked )?rice (?:per|for each|a) (?:person|serving)|"
                               r"(?:why does )?my (?:sourdough )?starter (?:smells?|smell) (?:like|of) [^?]{3,30})"
                               r"\s*[?.!]*\s*$", re.I), True),
    ("making_food", re.compile(r"^\s*(?:hey mia,? )?(?:"
                               # canning's own questions (a preservation sweep, 2026-12-10)
                               r"how (?:do|can) (?:i|you|we) (?:know|tell) if (?:my |the |a |home[- ])?(?:canned (?:food|goods)|"
                               r"jars?|canning) (?:is|are|has|have|went|gone) (?:bad|spoiled|safe|off)|"
                               r"(?:is|are) (?:my |the |this |these )?(?:canned (?:food|goods)|jars?) (?:bad|spoiled|safe to "
                               r"eat)|what(?:'s| is) the head ?space (?:for|on|in) [^?]{2,30}|how much head ?space "
                               r"[^?]{0,40}|can (?:i|you|we) (?:can|do canning|preserve food) without a pressure canner|"
                               r"how long (?:does|will|can) honey (?:last|keep)|does honey (?:go bad|expire|spoil)|"
                               # the kitchen's basics (a sweep, 2026-12-03: these went to the model)
                               r"how (?:do|can|should) (?:i|we|you) (?:make|bake) (?:a |homemade |basic |simple )?(?:loaf of )?"
                               r"bread|how (?:do|can|should) (?:i|we|you) (?:cook|make) (?:white |brown )?rice|how long "
                               r"(?:does|do|will) (?:cooked |leftover )rice (?:last|keep)(?: in the (?:fridge|refrigerator))?|"
                               r"how (?:do|can|should) (?:i|we|you) make (?:bone )?broth|how long (?:do|should) (?:i|we|you) "
                               r"(?:bake|cook) chicken(?: (?:breasts?|thighs?|legs?|drumsticks?|wings?))?(?: (?:at|in the "
                               r"oven)[^?]{0,20})?|how long (?:to|does it take to) (?:bake|cook) chicken (?:breasts?|"
                               r"thighs?|legs?|drumsticks?|wings?)(?: (?:at|in the oven)[^?]{0,20})?|"
                               # yogurt's time (a sweep, 2026-12-02: it went to the model)
                               r"how long (?:does it take )?to make (?:homemade )?yogh?urt|how long does (?:homemade )?"
                               r"yogh?urt take(?: to make| to set)?|can (?:i|we|you) re-?use (?:my |the )?(?:canning )?lids|why (?:didn'?t|"
                               r"won'?t) (?:my |the |our )?(?:jars?|lids?) seal|(?:my |the |our )?(?:jars?|lids?) (?:didn'?t|"
                               r"won'?t|did not) seal(?:,? (?:what (?:do|should) (?:i|we) do|why))?|how long (?:do|should|"
                               r"must) (?:my |the )?(?:refrigerator |fridge |canned |fermented )?pickles (?:need to |have to )?"
                               r"(?:sit|wait|ferment|cure)(?: before (?:eating|opening))?|how (?:do|can|should) (?:i|we|you) "
                               r"(?:cure|make) (?:my own |homemade )?bacon|how (?:do|can|should) (?:i|we|you) smoke (?:a |my |"
                               r"the )?(?:fresh )?ham|what temp(?:erature)? (?:should|does|do) (?:a |my |the )?smoker (?:be|run)"
                               r"(?: at)?|how hot should (?:a |my |the )?smoker be|how (?:do|can|should) (?:i|we|you) "
                               r"(?:butcher|process|dress|slaughter) (?:a |my |the |our )?(?:chickens?|meat birds?|broilers?|"
                               r"meat chickens?)|how (?:do|can|should) (?:i|we|you) (?:dry[- ])?age (?:a )?beef|how (?:do|can|"
                               r"should) (?:i|we|you) (?:process|butcher|cut up|break down) (?:a |my |the )?(?:deer|venison)(?: at home)?|"
                               r"how (?:do|can|should) (?:i|we|you) make (?:my own |homemade )?(?:sausage|yog(?:h)?urt|"
                               r"butter|cheese|vinegar)|how much salt (?:do (?:i|you) (?:need|use) )?(?:for|in|per) (?:a pound "
                               r"of |pound of |\d+ (?:lb|pounds?) of )?sausage|how long (?:do|does|should|will) (?:i |we |you )?"
                               r"(?:it take to )?dehydrate (?:my |the |some )?(?:apples?|tomato(?:es)?|bananas?|peaches|pears|berries|strawberries|herbs?|onions?|peppers?|vegetables?|veggies|fruits?|mushrooms?|zucchini|carrots?|corn|potato(?:es)?)|how (?:do|can|should) (?:i|we|you) "
                               r"dehydrate (?:my |the |some )?(?:apples?|tomato(?:es)?|bananas?|peaches|pears|berries|strawberries|herbs?|onions?|peppers?|vegetables?|veggies|fruits?|mushrooms?|zucchini|carrots?|corn|potato(?:es)?))\s*[?.!]*\s*$",
                               re.I), True),
    # how to grow a crop and its troubles (core/crop_growing, a sweep 2026-12-02: each went to the model)
    # a tomato's water and feeding (a sweep, 2026-12-02: these went to the model)
    ("grow_rule", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:often|much) (?:should|do|does|must) (?:i|we|you) (?:water|"
                             r"fertili[sz]e|feed) (?:my |the |our )?tomato(?:es| plants)|how much water (?:do|does) (?:my |"
                             r"the )?tomato(?:es| plants) need|when (?:should|do) (?:i|we) (?:fertili[sz]e|feed|side[- ]?"
                             r"dress) (?:my |the |our )?tomato(?:es| plants)|what (?:fertili[sz]er|should (?:i|we) feed) "
                             r"(?:for )?(?:my |the )?tomato(?:es| plants))\s*[?.!]*\s*$", re.I), True),
    ("grow_rule", re.compile(r"^(?=[^?]*\b(?:potato(?:es)?|tomato(?:es)?|peppers?|chiles?|carrots?|onions?|strawberr\w*|"
                             r"blueberr\w*|raspberr\w*|blackberr\w*|asparagus|squash|zucchini|cucumbers?|pumpkins?|melons?|"
                             # more crops (a planting sweep, 2026-12-11)
                             r"watermelons?|cantaloupes?|lettuce|beans|corn|basil|herbs|kale|collards|broccoli|"
                             r"cauliflower|cabbages?|spinach|peas|beets|radish(?:es)?|sunflowers?|"
                             r"seedlings?|starts|together)\b)\s*(?:hey mia,? )?(?:how (?:do|can|should|would) "
                             r"(?:i|we|you) (?:grow|plant|raise|start) [^?]{3,40}?|what (?:ph|soil) (?:do|does|should) "
                             r"[^?]{3,30}?(?: need| want| like| grow in)?|how far apart (?:should|do) (?:i|we) plant "
                             r"[^?]{3,30}?|(?:when|how soon) (?:can|do|should) (?:i|we) (?:harvest|cut|pick) [^?]{3,30}?|why "
                             r"(?:are|is|do|does|won'?t|aren'?t|isn'?t) (?:my |the |our )?[^?]{3,50}?|what (?:can|should|"
                             r"grows?) (?:i |we )?(?:plant|grow|well)? ?together(?: with [^?]{3,30}?)?|what (?:shouldn'?t|"
                             r"should not|not to|can'?t) "
                             r"(?:i |we )?(?:plant|grow) (?:next to|near|with|beside) [^?]{3,30}?|(?:what|which) (?:are )?"
                             r"(?:plants (?:are )?)?(?:good|bad) "
                             r"companions? (?:for|of) [^?]{3,30}?|what (?:can|should) (?:i|we) plant (?:next to|near|beside|"
                             r"with) [^?]{3,30}?)\s*[?.!]*\s*$", re.I), True),
    # the garden's everyday questions with no crop named (a garden sweep, 2026-12-10: each went to the model)
    ("grow_rule", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:often|much) (?:should|do) (?:i|we) water (?:my|the|our) (?:vegetable )?"
                             r"garden|how (?:do|can) (?:i|we) (?:make|get) (?:my )?compost (?:faster|quicker|to (?:break down|"
                             r"finish) faster)|can (?:i|we) (?:plant|grow) (?:potatoes|sweet potatoes|garlic) (?:from|bought "
                             r"(?:at|from)) (?:the )?(?:grocery store|store|supermarket)|how (?:do|should) (?:i|we) (?:start|"
                             r"build|make|set up) (?:a |my )?raised (?:garden )?beds?|what (?:vegetables |veggies |plants )?"
                             r"(?:grows?|can (?:i|we) grow|will grow) (?:well )?in (?:the )?shade)\s*[?.!]*\s*$", re.I), True),
    # the house's everyday fixes (core/house_fixes, a sweep 2026-12-02: each went to the model); the table decides
    # the house's own word said, so "my rate is ..." or "my goal is ..." is never this route's (the suite, 2026-12-02)
    # cleaning and household chemicals (a cleaning sweep, 2026-12-10: each went to the model), only these shapes
    ("house_fix", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             r"(?:can|should) (?:i|you|we) mix bleach (?:and|with) \w+(?: \w+)?|"
                             r"(?:is it (?:safe|ok|okay) to|what happens if (?:i|you)) mix bleach (?:and|with) \w+(?: \w+)?|"
                             r"how (?:do|can|should) (?:i|we|you) (?:get|remove|clean) (?:the )?rust (?:off|from) (?:my |the |"
                             r"old )?(?:tools?|wrench\w*|pliers|axe|blades?|shovel|chisels?|files?|vise)|"
                             r"how (?:do|should|can) (?:i|we|you) (?:clean|season|re-?season|wash|take care of) (?:a |my |the )?"
                             r"cast ?iron(?: skillet| pan)?|"
                             r"how (?:do|can) (?:i|we) (?:get rid of|kill|stop) (?:the )?(?:fruit flies|gnats)(?: in (?:the|my) "
                             r"(?:kitchen|house))?|"
                             r"how (?:do|can) (?:i|we) (?:get|clean) (?:a |the |this )?stains? (?:out of|off|from) (?:the |my )?"
                             r"(?:carpet|rug|couch)|"
                             r"how (?:do|should|can) (?:i|we) clean (?:my |the |a )?(?:washing machine|washer)|"
                             r"how (?:do|should|can) (?:i|we) sharpen (?:my |the )?(?:kitchen )?knives|"
                             r"how (?:do|should|can) (?:i|we) (?:descale|decalcify|clean) (?:my |the |a )?(?:coffee (?:maker|"
                             r"pot|machine)|keurig|kettle)|"
                             r"how (?:do|can) (?:i|we) get (?:rid of )?(?:the |a )?skunk (?:smell|odou?r|stink) (?:off|out of|"
                             r"on|from) (?:my |the )?\w+|"
                             r"how (?:do|can) (?:i|we) (?:clean|get rid of|remove|get) (?:the )?hard water (?:stains?|spots?|"
                             r"build ?up)(?: (?:off|on|from|in) (?:the |my )?\w+(?: \w+)?)?|"
                             r"how (?:do|can) (?:i|we) get (?:the )?(?:grease|oil|tar) off (?:my |your )?hands|"
                             r"how (?:do|can) (?:i|we) (?:get|remove) (?:the )?(?:pine |tree )?sap (?:off|from) (?:my |the )?"
                             r"\w+(?: \w+)?|"
                             r"how (?:do|can) (?:i|we) (?:keep|get) (?:the )?spiders (?:out of|out from) (?:the|my) house|"
                             r"how (?:do|can) (?:i|we) get rid of (?:the |a )?musty smell in (?:the|my) (?:basement|crawl ?space)|"
                             r"how (?:do|can) (?:i|we) (?:get|remove|clean) (?:the )?mold (?:off|from) (?:the |my )?(?:bathroom )?"
                             r"(?:ceiling|walls?|shower|grout|window sills?))\s*[?.!]*\s*$", re.I), True),
    ("house_fix", re.compile(r"^(?=[^?]*\b(?:toilets?|drains?|sinks?|bath ?tubs?|tubs?|showers?|faucets?|breakers?|gfci|gfi|outlets?|"
                             r"drywall|sheetrock|doors?|hinges?|water heater|pilot|furnace|heat|roofs?|windows?|mo(?:ld|uld)|"
                             r"mice|mouse|rats?|rodents?|ants?|dryer|disposal|disposer|switch(?:es)?|receptacles?|"
                             # a home-repair sweep, 2026-12-10
                             r"walls?|studs?|radiators?|well pump)\b)"
                             r"\s*(?:hey mia,? )?(?:what size breaker (?:for|do (?:i|we) need for) (?:a |an |my |the )?"
                             r"(?:electric )?dryer|(?:how (?:do|can|should) (?:i|we|you) (?:fix|unclog|unstick|stop|reset|"
                             r"replace|wire|install|swap|change|"
                             r"patch|repair|relight|light|clean|get rid of|keep|deal with|(?:re)?caulk|find|bleed)|"
                             r"what(?:'s| is) (?:that|the) (?:clicking|ticking|knocking|banging|popping)|why (?:is|does|won'?t|are|do|"
                             r"isn'?t|doesn'?t) (?:my |the |our )?|what (?:do|should|can) (?:i|we) do (?:about|if|when|with) "
                             r"(?:my |the |our |a )?|my |the |our )[^?]{2,60}?)\s*[?.!]*\s*$", re.I), True),
    # the animals' care and first steps (core/animal_care, a sweep 2026-12-02: each went to the model); the table
    # decides, so a route here only needs an animal and a care question's shape
    # a homestead dog (core/animal_care; a whole-turn sweep, 2026-12-03: it went to the model)
    ("animal_care", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is| are) (?:the |a )?(?:best|good|right) (?:(?:livestock )?"
                               r"guardian |farm |herding )?(?:dogs?|dog "
                               r"breeds?|breeds? of dogs?)(?: (?:for|on) (?:a |my |our |the )?(?:homestead|farm|livestock|"
                               r"guarding \w+|protecting \w+|chickens|goats|sheep))?|(?:which|what) dog (?:should|is best"
                               r"(?: to)?) (?:i|we)? ?(?:get|guard|protect)\w*(?: (?:for |on )?(?:a |my |our |the )?"
                               r"(?:homestead|farm|livestock|chickens|goats|sheep))?|(?:do|should) (?:i|we) (?:need|get) a "
                               r"livestock guardian (?:dog)?)\s*[?.!]*\s*$", re.I), True),
    # rotating his pasture (a whole-turn sweep, 2026-12-03: it went to the model)
    ("animal_care", re.compile(r"^\s*(?:hey mia,? )?(?:(?:when|how often) (?:do|should) (?:i|we) (?:need to )?(?:rotate|move) "
                               r"(?:my |the |our )?(?:pastures?|paddocks?|animals|goats|sheep|cows|cattle|herd|flock)(?: "
                               r"(?:to (?:a )?(?:new|fresh|the next) (?:pasture|paddock|grass)|on))?|how long (?:should|does|"
                               r"do) (?:a |my |the |our )?(?:pastures?|paddocks?) (?:rest|need to rest|recover)|how (?:do|"
                               r"should) (?:i|we) rotate (?:my |the |our )?(?:pastures?|paddocks?|grazing))\s*[?.!]*\s*$",
                               re.I), True),
    ("animal_care", re.compile(r"^\s*(?:hey mia,? )?(?:(?:why (?:is|are|does|do|did|has|have|won'?t) |my |our |the |what (?:do|"
                               r"should|can) (?:i|we) do (?:if|when|for|about) (?:my |a |an |the )?)?(?:my |the |our |a |an |baby |\d+ )?(?:chickens?|hens?|roosters?|birds?|ducks?|goats?|baby goats?|goat kids?|kid goats?|bucks?|sheep|lambs?|ewes?|cows?|cattle|calf|calves|heifers?|steers?|pigs?|hogs?|piglets?|sows?|rabbits?|bunn(?:y|ies)|horses?|ponies|pony|dogs?|animals?|livestock|flock)[^?]{0,40}?"
                               r"(?:sneez\w*|cough\w*|wheez\w*|bloat\w*|egg[- ]?bound|losing (?:its |their |her |his )?"
                               r"feathers|not eating|won'?t eat|stopped eating|off (?:its |her |his |their )?feed|lethargic|"
                               r"sick|won'?t get up|has (?:a )?(?:snot|diarrh\w*|head tilt))(?:,? what (?:do|should|can) "
                               r"(?:i|we) do)?|what(?:'s| is) (?:a |an |the )?(?:normal|healthy) (?:body )?temp(?:erature)? "
                               r"(?:for|of) (?:a |an )?(?:my |the |our |a |an |baby |\d+ )?(?:chickens?|hens?|roosters?|birds?|ducks?|goats?|baby goats?|goat kids?|kid goats?|bucks?|sheep|lambs?|ewes?|cows?|cattle|calf|calves|heifers?|steers?|pigs?|hogs?|piglets?|sows?|rabbits?|bunn(?:y|ies)|horses?|ponies|pony|dogs?|animals?|livestock|flock)|what(?:'s| is) (?:a |an )?(?:my |the |our |a |an |baby |\d+ )?(?:chickens?|hens?|roosters?|birds?|ducks?|goats?|baby goats?|goat kids?|kid goats?|bucks?|sheep|lambs?|ewes?|cows?|cattle|calf|calves|heifers?|steers?|pigs?|hogs?|piglets?|sows?|rabbits?|bunn(?:y|ies)|horses?|ponies|pony|dogs?|animals?|livestock|flock)(?:'s|s'?) "
                               r"normal (?:body )?temp(?:erature)?|how (?:do|should|can|often) (?:i|we|do (?:i|we)) trim "
                               r"(?:my |the |our )?(?:goats?'?s?|sheep'?s?) ?(?:hoo(?:f|ves)|feet)|how often (?:do|should) "
                               r"(?:goats?|sheep) (?:need|get|have) (?:their )?hoo(?:f|ves) trimmed|what vaccines? (?:do|does|"
                               r"should) (?:my |the |our )?(?:goats?|goat kids|sheep) (?:need|get|have)|how (?:do|can) (?:i|you|we) "
                               r"tell (?:if|when) (?:a |my |the |our )?(?:cow|heifer|goat|doe) is (?:in heat|pregnant)|how "
                               r"(?:do|should|can) (?:i|we) bottle[- ]?(?:feed|raise) (?:a |my |the |our )?(?:baby goats?|goat "
                               r"kids?|kids?|lambs?)|how much milk (?:does|do|should) (?:a |my |the )?(?:baby goats?|goat kids?|"
                               r"bottle kids?|kids?|lambs?) (?:need|get|drink)(?: (?:a|per) day)?|how (?:do|can) (?:i|we) "
                               r"(?:keep|get rid of|control) (?:the )?flies (?:off|away from|in|out of) (?:my |the |our )?"
                               r"(?:animals?|goats?|cows?|cattle|horses?|chickens?|barn|coop|livestock|pigs?)|what (?:kills?|"
                               r"is killing|ate|got|took) (?:my )?(?:chickens?|hens?|ducks?)(?: at night| in the night)?|how "
                               r"(?:high|tall) (?:should|does|do) (?:a |my |the )?goat fence(?:s)? (?:be|need to be)|can "
                               r"(?:chickens?|hens?) and ducks? (?:live|be kept|stay|share a coop) together|can ducks? and "
                               r"(?:chickens?|hens?) (?:live|be kept|stay|share a coop) together|what (?:can'?t|shouldn'?t) "
                               r"(?:chickens?|hens?) eat|what (?:plants?|trees?|weeds?) (?:are|is) (?:poisonous|toxic|bad) "
                               r"(?:to|for) (?:goats?|sheep)|how (?:do|can) (?:i|you|we) tell (?:if|when) (?:my |a |the |our )?"
                               r"(?:rabbit|bunny|chicken|hen|goat|pig|sheep|cow|duck) is sick)\s*[?.!]*\s*$", re.I), True),
    # what an enterprise makes, and the best bets (core/enterprise_sums, a sweep 2026-12-02: each went to the model)
    ("enterprise_sums", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:money )?(?:can|could|would|will|do) (?:i|we|you|people|"
                                   r"farmers) (?:make|earn|net|clear) (?:a year |per year |per acre |an acre )?(?:from|with|on|"
                                   r"selling|raising|growing|cutting|keeping|making) (?:a |an |my |some )?(?:\d{1,4} )?[a-z' -]{3,40}?"
                                   r"(?: (?:a|per) (?:year|acre|hive|bird|pig|cow|bed))?|how much (?:does|do|is) (?:a |an )?"
                                   r"(?:bale of |ton of )?hay (?:sell for|go for|cost|worth)|how much hay (?:can|do|will) (?:i|"
                                   r"we|you) (?:get|make|cut) (?:from|off|per|on) (?:an?|one|each|the) acre|how much (?:is|are) "
                                   r"(?:an acre of |my )?(?:standing )?timber worth|how much (?:do|does) (?:a )?(?:cutting boards?|"
                                   r"charcuterie boards?|woodworking (?:items|projects|goods)|wood (?:crafts|items|goods)) sell "
                                   r"for|"
                                   # egg profit a dozen and the eggs that pay the feed (a sweep, 2026-12-03)
                                   r"how much (?:profit|money) (?:is there |do (?:i|you|we) make )?(?:on|per|from|in) (?:(?:a|each|"
                                   r"one) )?dozen eggs?|how many (?:eggs|dozens?(?: of eggs)?) (?:do (?:i|we) (?:need|have) "
                                   r"to|to) sell to pay for (?:the |their |my )?(?:chicken )?feed|"
                                   # a custom board's charge (a whole-turn sweep, 2026-12-03: it went to the model)
                                   r"how much (?:should|can|could|do) (?:i|we) charge for (?:a |an |one |my )?(?:custom |"
                                   r"handmade |end[- ]grain )?(?:cutting|charcuterie|serving) boards?)\s*[?.!]*\s*$", re.I), True),
    ("best_bets", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             # a side hustle (a whole-turn sweep, 2026-12-03: it went to the model)
                             r"what(?:'s| is| are) (?:a |some )?(?:good |the best )?side (?:hustles?|businesses|gigs?|"
                             r"income ideas?)(?: (?:on|for|from) (?:a|my|our|the) (?:homestead|farm|small farm|land))?|"
                             # a whole-turn sweep, 2026-12-03: "what's the best cash crop for an acre?" went to the model
                             r"what(?:'s| is| are) (?:the |a )?(?:best|most profitable|top) (?:cash |money )?crops? (?:for|"
                             r"on|to grow on) (?:an?|one|\d+|a few|a small|my|our) (?:acres?|farm|homestead|place|land)|"
                             r"what(?:'s| is| are) (?:the |a )?(?:best|good|top) cash crops?(?: to grow)?|"
                             # a sweep, 2026-12-02 (the second): these went to the model
                             r"how (?:can|could|do|should) (?:i|we) make (?:some |extra )?money (?:from|at) home|what "
                             r"(?:can|could|should) (?:i|we) make (?:and|to) sell from home|what(?:'s| is| are) (?:the )?(?:most profitable|best paying|best money) "
                             r"(?:small )?(?:farm |homestead )?(?:crops?|animals?|livestock|things to grow|things to raise)"
                             r"(?: to (?:grow|raise|sell))?(?: on (?:a )?(?:small (?:farm|place|acreage)|homestead|a few "
                             r"acres))?|"
                             # a sweep, 2026-12-02: these went to the model
                             r"what(?:'s| is) the most profitable (?:thing|crop|animal) (?:to (?:grow|raise)|I can (?:grow|"
                             r"raise))(?: on (?:an|one|a|a few|\d+) acres?| on a small (?:farm|place))?|"
                             r"how (?:do|can|could|should) (?:i|we|you|people) (?:make|earn) (?:money|a living|an income|"
                             r"extra money|some money|side income) (?:on|from|with|off) (?:a|an|my|our|the) (?:small )?"
                             r"(?:homestead|farm|hobby farm|land|acreage|property|few acres)|what(?:'s| is| are) the "
                             r"best ways? to make money (?:on|from|with|off) (?:a|an|my|our|the) (?:small )?(?:homestead|"
                             r"farm|hobby farm|land|acreage|property|few acres)|what (?:sells|sell) (?:best|the most|well) "
                             r"at (?:a |the )?(?:farmers?'?s?'? markets?|farm stands?|markets?)|what(?:'s| is| are) the "
                             r"best (?:things?|products?|items?) to sell at (?:a |the )?(?:farmers?'?s?'? markets?|farm "
                             r"stands?|markets?))"
                             r"\s*[?.!]*\s*$", re.I), True),
    # the land's rules of thumb (core/land_rules, a sweep 2026-12-02: each went to the model)
    ("land_rule", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:wood |fire ?place |stove )?ash(?:es)? (?:can|should|do) (?:i|we) "
                             r"(?:put|use|spread|add) (?:on|in|to) (?:my |the |our )?(?:garden|beds?|soil|lawn)|(?:can|should) "
                             r"(?:i|we) (?:put|use|spread) (?:wood |fire ?place |stove )?ash(?:es)? (?:on|in) (?:my |the |our )?"
                             r"(?:garden|beds?|soil|lawn|compost)|how (?:do|can|should) (?:i|we) test (?:my |the |our )?"
                             r"(?:garden(?:'s)? )?soil(?:'s)?(?: ph)?|how much lime (?:do|should|does) (?:i|we|my garden|the "
                             r"garden) (?:need|put down|add|use) (?:for|on) (?:my |the |our )?(?:garden|lawn|pasture|soil|beds)|"
                             r"what(?:'s| is| are) (?:the |a )?(?:best|good) (?:winter |fall )?cover ?crops?(?: for (?:winter|"
                             r"fall|my garden|the garden))?|when (?:should|do) (?:i|we) (?:plant|sow) (?:a |my |the )?(?:winter )?"
                             r"cover ?crops?|how far apart (?:should|do) (?:i|we) (?:plant )?(?:apple|pear|peach|plum|"
                             r"cherry|apricot|fig|fruit) trees(?: be)?|how far apart (?:should|do) (?:apple|pear|peach|plum|"
                             r"cherry|apricot|fig|fruit) trees (?:be|go)(?: planted)?|how (?:do|can|should) (?:i|we) graft (?:a |an |my )?(?:apple |"
                             r"pear |fruit )?trees?|how (?:do|can|should) (?:i|we) (?:make|dig|build) (?:a )?swales?|how deep "
                             r"should (?:a|my|the|our) (?:fish |farm )?pond be(?: for fish)?|how many (?:fish|bass|bluegill|"
                             r"catfish) (?:can|should) (?:i|we) (?:put|stock) in (?:my|a|the|our) (?:new |farm |fish |stock )?pond|how (?:big|"
                             r"large) should (?:a|my|the|our) greenhouse be|what size greenhouse (?:do|should) (?:i|we) "
                             r"(?:get|build|need)|"
                             # keeping the harvest (a sweep, 2026-12-02)
                             r"(?:what(?:'s| is) the best way to|how (?:do|should|can) (?:i|we)|where (?:do|should) "
                             r"(?:i|we)) (?:store|keep) (?:my |the |our )?(?:sweet potato(?:es)?|potato(?:es)?|winter "
                             r"squash|butternut(?: squash)?|acorn squash|squash|pumpkins|carrots|beets|parsnips|turnips|"
                             r"root vegetables|apples)(?: for (?:the )?winter| over (?:the )?winter| long term)?)"
                             r"\s*[?.!]*\s*$", re.I), True),
    # troubleshooting and hard times (core/fix_rules, a sweep 2026-12-02: each went to the model)
    # a backup plan for the well and water in an outage (core/fix_rules; a whole-turn sweep, 2026-12-03); the well
    # down now is core/home_trouble's, before this
    # minor first aid (a first-aid sweep, 2026-12-10): each its question's own shape; the safety floor runs first
    ("fix_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                            # a second sweep of everyday emergencies, 2026-12-10
                            r"i (?:just )?stepped on a (?:rusty )?nail|i think (?:i broke )?my (?:finger|thumb|toe) is "
                            r"(?:broken|fractured)(?: and it'?s (?:purple|swollen|blue))?|i think i broke my (?:finger|thumb|"
                            r"toe)|"
                            r"how (?:do|can|should) (?:i|we|you) (?:get|take|pull|remove) (?:a |the |this )?(?:splinter|tick)"
                            r"(?: out| off)?[^?]{0,20}|"
                            r"what (?:do|should|can) (?:i|we|you) do (?:for|about|if i get|if i have) (?:a |an )?(?:bee|wasp|"
                            r"hornet|yellow ?jacket) sting|how (?:do|should|can) (?:i|we|you) treat (?:a |an )?(?:bee|wasp|"
                            r"hornet|yellow ?jacket) sting|"
                            r"how (?:do|should|can) (?:i|we|you) clean (?:a |the |my )?(?:cut|scrape|wound|graze)|"
                            r"(?:when|how do i know if) (?:does |do )?(?:a |my |the )?cut (?:need|needs) stitches|"
                            r"how (?:do|should|can) (?:i|we|you) (?:treat|get rid of) (?:a |the )?poison (?:ivy|oak|sumac)(?: rash)?|"
                            r"how (?:do|should|can) (?:i|we|you) treat (?:a |my )?(?:sprained|twisted|rolled) (?:ankle|wrist|knee)|"
                            r"how (?:do|can|should) (?:i|we|you) stop (?:a )?nose ?bleed|"
                            r"what (?:do|should|can) (?:i|we|you) do (?:for|about|with) (?:a )?blister|how (?:do|should|can) "
                            r"(?:i|we|you) treat (?:a )?blister|"
                            r"how (?:do|should|can) (?:i|we|you) treat (?:a |my )?sun ?burn|"
                            r"how (?:do|can) (?:i|we|you) (?:tell|know) if (?:a |my |the )?(?:cut|wound|scrape) is infected|"
                            r"what (?:do|should|can) (?:i|we|you) do if (?:i|you|we) (?:get|have) a fish ?hook (?:in|stuck in) "
                            r"(?:my |your |the )?(?:finger|hand|skin)|how (?:do|can) (?:i|you|we) (?:get|take) a fish ?hook out"
                            r"[^?]{0,20}|"
                            r"how (?:do|should|can) (?:i|we|you) treat (?:a |my )?(?:smashed|crushed|jammed|slammed) (?:finger|"
                            r"thumb|toe)|"
                            r"what (?:do|should|can) (?:i|we|you) do (?:for|about) (?:a )?(?:pulled|strained) (?:muscle|back)"
                            r"(?: in my back)?|"
                            r"how (?:do|should|can) (?:i|we|you) (?:treat|heal|fix) (?:chapped|cracked|dry) hands[^?]{0,40}|"
                            r"how long (?:should|do) (?:i|we|you) ice (?:an |the |my |a )?(?:injury|sprain|ankle|knee|back)|"
                            r"what (?:do|should) (?:i|we) do (?:for|about) (?:a )?tetanus(?: shot)?[^?]{0,40}|do (?:i|we) need a "
                            r"tetanus shot[^?]{0,40})\s*[?.!]*\s*$", re.I), True),
    ("fix_rule", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:my|our|the|a) (?:backup|back-?up) (?:plan )?(?:if|for when|"
                            r"for) (?:my |the |our )?well ?pump (?:dies|fails|goes out|stops working|quits)|what (?:do|should|"
                            r"can) (?:i|we) do (?:if|when) (?:my |the |our )?well ?pump (?:dies|fails|goes out|stops working|"
                            r"quits|isn'?t working|won'?t (?:run|start|come on|kick on))|(?:my |the |our )?well ?pump "
                            r"(?:died|stopped working|quit|isn'?t working|won'?t (?:run|start|come on|kick on))|(?:there(?:'s| "
                            r"is) |we have |i have |got )?no water (?:from|at|in) (?:the |my |our )?(?:well|tap|faucets?|"
                            r"house|kitchen sink)|how (?:do|can|will) (?:i|we) (?:get|have) water (?:if|when) the (?:power|"
                            r"electricity) (?:is |goes )?(?:out|down|off)|"
                            # a whole-turn sweep, 2026-12-03: it went to the model
                            r"how (?:do|can|will|would) (?:i|we) (?:heat|warm) (?:my |the |our )?(?:house|home|place)"
                            r"(?: up)? (?:without|with no) (?:power|electricity)|how (?:do|can) (?:i|we) (?:stay|keep) "
                            r"warm (?:without|with no) (?:power|electricity)|how (?:do|can) (?:i|we) (?:stay|keep) warm "
                            r"(?:if|when|in) (?:the|a) (?:power (?:goes |is )?out|power outage|blackout))\s*[?.!]*\s*$",
                            re.I), True),
    # the power out: a generator's place and hookup, pipes, a phone, cooking (a survival sweep, 2026-12-10), only
    # when core/fix_rules has the answer
    # a hot battery, solar not charging, an electric fence, a septic backing up (a sweep of homestead trouble,
    # 2026-12-10), only when core/fix_rules has the checks
    ("fix_rule", re.compile(r"^\s*(?:hey mia,? )?(?:why (?:is|are|does|do|won'?t|isn'?t|aren'?t) )?(?:my |the |our )?(?:"
                            r"batter(?:y|ies)|battery bank|solar(?: panels?)?|panels|charge controller|electric fence|fence "
                            r"charger|fence energi[sz]er|septic(?: tank| system)?|toilets?|drains?)\b[^?]{0,80}\s*[?.!]*\s*$",
                            re.I), True),
    # well water that smells of rotten eggs or turns cloudy after rain (a sweep of homestead trouble, 2026-12-10)
    ("fix_rule", re.compile(r"^\s*(?:hey mia,? )?(?:why (?:does|is|did) )?(?:my |the |our )?(?:well |tap |hot |drinking )?"
                            r"water\b[^?]{0,60}\b(?:smells?|stinks?|reeks?|tastes?|smelling|cloudy|muddy|murky|brown|dirty|"
                            r"silty)\b[^?]{0,80}\s*[?.!]*\s*$", re.I), True),
    ("fix_rule", re.compile(r"^\s*(?:hey mia,? )?(?:(?:the |our )?power(?:'s| is| went) out,? )?(?:how (?:do|can|should|would) "
                            r"(?:i|we)|can (?:i|we)|is it (?:ok|okay|safe|alright) to|should (?:i|we))\b[^?]{0,120}\b(?:"
                            r"generators?|pipes?|phones?|cook\w*|charg\w*)\b[^?]{0,80}\s*[?.!]*\s*$", re.I), True),
    ("fix_rule", re.compile(r"^\s*(?:hey mia,? )?(?:(?:(?:what (?:do|should|can) (?:i|we) do |what(?:'s| is) wrong )?(?:if |when |"
                            r"with )?(?:why )?(?:(?:won'?t|doesn'?t|isn'?t|is|does|will) )?)?(?:my |the |our )?(?:[a-z ]{0,15}?)"
                            r"(?:generator|chain ?saw|mower|lawn ?mower|weed ?eater|string trimmer|tiller|leaf blower|small "
                            r"engine|log splitter|pressure washer|snow ?blower|four[- ]wheeler|atv)(?: is| keeps)? "
                            r"(?:won'?t|will not|doesn'?t|not) (?:start|run|turn over|fire|stay running|idle)(?:,? what "
                            r"(?:do|should|can) (?:i|we) do)?|why (?:won'?t|doesn'?t|isn'?t) (?:my |the |our )?(?:[a-z ]{0,15}?)"
                            r"(?:generator|chain ?saw|mower|lawn ?mower|tiller|small engine|snow ?blower|weed ?eater|"
                            r"pressure washer|log splitter)(?: start| run|ing| starting| running)?|why (?:is|does) (?:my |the |"
                            # a wood stove's or fireplace's, never a kitchen range's or smoke from a chimney's top (the review)
                            r"our )?(?:wood ?stove|wood ?burner|fireplace) (?:smoking|smoke|back ?drafting|puffing)(?: into "
                            r"the (?:house|room|cabin))?|(?:my |the |our )?(?:wood ?stove|fireplace) (?:is |keeps )?(?:smoking|"
                            r"back ?drafting)(?: into the (?:house|room|cabin))?(?:,? what (?:do|should|can) (?:i|we) do)?|"
                            r"how (?:do|can|should) (?:i|we) (?:keep|stay) (?:my |the |our )?(?:house |home |family |cabin )?"
                            r"warm (?:without (?:power|electricity|heat)|(?:if|when) the power (?:goes|is) out|in a power "
                            r"outage)|how long (?:should|do|does|must) (?:i|you|we) (?:need to )?boil (?:the )?water(?: to "
                            r"(?:make it safe|purify it|drink it|kill (?:germs|bacteria)))?(?: for)?|how long (?:does|will|can) "
                            r"(?:stored|bottled|emergency|tap) water (?:last|keep|be good)|how long can (?:i|you|we) (?:store|"
                            r"keep) water|does (?:stored |bottled )?water (?:go bad|expire)|what (?:should|goes|do (?:i|we) "
                            r"need) (?:be )?in (?:a|my|the|our) (?:first ?aid|first-aid|medical) kit)\s*[?.!]*\s*$", re.I),
     True),
    # money's rules of thumb (core/money_rules, a sweep 2026-12-02: each went to the model)
    # a household's money, a second round (a money sweep, 2026-12-11: 26 of 40 went to the model); money_rules decides
    ("money_rule", re.compile(r"^\s*(?:hey mia,? )?(?:"
                              r"do (?:i|we) (?:need|have) to (?:file|pay) taxes (?:on|for) (?:my |our )?side (?:business|hustle|income|job)"
                              r"|how do quarterly (?:estimated )?taxes work|when are quarterly (?:estimated )?taxes due"
                              r"|how (?:do|can|should) (?:i|we|you) pay (?:off )?(?:my )?debts? (?:off )?(?:faster|quicker)|how (?:do|can|should) (?:i|we|you) get out of debt"
                              r"|what(?:'s| is) the (?:debt )?(?:snowball|avalanche)(?: method)?"
                              r"|how (?:do|can|should) (?:i|we|you) (?:check|get|see) (?:my )?(?:free )?credit reports?"
                              r"|how (?:do|can|should) (?:i|we|you) (?:freeze|lock) (?:my )?credit"
                              r"|what(?:'s| is) compound interest|how does compound interest work"
                              r"|how does a roth(?: ira)? work|what(?:'s| is) a roth ira"
                              r"|what(?:'s| is) the difference between a roth and (?:a )?traditional(?: ira)?|(?:should i (?:get|do) )?(?:a )?roth or (?:a )?traditional(?: ira)?"
                              r"|what(?:'s| is| are) (?:an )?index funds?"
                              r"|how (?:do|can|should) (?:i|we|you) (?:start|begin) investing"
                              r"|what can (?:i|we) (?:deduct|write off) (?:for|on) (?:my |our )?(?:business|taxes|side business)"
                              r"|what(?:'s| is) a sinking fund"
                              r"|how (?:do|can|should) (?:i|we|you) save (?:money )?on groceries"
                              r"|how (?:do|can|should) (?:i|we|you) save money (?:on|running) (?:a |my |the )?homestead"
                              r"|should (?:i|we) buy or lease (?:a |my )?(?:truck|car|tractor)"
                              r"|what(?:'s| is) escrow(?: on a mortgage)?"
                              r"|should (?:i|we) refinance (?:my |our )?(?:mortgage|house|home)"
                              r"|how does home ?owners? insurance work|what does home ?owners? insurance cover"
                              r"|do (?:i|we) need (?:an )?umbrella (?:policy|insurance)|what(?:'s| is) (?:an )?umbrella policy"
                              r"|what(?:'s| is) a deductible"
                              r"|how (?:do|can|should) (?:i|we|you) (?:spot|tell if something is|avoid) (?:a )?scams?"
                              r"|what (?:do|should) (?:i|we) do if (?:my|our) identity (?:is|was|gets) stolen"
                              r"|how (?:do|can|should) (?:i|we|you) (?:make|write) (?:a |my )?will"
                              r"|what(?:'s| is) a (?:living|revocable) trust"
                              r"|how (?:do|can|should) (?:i|we|you) get (?:a |an )?(?:farm|agricultural|ag) (?:tax )?exemption"
                              r")\s*[?.!]*\s*$", re.I), True),
    ("money_rule", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:much|big|many months)(?: of expenses)? (?:should|do) (?:i|we) "
                              r"(?:have|keep|save|need|put)(?: aside| away)? (?:in|for|as) (?:an? |my |our )?(?:(?:emergency|"
                              r"rainy day) (?:fund|savings)|emergencies)|how big (?:should|does) (?:an?|my|our) emergency fund (?:be|need to be)|"
                              # a whole-turn sweep, 2026-12-03: it went to the model
                              r"how much (?:do|should) (?:i|we) (?:need to )?(?:save|have|keep) (?:for|in) (?:an? |my |our )?"
                              r"(?:emergency|rainy day) fund|"
                              r"what(?:'s| is) (?:the )?50 ?/? ?30 ?/? ?20(?: rule| budget)?|(?:explain )?the 50 ?/? ?30 ?/? ?20 "
                              r"(?:rule|budget)|how much (?:should|do) (?:i|we) (?:set aside|save|put away|hold back) for "
                              r"(?:taxes|tax)(?: on [^?]{3,40}?)?|(?:do|will) (?:i|we) (?:need to |have to )?pay (?:taxes|tax) "
                              r"on (?:my |our )?[^?]{3,40}?|how much tax (?:do|will|would) (?:i|we) (?:owe|pay) on [^?]{3,40}?|"
                              r"what(?:'s| is) (?:a |the )?cottage food(?: law| laws| rules)?|"
                              # a whole-turn sweep, 2026-12-03: raw milk, a farmers market and a market garden
                              r"(?:can|may) (?:i|we) (?:legally )?sell raw milk(?: (?:to|from|at) [a-z ]{2,30}?)?|how (?:do|can|should) (?:i|we) (?:start )?"
                              r"(?:sell(?:ing)?|get into selling) at (?:a |the )?farmers'? market|how much (?:is|does|do) "
                              r"(?:a |the )?farmers'? market (?:booth|stall|space)(?: cost)?|how much (?:is|does|do) "
                              r"(?:a |the )?(?:booth|stall) (?:at|in) (?:a |the )?farmers'? market(?: cost)?|how (?:do|can|"
                              r"should) (?:i|we) start (?:a |my |our )?market garden|"
                              # personal money's rules of thumb (a sweep, 2026-12-03: these went to the model)
                              r"how much (?:should|do) (?:i|we) (?:save|have saved|be saving) for retirement|how much "
                              r"should (?:i|we) (?:have|put|contribute) in(?:to)? (?:my |a |our )?(?:401 ?\(?k\)?|ira|roth "
                              r"ira)|"
                              r"(?:should (?:i|we) )?pay off (?:my |our )?debts? (?:or|before) (?:save|saving|invest\w*)|"
                              r"(?:should (?:i|we) )?(?:save|invest) (?:or|before) pay(?:ing)? off (?:my |our )?debts?|"
                              r"how (?:do|can|should) (?:i|we) (?:build|raise|improve|boost|fix|establish) (?:my |our )?"
                              r"credit(?: score)?|what(?:'s| is) a (?:good|bad|decent|average) credit score|how much "
                              r"(?:house|home) can (?:i|we) afford|how much (?:should|can) (?:i|we) (?:spend|pay) (?:on|for) "
                              r"rent|how (?:do|can|should) (?:i|we) (?:make|start|set up|create) a budget|how much "
                              r"(?:should|do) (?:i|we) (?:spend|budget) (?:on|for) groceries|how much (?:should|do) (?:i|we|"
                              r"you) tip(?: at a restaurant| a waiter| for (?:delivery|a haircut))?|how much (?:does|do) "
                              r"(?:an|a) llc cost(?: to (?:start|form|set up))?|(?:do|would) (?:i|we) need "
                              r"(?:a |an )?(?:business |food |vendor |sales |farm )?(?:license|licence|permit) to sell [^?]{3,40}?|"
                              # starting a side business and keeping its books (a sweep, 2026-12-02)
                              r"how (?:do|can|should) (?:i|we) (?:start|set up|begin|launch) (?:a |my |our )?(?:side "
                              r"business|side hustle|small business|business(?: on the side| from home)?)|how (?:do|"
                              r"should|can) (?:i|we) (?:track|keep track of|record|log|organi[sz]e) (?:my |our |the )?"
                              r"business (?:expenses|spending|costs|receipts|books|money)|can (?:i|we) (?:legally )?sell "
                              r"[^?]{3,40}? (?:from (?:my |our )?(?:home|house|kitchen|farm)|without a (?:license|licence|"
                              r"permit))|is it legal to sell [^?]{3,40}?|"
                              # US quarterly taxes and self-employment tax (a sweep, 2026-12-02)
                              r"when (?:are|is) (?:my |the )?(?:quarterly|estimated) (?:taxes|tax payments?|tax) due|"
                              r"when (?:do|should) (?:i|we) pay (?:quarterly|estimated) taxes|how much is (?:the )?"
                              r"self[- ]employment tax|what(?:'s| is) (?:the )?self[- ]employment tax(?: rate)?)"
                              r"\s*[?.!]*\s*$", re.I), True),
    # everyday cooking times (core/kitchen_sums.cook_time; a sweep, 2026-12-02: each went to the model)
    ("cook_time", re.compile(r"^\s*(?:hey mia,? )?(?:how long (?:do|should|does it take to|to) (?:i |you |we )?(?:hard |soft "
                             r"|)?boil (?:an |a |my )?eggs?(?: for (?:hard|soft|medium)[- ]?boiled| hard| soft)?|how long "
                             r"(?:do|should|does it take to|to) (?:i |you |we )?(?:cook|roast|bake) (?:a|an|my|the) (?:\d+(?:"
                             r"\.\d+)? ?-?(?:lb|lbs|pound) )?(?:turkey|whole chicken|chicken)(?: at \d{3}(?: ?(?:f|degrees))?)?|"
                             r"how long (?:does|will) (?:a|an|my|the) (?:\d+(?:\.\d+)? ?(?:lb|lbs|pound) )?(?:turkey|whole "
                             r"chicken) (?:take to (?:cook|roast)|take)|how long (?:does it take )?to (?:thaw|defrost) "
                             r"(?:a|an|my|the) (?:\d+(?:\.\d+)? ?(?:lb|lbs|pound) )?(?:frozen )?turkey|how long (?:does|"
                             r"will) (?:a|an|my|the) (?:\d+(?:\.\d+)? ?(?:lb|lbs|pound) )?(?:frozen )?turkey take to "
                             r"(?:thaw|defrost)|how much turkey (?:per|a|each) (?:person|guest)|how (?:big|much) (?:of )?"
                             r"(?:a )?turkey (?:do (?:i|we) need )?for \d+ (?:people|guests))\s*[?.!]*\s*$", re.I), True),
    # a 3D print's usual cost, filament and time (core/print_sums; a sweep, 2026-12-02: each went to the model)
    # pricing his prints (a sweep, 2026-12-03: these went to the model): the print shop's own
    ("print_shop", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|should) (?:i|we) price|how much (?:should|can) (?:i|we) "
                              r"(?:charge|sell)(?: for)?|what should (?:i|we) charge for) (?:my |a |our )?(?:3d[- ]?)?"
                              r"(?:prints?|printed (?:parts?|things?|stuff)|3d printing)(?: to sell| on etsy| for sale)?"
                              r"\s*[?.!]*\s*$", re.I), True),
    ("print_sum", re.compile(r"^(?![^?]*\b(?:my|our|printers?|ink|paper|photos?|resin|shop|house|home|building|gun|"
                             r"painting|posters?)\b)\s*(?:hey mia,? )?(?:how much (?:does|would|will|is) (?:it cost to )?"
                             r"(?:3d|3-d) print(?: something| a part| an? [a-z ]{2,20})?(?: cost)?|how much (?:does|would|"
                             r"will) (?:a|an) (?:3d|3-d) print(?: of [^?]{2,30})? cost|how much (?:does|would|will) (?:a|an) "
                             r"\d[\d,.]* ?(?:g|gram|kg|hour|h)s? (?:3d )?print(?: that takes [\d.]+ ?(?:h|hours?|minutes?|"
                             r"days?))? cost|what(?:'s| is) the cost of (?:a )?(?:3d|3-d) print|how much filament (?:does|"
                             r"will|would) (?:a|one|the|this) (?:3d )?print (?:take|use|need)|how much filament (?:for|in) "
                             r"(?:a|one) (?:3d )?print|how long (?:does|do|will|would) (?:a )?(?:3d|3-d) prints? take|how "
                             r"long (?:does|do|will|would) it take to (?:3d|3-d) print [^?]{2,40}?)\s*[?.!]*\s*$", re.I), True),
    # what a homestead purchase usually costs (core/buying_prices; a sweep, 2026-12-02: a cow, chicks, bees, a tractor
    # and a generator by its watts each went to the model)
    # never his own things ("my car payment") nor a selling price ("a jar of honey worth": the farm table's)
    # what to save a month for something he'd buy (a whole-turn sweep, 2026-12-03: it went to the model)
    ("buying_price", _buying_prices._SAVE_FOR, True),
    ("buying_price", re.compile(r"^(?![^?]*\b(?:my|our|worth|payments?|bills?|sell\w*|charge)\b)\s*(?:hey mia,? )?(?:so |and "
                                r"|ok,? )?(?:"
                                # a used tractor's price (a sweep, 2026-12-02: it went to the model)
                                r"how much (?:should|would) (?:i|we|you) (?:pay|spend|expect to pay) (?:for|on) (?:a |an )?"
                                r"(?:used |new )?(?:compact |subcompact )?tractor|"
                                # a pole barn to build (a sweep, 2026-12-02: it went to the model)
                                r"how much (?:does|would|will) it cost to (?:build|put up|erect) (?:a |an )?(?:\d{2,3} ?(?:x|by) ?"
                                r"\d{2,3} )?(?:pole barn|post[- ]frame (?:barn|building|shop))|what (?:does|would|will) (?:a |"
                                r"an )?(?:\d{2,3} ?(?:x|by) ?\d{2,3} )?pole barn cost(?: to build)?|how much (?:does|do|is|are|would|will) (?:a |an |one |the |some )?"
                                r"[a-z0-9,.' -]{2,40}? (?:cost|go for)(?: (?:to buy|new|used|a year|each year|per year|"
                                r"to keep))?|how much (?:is|are) (?:a |an |one |some )?[a-z0-9,.' -]{2,40}?|what (?:does|"
                                r"do|would|will) (?:a |an |one |some )?[a-z0-9,.' -]{2,40}? cost(?: (?:a|each|per) year)?|"
                                r"how much does it cost to (?:keep|raise|feed) (?:a |an |one |\d+ )?(?:laying )?(?:hens?|"
                                r"chickens?|layers?)(?: (?:a|per|each) year)?)\s*[?.!]*\s*$", re.I), True),
    # what a side job usually charges (core/service_rates, a sweep 2026-12-02: it went to the model)
    ("service_rate", re.compile(r"^(?![^?]*\b(?:for|to) (?:my|our)\b)"
                                # his own time, goods and jobs are their pricing from his costs (core/goods_price)
                                r"\s*(?:hey mia,? )?(?:how much (?:should|can|could|do|would) (?:i|we|people|you|folks) "
                                r"(?:usually |typically )?charge (?:per hour |an hour |by the hour )?(?:for|to) [^?]{3,40}?|"
                                r"what(?:'s| is| are) (?:the )?(?:going|usual|typical) rates? (?:for|to) [^?]{3,40}?|what "
                                r"(?:should|can|could|do) (?:i|we|people) charge (?:per hour |an hour )?(?:for|to) "
                                r"[^?]{3,40}?)\s*[?.!]*\s*$", re.I), True),
    ("farm_price", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:is|are) (?:a |an |one )?(?:jar|pound|pint|quart|bar|loaf|"
                              r"dozen|bouquet|head|tray|clamshell)?s? ?(?:of )?[a-z' ]{3,30}? (?:worth|selling for|going "
                              r"for)(?: at (?:the |a )?(?:farmers )?market)?|how much (?:do|does|can|could|would|will) "
                              r"(?:a |an )?[a-z' ]{3,30}? (?:sell|go) for(?: at (?:the |a )?(?:farmers )?market)?|how much "
                              r"(?:can|could|would) (?:i|we) (?:sell|get for) (?:a |an |one |my |our )?[a-z' ]{3,30}?"
                              r"(?: for)?(?: at (?:the |a )?(?:farmers )?market)?|what (?:do|does) [a-z' ]{3,30}? sell "
                              r"for(?: at (?:the |a )?(?:farmers )?market)?|what(?:'s| is) the going (?:rate|price) (?:for|on) (?:a |an )?[a-z' ]{3,30}?|what "
                              r"(?:should|can|could) (?:i|we) (?:charge|ask|get) for (?:a |an |one )(?:jar|pound|pint|"
                              r"quart|bar|loaf|dozen|bouquet|head) of [a-z' ]{3,30}?|how much (?:is|does|do) (?:a |an )?(?:side|half|quarter) "
                              r"(?:of )?beef(?: cost| go for| sell for)?|what "
                              r"(?:should|can|could) (?:i|we) (?:charge|ask|get) for (?:a |an |one )(?:jar|pound|pint|"
                              r"quart|bar|loaf|dozen|bouquet|head) of [a-z' ]{3,30}?|"
                              # a sweep, 2026-12-02: "how much to charge for a dozen duck eggs?", "how much is honey per
                              # pound?" went to the model
                              # his own goods (and plain eggs, in any words) stay their pricing from his costs; a grocery
                              # staple's price per pound is a store's, never the farm table's (the review, 2026-12-02)
                              r"(?![^?]*(?<!duck )(?<!quail )(?<!goose )(?<!turkey )\beggs\b)(?![^?]*\b(?:my|our)\b)"
                              r"(?:how much (?:should (?:i|we) |do (?:i|we) |can (?:i|we) |to )?(?:charge|ask|get|sell) (?:for )?"
                              r"(?:a |an |one )?(?:(?:jar|pound|pint|quart|gallon|half gallon|bar|loaf|dozen|bouquet|head)s? "
                              r"(?:of )?)?[a-z' ]{3,30}?|(?![^?]*\b(?:beef|pork|chicken|steak|bacon|ham|tomato\w*|garlic|"
                              r"potato\w*|bread|gas|gasoline|diesel|butter|cheese|flour|sugar|coffee)\b)how much (?:is|are|does|do) "
                              r"(?:a |an )?(?:(?:jar|pound|pint|quart|gallon|half gallon|bar|loaf|dozen)s? of )?[a-z' ]{3,30}?"
                              r"(?: (?:per|a) (?:pound|lb|dozen|jar|pint|quart|gallon|bar|loaf))?(?: (?:go for|sell for|"
                              r"cost))?)|"
                              # what growing microgreens brings (a sweep, 2026-12-01: it went to the model)
                              r"how much (?:money )?(?:can|could|do|does|would|will) (?:i |we |you |one )?(?:make|earn|net)"
                              r"(?: from| with| selling| growing| on)? (?:micro ?greens)(?: (?:a|per|each) (?:week|month|tray|"
                              r"year))?|how much (?:money )?(?:do|does|can|could|will|would) micro ?greens (?:make|bring in|"
                              r"earn|pay)(?: (?:a|per) (?:week|month|tray))?|"
                              r"(?:is|are) (?:growing |selling )?micro ?greens (?:profitable|worth it|a good side "
                              r"(?:hustle|business)))\s*[?.!]*\s*$", re.I), True),
    ("buy_or_grow", re.compile(r"^\s*(?:hey mia,? )?(?:is it (?:cheaper|better|worth it|less expensive) to (?:buy or grow|grow "
                               r"or buy|grow (?:my|our) own (?:food|vegetables|veggies|produce)(?: (?:than|or) (?:to )?buy"
                               r"(?: it| them)?)?)(?: (?:my|our) (?:own )?(?:food|vegetables|veggies|produce))?|(?:does|do) "
                               r"(?:growing|a garden) (?:my|our) own (?:food|vegetables) (?:save|actually save) (?:me |us )?"
                               r"money|(?:am i|are we) saving money (?:by )?(?:growing|with the garden|gardening)|how much "
                               r"(?:could|can|would|do|does|will) (?:i|we) save (?:by |from )?(?:growing|gardening|"
                               r"(?:with |having )?(?:a|the|my|our) garden)(?: (?:my|our) own (?:food|vegetables|veggies|"
                               r"produce))?|should "
                               r"(?:i|we) (?:buy or grow|grow or buy) (?:my|our) (?:food|vegetables))\s*[?.!]*\s*$", re.I),
     False),
    ("best_layers", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is| are) (?:the )?(?:best|good|top) (?:chicken |hen )?"
                               r"(?:breeds?|chickens?|hens?|layers?)(?: of (?:chickens?|hens?))? (?:for (?:eggs|laying|egg "
                               r"production)|to (?:lay|get) (?:the most )?eggs)|which (?:chicken |hen )?breeds? (?:lays?|"
                               r"gives?) the most eggs|what chickens? (?:lays?|gives?) the most eggs|what(?:'s| is| are) "
                               r"the best (?:egg[- ]?layers|laying (?:hens|breeds?|chickens)))\s*[?.!]*\s*$", re.I), False),
    # when his fruit trees bear, from their planting dates (a sweep, 2026-12-01: the products plan had it)
    ("fruit_bearing", re.compile(r"^\s*(?:hey mia,? )?(?:how long (?:until|till|before|for) (?:my |our |the |an? )?(?:[a-z]+ )?"
                                 r"(?:fruit )?trees? (?:(?:will )?(?:produces?|bears?|fruits?|start (?:producing|bearing|"
                                 r"to bear|to produce))(?: fruit)?|gives? fruit)|when (?:will|do|should) (?:my |our |the )?(?:[a-z]+ )?"
                                 r"(?:fruit )?trees? (?:start )?(?:produce|producing|bear|bearing|fruit|fruiting|give "
                                 r"fruit)|how (?:many|long) years? (?:until|till|before|for) (?:my |our |an? |the )?"
                                 r"(?:[a-z]+ )?(?:fruit )?trees? (?:to )?(?:bears?|produces?|fruits?)|how long (?:does it "
                                 r"take )?for (?:an? |my |our )?(?:[a-z]+ )?(?:fruit )?trees? to (?:bear|produce|fruit|"
                                 r"start (?:bearing|producing)))(?: fruit)?"
                                 r"\s*[?.!]*\s*$", re.I), True),
    ("compost_time", re.compile(r"^\s*(?:hey mia,? )?(?:how long (?:does|do|will|would) (?:it take )?(?:for )?(?:compost|a "
                                r"compost pile|my compost|the compost|composting)(?: pile)?(?: take| to (?:be ready|finish|"
                                r"break down|be done))?(?: to (?:be ready|finish|break down))?|how (?:do|can) (?:i|you) "
                                r"(?:tell|know) (?:when |if )?(?:my |the )?compost is (?:ready|done|finished))\s*[?.!]*\s*$",
                                re.I), False),
    ("fertilizer_homemade", re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|can|could|should) (?:i|we) make (?:my|our) own "
                                       r"(?:fertili[sz]er|plant food)|how (?:do|can) (?:i|we) (?:fertili[sz]e|feed) (?:my|"
                                       r"the|our) garden (?:naturally|organically|for free|without buying (?:any )?"
                                       r"fertili[sz]er)|what(?:'s| is) (?:a )?(?:good )?(?:homemade|natural|organic|free) "
                                       r"fertili[sz]er(?: for (?:my|the|our) garden)?)\s*[?.!]*\s*$", re.I), False),
    # a year's food storage, worked out (a sweep, 2026-12-01: it and "how many days of food do I have?" went to the model)
    # one staple (preparedness._one_staple; a whole-turn sweep, 2026-12-03: it went to the model)
    ("food_for_a_year", re.compile(r"^\s*(?:hey mia,? )?how (?:much|many (?:pounds|lbs) of) (?:white |brown )?(?:rice|wheat|"
                                   r"oats|flour|pasta|beans|lentils|sugar|honey|salt|powdered milk|cooking oil) (?:do|should|"
                                   r"would|will) (?:i|we) (?:need to )?(?:store|stock ?pile|put (?:away|by)|keep)"
                                   r"(?: on hand)?(?: (?:for|to feed) (?:a family of (?:\d{1,2}|two|three|four|five|six)|"
                                   r"(?:\d{1,2}|two|three|four|five|six) (?:people|of us)|us|me|my family|our family))?(?: "
                                   r"(?:for|to last) (?:a|one|1) year| (?:for|to last) (?:\d{1,2}|six|three|nine) months?)?"
                                   r"\s*[?.!]*\s*$", re.I), True),
    # food or staples for weeks or months, and staples named together (a survival sweep, 2026-12-10: "how much food
    # should we store for a month?" and "how much rice and beans for a family of 4 for a month?" went to the model)
    ("food_for_a_year", re.compile(r"^\s*(?:hey mia,? )?how much (?:food|(?:(?:white |brown )?(?:rice|wheat|oats|flour|pasta|"
                                   r"beans|lentils|sugar|honey|salt|powdered milk|cooking oil))(?:(?:,| and| or|, and) "
                                   r"(?:rice|wheat|oats|flour|pasta|beans|lentils|sugar|honey|salt|powdered milk|cooking "
                                   r"oil)){0,2})(?: (?:do|should|would|will) (?:i|we) (?:need to )?(?:store|stock ?pile|"
                                   r"put (?:away|by)|keep|need)(?: on hand)?)?(?: (?:for|to feed) (?:a family of (?:\d{1,2}|"
                                   r"two|three|four|five|six)|(?:\d{1,2}|two|three|four|five|six) (?:people|of us)|us|me|"
                                   r"my family|our family|the family))?(?: (?:for|to last) (?:\d{1,2}|a|an|one|two|three|"
                                   r"four|six|nine) (?:weeks?|months?))(?: (?:for|to feed) (?:a family of (?:\d{1,2}|two|"
                                   r"three|four|five|six)|(?:\d{1,2}|two|three|four|five|six) (?:people|of us)|us|me|my "
                                   r"family|our family))?\s*[?.!]*\s*$", re.I), True),
    ("food_for_a_year", re.compile(r"^\s*(?:hey mia,? )?(?:how much food (?:do|should|would|will) (?:i|we) (?:need to )?"
                                   r"(?:store|stock ?pile|put (?:away|by)|keep)(?: (?:for|to last))? (?:a|one|1) year|how "
                                   r"much food storage (?:do|should|would) (?:i|we) need(?: for (?:a|one) year)?|"
                                   r"what(?:'s| is| does) a year(?:'s| of) (?:food|food storage|food supply)(?: look like| "
                                   r"take)?|how (?:much|do i build|do we build) a year(?:'s)? (?:supply )?of food)"
                                   r"(?: for (?:a family of (?:\d{1,2}|two|three|four|five|six)|(?:\d{1,2}|two|three|four|"
                                   r"five|six) (?:people|of us)|us|me|my family|our family|the family))?\s*[?.!]*\s*$",
                                   re.I), True),
    ("how_prepared", re.compile(r"^(?!.*\b(?:fridge|freezer|power|outage)\b)\s*(?:hey mia,? )?(?:how long (?:will|would|could|can) "
                                r"(?:my|our|the) (?:food|pantry|food storage|stored food|food supply|water and food|"
                                r"food and water) last(?: (?:us|me))?|how many (?:days|weeks|months) of food (?:do|have) "
                                r"(?:i|we)(?: got| have)?(?: (?:stored|put away|on hand|in storage|left))?|how much food storage (?:do|have) "
                                r"(?:i|we)(?: got| have)?|how much food (?:do|"
                                r"have) (?:i|we) (?:got |have )?(?:stored|put away|on hand|in storage))\s*[?.!]*\s*$",
                                re.I), False),
    ("biggest_loads", re.compile(r"^\s*(?:hey mia,? )?what(?:'s| is| uses| draws) (?:using |drawing )?(?:the )?most "
                                 r"(?:power|electricity|energy)(?: (?:in|around|at) (?:my|the|our) (?:house|home|place|"
                                 r"homestead|farm))?\s*[?.!]*\s*$", re.I), False),
    ("get_week", re.compile(r"^\s*(?:hey mia,? )?(?:help me |can you |let'?s )?plan (?:out )?my week\s*[?.!]*\s*$", re.I),
     False),
    # the weather asked plainly, and his notes (a whole-turn sweep, 2026-12-03: each went to the model)
    ("get_weather", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) the temperature(?: (?:outside|out there|right now|now))?|how "
                               r"(?:cold|hot|warm) is it(?: (?:outside|out there|out))?|is it (?:going to|gonna) (?:rain|"
                               r"snow|storm)(?: (?:today|tonight|tomorrow|this afternoon|this week|this weekend))?|will it (?:rain|snow)(?: (?:today|"
                               r"tonight|tomorrow|this afternoon|this week|this weekend))?|do (?:i|we) need (?:a coat|an umbrella|a jacket)(?: "
                               r"today)?)\s*[?.!]*\s*$", re.I), True),
    ("list_notes", re.compile(r"^\s*(?:hey mia,? )?(?:what notes do (?:i|we) have|(?:show|read)(?: me)? my notes|what(?:'s| is| are) "
                              r"in my notes)\s*[?.!]*\s*$", re.I), False),
    # his budget for the month (a whole-turn sweep, 2026-12-03: it went to the model)
    ("get_budget_summary", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:my|our) (?:monthly )?budget(?: (?:this|for "
                                      r"the) month| look(?:ing)? like)?|how(?:'s| is) (?:my|our) budget(?: (?:this month|"
                                      r"looking|doing))?|show me (?:my|our) budget)\s*[?.!]*\s*$", re.I), False),
    # his week, his day, the store list and the hens' feed asked plainly (a whole-turn sweep, 2026-12-03: each went to
    # the model)
    ("get_week", re.compile(r"^\s*(?:hey mia,? )?(?:what should (?:i|we) focus on this week|what(?:'s| is) (?:on|coming up|"
                            r"happening) (?:for |on )?(?:me )?this week|what do (?:i|we) have (?:going on |coming up )this "
                            r"week|what(?:'s| is) my week (?:look(?:ing)? like|got))\s*[?.!]*\s*$", re.I), False),
    ("get_today", re.compile(r"^\s*(?:hey mia,? )?(?:what am i forgetting(?: today)?|am i forgetting (?:anything|something)"
                             r"(?: today)?|did i forget (?:anything|something)(?: today)?|anything i(?:'m| am) "
                             r"forgetting)\s*[?.!]*\s*$", re.I), False),
    ("list_grocery_list", re.compile(r"^\s*(?:hey mia,? )?(?:what do (?:i|we) (?:need to (?:buy|get|pick up)|need) (?:at|"
                                     r"from) the (?:store|grocery store|market)|what(?:'s| is) on (?:my|the|our) "
                                     r"(?:shopping|grocery) list|what do (?:i|we) need to (?:buy|get) (?:this week|today|"
                                     r"in town))\s*[?.!]*\s*$", re.I), False),
    # what's ready to pick: his confirmed garden plans' week (core/garden_week; a whole-turn sweep, 2026-12-03: it went
    # to the model); never the honey, a hog or a deer
    ("garden_this_week", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is| are) (?:ready|due) (?:to (?:harvest|pick)|for "
                                    r"(?:harvest|picking))(?: in the garden)?|what (?:can|should) (?:i|we) (?:harvest|pick)"
                                    r"(?: in the garden)?)(?: (?:this week|now|today|right now))?\s*[?.!]*\s*$", re.I), False),
    # the homestead's how-tos asked plainly (a whole-turn sweep, 2026-12-03: each went to the model), each through its
    # table's gate: a brake that grinds, a chainsaw throwing its chain, splitting firewood, a waterer that won't freeze
    # (core/animal_facts' WATER_FROZEN, which had it already), mice in the barn, and anything "how do I make ..." the kitchen's table has (cheese from goat milk, bread with no
    # yeast)
    ("truck_rule", re.compile(r"^\s*(?:hey mia,? )?(?:(?:my |the |our )?(?:truck|car|van|brakes?)\b[^?]{0,50}?\b(?:grind\w*|"
                              r"scrap\w*)\b[^?]{0,40}?|why (?:are|is|do|does) (?:my |the |our )?(?:truck'?s? |car'?s? )?brakes? "
                              r"(?:grind\w*|scrap\w*)[^?]{0,30}?)\s*[?.!]*\s*$", re.I), True),
    ("equipment_rule", re.compile(r"^\s*(?:hey mia,? )?(?:(?:my |the |our )?chain ?saw(?:'s)? chain (?:keeps |kept )?(?:coming|came|"
                                  r"jumping|jumped|falling|fell) off|why (?:does|do|is|did) (?:my |the |our )?chain ?saw(?:'s)? "
                                  r"(?:chain )?(?:keep )?(?:coming off|jumping off|throwing (?:the |its )?chain|come off)|my "
                                  r"chain ?saw keeps throwing (?:the |its )?chain)\s*[?.!]*\s*$", re.I), True),
    ("woods_rule", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) the (?:best|easiest|fastest|safest) way to split (?:fire ?)?"
                              r"(?:wood|logs?|rounds?)|how (?:do|should|can) (?:i|we|you) (?:best )?split (?:fire ?)?(?:wood|"
                              r"logs?|rounds?)(?: by hand)?)\s*[?.!]*\s*$", re.I), True),
    # dogs and cats (a pet sweep, 2026-12-10: 19 of 20 went to the model): their emergencies to the vet, then care
    # the herd's everyday questions (a livestock sweep two, 2026-12-11: 14 of 40 went to the model); STOCK decides
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:"
                                r"how often (?:do|should) (?:i|we|you) milk (?:a |my |the )?goats?|how often do goats need (?:to be )?milk(?:ed|ing)"
                                r"|how (?:do|can) (?:i|we|you) (?:know|tell) if (?:my |a |the |our )?(?:goat|doe|ewe|cow|heifer) is (?:pregnant|bred)"
                                r"|what (?:kind of )?fenc(?:e|ing) do goats need|what(?:'s| is) the best fenc(?:e|ing) for goats"
                                r"|can (?:a )?goats? live alone|can (?:i|we) keep (?:just )?one goat"
                                r"|how (?:do|can|should) (?:i|we|you) (?:raise|start raising) meat rabbits"
                                r"|when (?:can|do|should) baby rabbits (?:leave their (?:mom|mother)|be weaned)|when (?:do|should) (?:i|we) wean (?:baby )?rabbits"
                                r"|how long does it take to raise a pig to butcher(?: weight)?"
                                r"|how (?:do|can|should) (?:i|we|you) keep (?:my )?bees alive (?:in|through|over) (?:the )?winter|what (?:do|should) (?:i|we) feed (?:my )?bees in (?:the )?winter"
                                r"|how (?:do|can|should) (?:i|we|you) bottle feed a calf"
                                r"|how much (?:does|do) (?:a )?horses? eat(?: a day)?|how much hay does a horse eat(?: a day)?"
                                r"|how often should (?:a |my )?horse'?s? (?:hooves|feet) be trimmed|how often should (?:i|we) have (?:a |my )?horse'?s? (?:hooves|feet) trimmed"
                                r"|how (?:do|can|should) (?:i|we|you) deworm (?:my )?goats"
                                r"|how (?:do|can|should) (?:i|we|you) (?:raise|start raising|keep) quail"
                                r")\s*[?.!]*\s*$", re.I), True),
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?(?:help,? )?(?:"
                                r"(?:my|the|our) (?:dog|dogs|puppy|pup|cat|cats|kitten) (?:just )?(?:ate|got into|chewed|licked|drank|swallowed) [^?]{0,30}?\b"
                                r"(?:chocolate|cocoa|brownies?|xylitol|sugar[- ]free gum|gum|grapes?|raisins?|onions?|garlic|"
                                r"ibuprofen|advil|tylenol|acetaminophen|aleve|naproxen|pills|medicine|meds|antifreeze|coolant|"
                                r"rat poison|mouse poison|rodenticide|slug bait|snail bait|fertili[sz]er|weed killer|"
                                r"insecticide|pesticide|(?:chicken|turkey|cooked|pork|rib) bones?)\b[^?]{0,30}|"
                                r"(?:my|the|our) (?:dog|dogs|puppy|pup|cat|cats|kitten) (?:got into a fight with|got into|tangled with|found) a porcupine|"
                                r"(?:my|the|our) (?:dog|dogs|puppy|pup|cat|cats|kitten) (?:has|got) (?:porcupine )?quills[^?]{0,30}|"
                                r"(?:can|should) (?:i|we) give (?:my|the|our|a) (?:dog|dogs|puppy|pup|cat|cats|kitten) (?:some )?(?:tylenol|acetaminophen|ibuprofen|"
                                r"advil|motrin|aleve|naproxen|aspirin)|"
                                r"can (?:dog|dogs|puppy|pup|cat|cats|kitten) (?:eat|have) (?:chicken|turkey|cooked|pork|rib) bones|"
                                r"(?:why is )?(?:my|the|our) (?:dog|dogs|puppy|pup|cat|cats|kitten) (?:is )?(?:limping|lame)|"
                                r"(?:my|the|our) cat (?:is |keeps )?(?:throwing up|vomiting|puking)|"
                                r"(?:why does |why is )?(?:my|the|our) (?:dog|dogs|puppy|pup|cat|cats|kitten) (?:keeps? |is )?(?:scratching|shaking) (?:his|her|its|"
                                r"their|the) (?:head|ears?)|"
                                r"how (?:do|can) (?:i|we) get rid of fleas(?: on (?:my|the|our) (?:dog|dogs|puppy|pup|cat|cats|kitten))?|"
                                r"(?:my|the|our) (?:dog|dogs|puppy|pup|cat|cats|kitten) (?:has|got) (?:a )?ticks?(?: on (?:him|her|it))?|"
                                r"how (?:do|should) (?:i|we) (?:remove|get) (?:a )?tick (?:off|out of|from) (?:my|the|our) (?:dog|dogs|puppy|pup|cat|cats|kitten)|"
                                r"how much (?:food )?should (?:i|we) feed (?:my|the|our|a) (?:dog|dogs|puppy|pup|cat|cats|kitten)|"
                                r"how often should (?:i|we) (?:de-?worm|worm) (?:my|the|our|a) (?:dog|dogs|puppy|pup|cat|cats|kitten)|"
                                r"how often should (?:i|we) (?:bathe|bath|wash|give a bath to) (?:my|the|our|a) (?:dog|dogs|puppy|pup|cat|cats|kitten)|"
                                r"why (?:is|does|do) (?:my|the|our)? ?(?:dog|dogs|puppy|pup|cat|cats|kitten) (?:eating|eat) grass|"
                                r"how (?:do|should|can) (?:i|we) (?:trim|cut|clip) (?:my|the|our|a) (?:dog|dogs|puppy|pup|cat|cats|kitten)'?s? nails|"
                                r"(?:can|should) cats? (?:drink|have) (?:milk|cow'?s milk)|"
                                r"how often should (?:i|we) (?:change|clean|scoop) (?:the|my|our) (?:cat'?s )?litter ?box|"
                                r"how cold is too cold for (?:my|a|the|our) (?:dog|dogs|puppy|pup|cat|cats|kitten)(?: (?:outside|outdoors))?|"
                                r"how (?:do|can) (?:i|we) (?:stop|keep|train) (?:my|the|our) (?:dog|dogs|puppy|pup|cat|cats|kitten) (?:from )?(?:chasing|killing|"
                                r"going after) (?:the |my |our )?(?:chickens|hens|ducks|goats|sheep)|"
                                r"what (?:shots|vaccines|vaccinations) (?:does|do) (?:a|my|the|our) (?:puppy|kitten|(?:dog|dogs|puppy|pup|cat|cats|kitten)) need|"
                                r"how (?:do|should|can) (?:i|we) (?:house ?train|potty ?train|housebreak) (?:a|my|the|our) "
                                r"(?:puppy|dog|pup))\s*[?.!]*\s*$", re.I), True),
    ("animal_facts", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can|should) (?:i|we) (?:build|make|keep|get) (?:a |the |my |"
                                r"our )?(?:chickens?'? |hens'? |coop |flock'?s? )?(?:water(?:er)?s?|drinkers?) (?:that "
                                r"(?:won'?t|doesn'?t) freeze|from freezing|unfrozen|thawed)\s*[?.!]*\s*$", re.I), True),
    # trouble with the animals the sweep found, each said its own way, only when core/animal_care has the first steps
    # (a sweep of homestead trouble, 2026-12-10: "something is killing my chickens at night", "a snake is in my coop"
    # went to the model); never a request ("remind me to vaccinate the goats")
    ("animal_care", re.compile(r"^(?!\s*(?:hey mia,? )?(?:please )?(?:remind|add|log|record|note|schedule|set|put|sell|buy|"
                               r"order|move|make|create|write|track|mark|plan|start)\b)\s*(?:hey mia,? )?(?:"
                               r"[^?]{0,40}\b(?:something|an? animal|a predator)\b[^?]{0,40}\bkill\w*\b[^?]{0,20}\b(?:my |the "
                               r"|our )?(?:chickens?|hens?|birds?|ducks?)\b|"
                               r"(?=[^?]*\b(?:blood\w*|bleed\w*)\b)[^?]{0,60}\b(?:chickens?|hens?|birds?|others|flock)\b[^?]{0,60}"
                               r"\bpeck\w*\b|"
                               r"(?:there(?:'s| is) )?(?:a )?snakes? (?:is |are |got )?(?:in|inside|at|near|around|under) (?:my |the |"
                               r"our )?(?:coop|hen ?house|nest(?:ing)? box(?:es)?|chickens?|barn)\b|"
                               r"(?:a |the |my neighbou?r'?s? )?dogs? (?:keeps? |is |are |has been |have been )?(?:chas\w*|attack\w*|"
                               r"kill\w*|going after|after) (?:my |the |our )?(?:goats?|sheep|chickens?|hens?|cows?|cattle|"
                               r"calves|livestock|ducks?|pigs?)\b|"
                               r"(?:how (?:do|can) (?:i|we) (?:tell|know) if )?(?:my |a |the )?(?:hen|chicken) (?:is |might be |"
                               r"seems )?egg[- ]?bound\b)[^?]{0,80}\s*[?.!]*\s*$", re.I), True),
    ("animal_care", re.compile(r"^\s*(?:hey mia,? )?how (?:do|can) (?:i|we) (?:get rid of|keep out|control|stop) (?:the )?(?:mice|"
                               r"rats|rodents) (?:in|out of|from|around) (?:the|my|our) (?:barn|coop|chicken coop|hen ?house|"
                               r"feed room|run)\s*[?.!]*\s*$", re.I), True),
    ("making_food", re.compile(r"^(?!.*\b(?:money|friends?|websites?|apps?|beds?|time|sure|sense|a living|plans?|decisions?|"
                               r"changes?|calls?|appointments?|reservations?|payments?|copies|copy|lists?|room|space)\b)\s*"
                               r"(?:hey mia,? )?how (?:do|can|should) (?:i|we|you) make [a-z][a-z' -]{2,50}?\s*[?.!]*\s*$",
                               re.I), True),
    # what a dozen costs him (a whole-turn sweep, 2026-12-03: it went to the model): the flock's feed cost a dozen
    ("get_eggs", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is| are) (?:my|our|the) (?:egg )?costs? (?:per|a) dozen(?: "
                            r"eggs)?|how much (?:does|do) (?:a|each|one) dozen(?: eggs)? cost (?:me|us)(?: to (?:produce|"
                            r"make|raise))?|what do (?:my|our) eggs (?:really )?cost (?:me|us)(?: a dozen)?|how much "
                            r"(?:do|does) (?:my|our) eggs cost (?:me|us)(?: a dozen)?)\s*[?.!]*\s*$", re.I), True),
    ("get_eggs", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:chicken |layer )?feed (?:do|does) (?:the|my|our) (?:chickens|"
                            r"hens|birds|flock|layers) have(?: left)?|how much (?:chicken|layer) feed is left|how long "
                            r"will the (?:chickens'|hens') feed last)\s*[?.!]*\s*$", re.I), True),
    ("market_offer", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:can|could|should) (?:i|we) (?:sell|take|bring)(?: to| at)? "
                                r"(?:the |a |my )?(?:farmers'? )?(?:market|stand|farm stand)\b(?![- ]up).*|"
                                # what's on hand to sell (a whole-turn sweep, 2026-12-03: "what can I sell this
                                # weekend?" got a plan about the weekend)
                                r"what (?:can|could|should) (?:i|we) sell (?:this weekend|this week|saturday|sunday|"
                                r"tomorrow|right now|now)|what do (?:i|we) have (?:in stock |on hand |ready )?to sell"
                                r"(?: this weekend| this week| right now| now)?)\s*[?.!]*\s*$", re.I), False),
    ("earnings_per_hour", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) the most profitable thing (?:i|we) (?:make|"
                                     r"build|sell)|what (?:makes|earns) (?:me|us) the most(?: money)?|what(?:'s| is) my "
                                     r"best money ?maker|what(?:'s| is) my most profitable (?:product|thing|item))\s*[?.!]*\s*$", re.I), True),
    # one group for the three (a test found its first two unanchored: tests/test_route_anchors.py)
    # today's whole list asked as chores (core/today; a whole-turn sweep, 2026-12-03: it went to the model)
    ("get_today", re.compile(r"^\s*(?:hey mia,? )?(?:what chores (?:do|have) (?:i|we)(?: got| have)?(?: today| this morning)?|"
                             r"what needs doing (?:today|this morning)|what(?:'s| is) on (?:my|the) (?:list|plate|to-?do "
                             r"list) (?:for )?today|what (?:do|have) (?:i|we) got (?:going on )?today)\s*[?.!]*\s*$", re.I),
     False),
    # a whole-turn sweep, 2026-12-04 (sweep 160): each went to the model; each its own row, so the older ones stay
    ("get_today", re.compile(r"^\s*(?:hey mia,? )?what should (?:i|we) (?:do|work on|get done|tackle) (?:today|this "
                             r"morning)\s*[?.!]*\s*$", re.I), False),
    ("solar_made", re.compile(r"^\s*(?:hey mia,? )?what(?:'s| is) (?:my|our|the) solar (?:making|producing|putting out|"
                              r"generating)(?: (?:today|right now|now))?\s*[?.!]*\s*$", re.I), False),
    # sweep 167 (2026-12-09, an ordinary weekday): each went to the model, its answer in his records
    ("budget_left", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:do (?:i|we) have|is|have (?:i|we) got) left (?:in|on) (?:my|"
                               r"the|our) budgets?|what(?:'s| is) left (?:in|on) (?:my|the|our) budgets?)(?: this month| for "
                               r"the month)?\s*[?.!]*\s*$", re.I), False),
    ("get_workout_summary", re.compile(r"^\s*(?:hey mia,? )?(?:how many workouts (?:did|have) (?:i|we) (?:do|done|did|get in|"
                                       r"had)|how many times (?:did|have) (?:i|we) work(?:ed)? out)(?: this week)?\s*[?.!]*\s*$",
                                       re.I), True),
    ("get_character", re.compile(r"^\s*(?:hey mia,? )?(?:what level am i(?: at)?(?: now)?|what(?:'s| is) my level(?: now)?|how "
                                 r"much (?:more )?xp (?:do i need|until|to get)(?: (?:for|to|until) (?:the )?next level| to "
                                 r"level up)?|how (?:far|close) am i (?:from|to) (?:the )?next level|how many missions (?:have|"
                                 r"did) i (?:finish|finished|complete|completed|done))\s*[?.!]*\s*$", re.I), True),
    ("list_calendar_events", re.compile(r"^\s*(?:hey mia,? )?(?:when(?:'s| is) (?:my|our) next [a-z]{3,20} (?:appointment|"
                                        r"visit|checkup|check-up)|what time is (?:my|our|the) [a-z ]{0,20}?(?:appointment|"
                                        r"meeting) (?:on |this |next )?(?:today|tomorrow|monday|tuesday|wednesday|thursday|"
                                        r"friday|saturday|sunday))\s*[?.!]*\s*$", re.I), True),
    ("get_today", re.compile(r"^\s*(?:hey mia,? )?what(?:'s| is) (?:left|still) (?:to do|on my list) (?:for )?today\s*[?.!]*\s*$",
                             re.I), False),
    ("learning_progress", re.compile(r"^\s*(?:hey mia,? )?how (?:long|much|many (?:hours|minutes)) (?:have|did) (?:i|we) "
                                     r"practiced? (?:my )?[a-z0-9' -]{3,30}?(?: this week| today| so far| this month)?"
                                     r"\s*[?.!]*\s*$", re.I), True),
    ("list_missions", re.compile(r"^\s*(?:hey mia,? )?(?:what missions (?:do (?:i|we) have|have (?:i|we) got|are (?:open|active))|what(?:'s| is|"
                                 r" are) (?:my|our) (?:next |current |active |open )?missions?|(?:show|list|read) (?:me )?"
                                 r"my missions)\s*[?.!]*\s*$", re.I), False),
    ("get_savings_goals", re.compile(r"^\s*(?:hey mia,? )?how much (?:have|did) (?:i|we) save(?:d)? (?:up )?(?:toward|towards|"
                                     r"for) (?:the|a|an|my|our) [a-z][a-z' -]{1,30}?\s*[?.!]*\s*$", re.I), False),
    # his shop asked plainly (sweep 164, 2026-12-04: each went to the model): one product's cost, hour or time a piece
    # (product_margin reads his finished jobs for the one his words name), the open orders, and what to make more of
    ("product_margin", re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:my|the) (?:cost|hourly(?: rate)?) (?:to make|on|for) "
                                  r"(?:a |an |one |each |my |the )?[a-z][a-z' -]{2,40}?|how long (?:does|do) (?:a |an |one |"
                                  r"each |my )?[a-z][a-z' -]{2,40}? take (?:me|us)(?: to make)?)\s*[?.!]*\s*$", re.I), True),
    ("product_margin", re.compile(r"^\s*(?:hey mia,? )?(?:(?:which|what) (?:product|of my products|thing (?:do )?(?:i|we) "
                                  r"(?:make|sell)) (?:has|have|makes?|earns?|pays?|is) (?:the )?(?:best|most|highest|"
                                  r"worst|least|lowest)(?: (?:margin|profit|money|per hour|an hour|for my time))?|"
                                  r"what(?:'s| is) (?:my|the) most profitable (?:product|thing (?:i|we) (?:make|sell))|what "
                                  r"pays (?:me )?(?:best|most) for my time|rank my products)\s*[?.!]*\s*$", re.I), True),
    ("list_orders", re.compile(r"^\s*(?:hey mia,? )?(?:what orders (?:are|do (?:i|we) have) (?:open|outstanding|waiting|left)|"
                               r"what(?:'s| is) (?:due|left) to (?:ship|deliver|make)(?: this week| soon)?|(?:show|list) "
                               r"(?:me )?(?:my )?open orders)\s*[?.!]*\s*$", re.I), False),
    ("what_to_make_next", re.compile(r"^\s*(?:hey mia,? )?what should (?:i|we) (?:make|build) more of(?: for the (?:shop|"
                                     r"market))?\s*[?.!]*\s*$", re.I), False),
    ("homestead_paying", re.compile(r"^\s*(?:hey mia,? )?(?:(?:is|does) (?:the |my |our )?(?:homestead|farm|place) (?:paying|pay) "
                                    r"for itself|how much (?:money )?(?:does|did) (?:the |my |our )?(?:homestead|farm) "
                                    r"(?:make|bring in|earn)(?: (?:me|us))?(?: a year| this year| this month| last month)?|is (?:the |my |our )?(?:homestead|farm) (?:worth it|making (?:money|a "
                                    r"profit)|profitable))(?: yet| this year| at all)?\s*[?.!]*\s*$", re.I), False),
    # his own bills asked plainly (core/bills_said; a money sweep, 2026-12-01: each went to the model)
    # when a bill is due: his bills' own due dates, most urgent first (a sweep, 2026-12-02: these went to the model)
    # "what's due this week" alone could be tasks or school, so it stays the model's (the review)
    ("list_bills", re.compile(r"^\s*(?:hey mia,? )?(?:when(?:'s| is) (?:my|our|the) next bill(?: due)?|when (?:is|are) (?:my|"
                              r"our|the) (?:[a-z]+ ){0,2}bills? due|(?:what|which) bills (?:are|do (?:i|we) have) (?:due|"
                              r"coming (?:due|up)) (?:this week|next week|soon|this weekend|in the next (?:week|7 days|few "
                              r"days))|what(?:'s| is|s) (?:due|coming due) this week for bills|(?:are|is) (?:any|my) bills? "
                              r"(?:due|overdue)(?: soon| this week)?|do (?:i|we) have any bills (?:due|overdue|coming up)(?: "
                              r"soon| this week)?|what bills are coming up)\s*[?.!]*\s*$", re.I), True),
    # what an energy bill usually runs, from his own expenses (core/utility_bills.usual; a whole-turn sweep,
    # 2026-12-03: it went to the model)
    ("why_bill_high", re.compile(r"^\s*(?:hey mia,? )?(?:(?:how much|what) (?:is|does) (?:my|our|the) (?:electric|"
                                 r"electricity|power|propane|natural gas|gas|heating oil) bill (?:usually|normally|"
                                 r"typically|on average)(?: (?:run|cost|come to|come out to|be))?|what(?:'s| is) (?:my|our) "
                                 r"(?:average|usual|normal|typical) (?:electric|electricity|power|propane|natural gas|gas|"
                                 r"heating oil) bill|what (?:does|do) (?:my|our) (?:electric|electricity|power|propane|"
                                 r"natural gas|gas|heating oil) bills? (?:usually|normally|typically) (?:run|cost|come to))"
                                 r"\s*[?.!]*\s*$", re.I), True),
    ("bills_said", re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:is|are|do (?:i|we) pay (?:for|on)|does (?:my|our) [a-z]+ "
                              r"cost) (?:my |our |the )?(?:car|truck|auto|vehicle|phone|cell phone|cell|internet|rent|"
                              r"mortgage|water|insurance|car insurance|auto insurance|truck insurance|home insurance|health "
                              r"insurance|life insurance)(?: (?:bill|payment|insurance|loan|premium|note))?(?: (?:a|per|"
                              r"each) (?:month|year))?|what (?:subscriptions|streaming services|memberships) (?:do|am) "
                              r"(?:i|we) (?:have|paying for|pay for|subscribed to)|what(?:'s| is| are) (?:my|our) "
                              r"subscriptions|(?:list|show me) (?:my|our) subscriptions|what(?:'s| is) (?:my|our) "
                              r"(?:biggest|largest|highest|most expensive) bill|which bill (?:is|costs) (?:the )?most|"
                              r"what(?:'s| is) (?:my|our) (?:hourly|labor|labour) rate|how much do (?:i|we) charge "
                              r"(?:an|per) hour)\s*[?.!]*\s*$", re.I), True),
    # a food's nutrition and his next appointment (a life sweep, 2026-12-01: both went to the model)
    # an hour of work is work_burn's, never a food (minute rice, burnt toast and a 5 hour energy still are: the review)
    ("nutrition_in", re.compile(r"^(?!.*\b(?:my|today|yesterday|diet|meals?|lunch|dinner|breakfast|plan|that|this)\b)"
                                r"(?!.*\b(?:hours?|minutes?|mins?) of\b)(?!.*\bburn(?:s|ed|ing)?\b)\s*"
                                r"(?:hey mia,? )?(?:how many (?:calories|kcal|carbs|grams of (?:protein|fat|carbs))|how "
                                r"much (?:protein|fat|carbs?)|what(?:'s| is| are) the (?:calories|nutrition|macros)) "
                                r"(?:are |is )?in (?:a |an |one |\d|half|two|three|four|five|six)[^?]{2,40}?\s*[?.!]*\s*$",
                                re.I), True),
    ("list_calendar_events", re.compile(r"^\s*(?:hey mia,? )?(?:when(?:'s| is) (?:my|our) next (?:appointment|event|"
                                        r"meeting)|what(?:'s| is) (?:my|our) next (?:appointment|event|meeting)|"
                                        # a day's (a whole-turn sweep, 2026-12-03: "what's on my calendar tomorrow?"
                                        # went to the model); core/calendar_move.listing reads the day
                                        r"what(?:'s| is) on (?:my|our|the) calendar(?: for)? (?:today|tomorrow|tonight|"
                                        r"this week|next week|this weekend|(?:on |this |next )?(?:monday|tuesday|"
                                        r"wednesday|thursday|friday|saturday|sunday))|(?:what do (?:i|we) have|do (?:i|we) "
                                        r"have anything)(?: going on| on| planned| scheduled| on the calendar)? (?:for )?"
                                        r"(?:today|tomorrow|tonight|this week|next week|this weekend|(?:on |this |next )?"
                                        r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)))"
                                        r"\s*[?.!]*\s*$", re.I), True),
    ("set_hourly_rate", re.compile(r"^\s*(?:hey mia,? )?(?:(?:my|our) (?:hourly |labor |labour |shop )?rate is \$?\s?\d{1,4}"
                                   r"(?:\.\d{1,2})?\s*(?:dollars?|bucks)?\s*(?:an|per|a|/)\s*(?:hour|hr))\s*[?.!]*\s*$",
                                   re.I), True),
    ("money_moves", re.compile(r"^\s*(?:hey mia,? )?(?:what should (?:i|we) (?:work on|do)(?: today| this week)? to "
                               r"(?:make|earn) (?:more |some )?money|how (?:can|do|could|should) (?:i|we) (?:make|earn|bring in) (?:more|"
                               r"extra|some) (?:money|income|cash)|(?:ways|ideas) to (?:make|earn) (?:more |extra )?"
                               r"(?:money|income)|how (?:can|do|could|should) (?:i|we) (?:make|earn|bring in) (?:an? )?"
                               r"(?:extra|more|another) \$?\s?\d[\d,]*(?: dollars| bucks)?(?: (?:a|per|each) (?:month|"
                               r"week|year))?|"
                               # what to sell (a sweep, 2026-12-01: it went to the model)
                               r"what (?:can|could|should) (?:i|we) (?:make and )?sell(?: to (?:make|earn|bring in) (?:some |"
                               r"more |extra )?(?:money|cash|income))?(?: (?:this|next) (?:week|month))?)(?: (?:from|on|off|with) (?:the |my |our )?(?:homestead|farm|"
                               r"business|shop|land|place))?\s*[?.!]*\s*$", re.I), False),
    ("size_solar", re.compile(r"^\s*(?:hey mia,? )?(?:"
                              # a system's price (a whole-turn sweep, 2026-12-03: it went to the model)
                              r"(?:how much (?:does|would|will|do|is|are) (?:a |an )?|what (?:does|would|will) (?:a |an )?)"
                              r"(?:solar (?:system|setup|array|installation|install|power system)|solar panels? system|"
                              r"house'?s? solar)(?: cost)?(?: (?:for|on|to power|to run) (?:a |an |my |the |our )?(?:house|"
                              r"home|whole house|place))?(?: cost)?(?=[^a-z]*$)|"
                              # one appliance's panels (a sweep, 2026-12-02: these went to the model)
                              r"how (?:many solar panels|much solar(?: power)?|big (?:a )?solar (?:panel|system|setup)) "
                              r"(?:do (?:i|we) need |would (?:i|we) need )?(?:for|to run|to power) (?:a |an |my |the |our )?(?:chest |upright |deep |small |mini )?(?:freezer|fridge|refrigerator|well pump|cpap|incubator|heat lamp|sump pump|fish tank heater|(?:electric )?fence charger|aquaponics pumps?)|"
                              r"how much solar(?: power| panels?| capacity)? (?:do|would|will) (?:i|we) need|how (?:big|large) (?:a )?"
                              r"solar (?:system|array|setup) (?:do|would) (?:i|we) need|how many solar panels (?:do|would|"
                              r"will) (?:i|we) need|size (?:my|a) solar (?:system|array|setup)|"
                              # the room panels take (a sweep, 2026-12-01: "how many square feet of solar panels for
                              # 5 kw?" asked his power use)
                              r"(?=.*\bsolar\b)(?!.*\b(?:greenhouse|garden|shed|house|home|barn)\b)how (?:many square "
                              r"(?:feet|foot)|much (?:roof |ground )?(?:space|room|area)))\b.*$", re.I), True),
    # "what should I plant this month?" (the review, 2026-12-01): what's due now from his last frost; "this week" is
    # the garden week's, and a crop named goes to the model with its crop
    ("what_to_plant", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:can|should) (?:i|we) (?:plant|sow|be planting)(?: (?:right )?now|"
                                 r"| this month| in the garden(?: now| this month)?)|(?:should|can) (?:i|we) (?:plant|sow) "
                                 r"(?:anything )?(?:today|now|this week))\s*[?.!]*\s*$", re.I), False),
    # seed starting from his frost (the nineteenth sweep: the model had said "late February or early March")
    ("seed_starting", re.compile(r"^\s*(?:hey mia,? )?(?:when (?:do|should|can) (?:i|we) start (?:the |my |our )?(?:seeds|"
                                 r"seedlings|transplants)(?: indoors| inside)?|when (?:do|should) (?:i|we) start seeds "
                                 r"(?:indoors|inside)|what (?:seeds )?(?:do|should) (?:i|we) start (?:indoors|inside)(?: and "
                                 r"when)?|(?:my )?seed[- ]starting (?:dates|schedule|calendar)|"
                                 # the month asked (a sweep, 2026-12-03: it went to the model)
                                 r"what seeds (?:do|should|can) (?:i|we) (?:be )?start(?:ing)?(?: (?:indoors|inside))? "
                                 r"(?:this|next) (?:month|week))\s*[?.!]*\s*$", re.I), False),
    ("crop_rotation", re.compile(r"^(?!.*\bif\b)\s*(?:hey mia,? )?(?:(?:how (?:should|do)|should) (?:i|we) rotate (?:my |the |our )?(?:beds|crops|"
                                 r"garden)(?: next year)?|(?:plan |what about )?(?:my )?crop rotation|what should (?:go|i "
                                 r"(?:plant|grow)) in (?:each|my) beds? next year|can i (?:plant|grow|put) (?:\w+ ){1,2}where "
                                 r"(?:they|it|(?:the |my )?\w+(?: \w+)?) (?:were|was|grew)(?: last year)?|next year'?s beds)\s*[?.!]*\s*$", re.I), True),
    # "how much should I plant" whole or for food, a year, his people; never "how much should I grow my business" or
    # "how deep should I plant tomatoes" (the review, 2026-12-01)
    ("food_plan", re.compile(r"^\s*(?:hey mia,? )?(?:"
                             # a sweep, 2026-12-02: it went to the model
                             r"how much (?:space|room|garden space) (?:for|do (?:i|we) need for) (?:a |the |my )?family "
                             r"garden|how much (?:food )?should (?:i|we) (?:plant|grow)(?=\s*[?.!]*\s*$|"
                             r"\s+(?:to (?:feed|eat|last|live)|for (?:a |the |my |our )?(?:year|family|household|winter|"
                             r"\d+|\w+ (?:people|of us))|(?:this|next) year))|how (?:big|large) (?:a |of a )?garden "
                             r"(?:for|to feed)|how (?:big|large) "
                             r"(?:a|of a|should my) garden (?:do|would|should) (?:i|we) (?:need|have)|how much (?:garden|"
                             r"space) (?:do|would) (?:i|we) need|what should (?:i|we) (?:plant|grow) to feed|how (?:do|can) "
                             r"(?:i|we) grow (?:all|most|a year) of (?:our|my) (?:own )?food|(?:i|we)(?: (?:want|would like|plan|am going|"
                             r"are going|hope)|'d like|'d love|'m going|'re going) to grow (?:all|most) (?:of )?(?:our|my) "
                             r"(?:own )?(?:vegetables|veggies|veg|food|produce)|make (?:it|that) "
                             r"(?:my|our|a|into a|into my) garden plan)\b.*$", re.I), True),
    # "produce" for anyone, "make" only with the homestead as the subject: "what did I make this month?" is money
    ("homestead_production", re.compile(r"^\s*(?:hey mia,? )?(?:what (?:did|has|have) (?:the homestead|the farm|my homestead|"
                                        r"we|i|(?:my|the|our) (?:chickens|hens|flock|garden|animals)) produced?(?: this "
                                        r"month)?|what (?:did|has) (?:the homestead|the farm|my "
                                        r"homestead) (?:made|make)(?: this month)?|what(?:'s| has) the homestead "
                                        r"(?:produced|made)(?: this month)?|how(?:'s| is) (?:the homestead'?s?|our) "
                                        r"production)\s*[?.!]*\s*$", re.I), False),
    # an idea for homestead tech: her brainstorm in her own words, never the model's "I'll keep it" when nothing was
    # kept (a live check, 2026-12-01); only when her blocks answer it (the tool says when they don't)
    ("invention_ideas", re.compile(r"^\s*(?:hey mia,? )?(?:i(?:'ve| have)(?: got)? an idea (?:for|to)|here'?s an idea(?: for)?"
                                   r"|how (?:could|can|would|do) i (?:automate|auto-?water|build an automatic|make an "
                                   r"automatic))\s+.+$", re.I), True),
    ("invention_design", re.compile(r"^\s*(?:hey mia,? )?(?:how(?:'s| is| are) (?:my|the) .+ (?:doing|going|holding up)|"
                                    r"(?:how(?:'s| is) )?(?:my|the) invention\b.*|(?:show|tell) me (?:about )?my inventions?)"
                                    r"\s*[?.!]*\s*$", re.I), True),
)


_HOMESTEAD_HEALTH = re.compile(r"^\s*(?:how(?:'s| is) (?:the |my |our )?homestead(?: doing| holding up| looking| going)?|"
                               r"homestead (?:health|status|check)|how are we (?:doing|set) on supplies|"
                               r"how long (?:could|can|would|will) we (?:last|hold out|make it)(?: (?:here|at home|"
                               r"on what we have))?|how long (?:could|can|would|will) i (?:last|hold out|make it) "
                               r"(?:here|at home|on what (?:we|i) have)|how many days (?:could|can|will) we last)"
                               r"\s*[?.!]*\s*$", re.I)
_LEARNED_WEEK = re.compile(r"^\s*what(?: did you| have you|'ve you|'d you) learn(?:ed|t)? (?:(?:from|about) me )?"
                           r"(?:this|the) (?:past |last )?week(?: (?:from|about) me)?(?:,? mia)?\s*[?.!]*\s*$", re.I)
_HOBBIES = re.compile(r"^\s*(?:(?:how(?:'s| is| are)|hows) (?:my |the )?hobbies(?: and projects)?(?: going| coming along| "
                      r"doing)?(?: this month| lately| so far)?|how did my hobbies go this month|"
                      r"(?:my |the )?hobbies' progress|(?:my )?hobby progress|(?:my )?hobbies this month|"
                      r"what have i done for (?:fun|myself|my hobbies) this month)(?:,? mia)?\s*[?.!]*\s*$", re.I)
_MY_WEEK = re.compile(r"^\s*(?:(?:what(?:'s| is| does)|whats) (?:my|the) week (?:look(?:ing)? like|ahead(?: look like)?)|"
                      r"what(?:'s| is) (?:on|coming up|happening|due) (?:for )?this week|(?:my |the )?week ahead|"
                      r"what(?:'s| is) my week(?: (?:going to|gonna) look like)?)(?:,? mia)?\s*[?.!]*\s*$", re.I)
_WATCH_ASK = re.compile(r"^\s*(?:please |hey mia,? )?(?:(?:tell|let|warn|alert|ping) me(?: know)?|remind me) "
                        r"(?:(?:every|each) (?:morning|day|night|evening) )?(?:when(?:ever)?|if|once|every time|each time)"
                        r"\b", re.I)
_WATCHING = re.compile(r"^\s*what (?:are|r) you (?:watching|keeping an eye on)(?: for)?(?: for me)?\s*[?.!]*\s*$", re.I)
_TRIP_EVE = re.compile(r"^\s*(?:hey mia,? )?(?:what (?:do i need|should i (?:pack|bring)|do i (?:pack|bring))"
                       r"(?: (?:for|to pack for|to bring (?:on|for)|on) (?:my |the |tomorrow'?s |this )?(?:\w+ )?trip"
                       r"(?: tomorrow)?)?|am i (?:ready|packed) for (?:my |the |tomorrow'?s )?(?:\w+ )?trip(?: tomorrow)?|"
                       r"am i packed|before i go|what(?:'s| is) left to pack(?: for (?:my |the )?(?:\w+ )?trip)?)"
                       r"\s*[?.!]*\s*$", re.I)
_OUT_OF = re.compile(r"^\s*(?:hey mia,?\s+)?(?:(?:looks like|so|well|ugh),?\s+)?(?:we'?re|i'?m|we are|i am|we|i)\s+"
                     r"(?:all |completely |totally |almost |nearly )?(?:out of|ran out of|have run out of|are out of|"
                     r"are almost out of|almost ran out of)\s+([a-z][a-z' ,-]{1,40}?)\s*(?:again|now)?\s*[.!]*\s*$", re.I)
# The foods "we're out of ..." takes for the grocery list without asking (the Fable review: a deny-list let "out of
# the woods", "out of hope" and "out of diesel" through); anything else is the model's, unless it's already in his
# pantry or on his list.
_GROCERY_WORDS = frozenset(
    "milk eggs egg bread butter coffee tea sugar flour salt pepper rice pasta noodles cheese yogurt cereal oats oatmeal "
    "bacon sausage ham chicken beef pork turkey fish tuna beans lentils potatoes potato onions onion garlic carrots "
    "lettuce tomatoes tomato apples apple bananas banana oranges lemons limes berries grapes juice soda cream "
    "creamer honey syrup jam jelly peanut ketchup mustard mayo mayonnaise ranch dressing vinegar spices cinnamon "
    "vanilla yeast baking soda powder crackers cookies snacks popcorn tortillas buns bagels muffins broth "
    "soup sauce salsa pickles olives peas spinach broccoli cabbage celery peppers mushrooms avocados avocado "
    "toilet paper towels napkins dish soap detergent foil wrap trash diapers wipes shampoo toothpaste".split())
_NOT_GROCERIES = re.compile(r"^(?:the |a |an |my |our |here\b|this\b|that\b)|\b(?:feed|hope|reasons?|patience|time|"
                            r"options|ideas|energy|luck|money|cash|gas|fuel|diesel|propane|oil for|firewood|hay)\b", re.I)


def _groceries(context, said: str) -> bool:
    """Whether "out of" names groceries: every item a food or household word (`_GROCERY_WORDS`), or already in his
    pantry or on his grocery list; never an idiom or a supply that isn't bought at the store."""
    if _NOT_GROCERIES.search(said):
        return False
    items = [i.strip() for i in re.split(r",|\band\b", said) if i.strip()]
    kitchen = getattr(context, "kitchen", None)
    known = set()
    if kitchen is not None:
        try:
            known = {p.name.lower() for p in kitchen.all_pantry_items()} | \
                {g.name.lower() for g in kitchen.all_grocery_items()}
        except Exception:  # noqa: BLE001 - the food words alone then
            known = set()
    return bool(items) and all(i.lower() in known or set(i.lower().split()) <= _GROCERY_WORDS for i in items)
_REMEMBER_TALK = re.compile(r"^\s*(?:hey mia,? )?(?:do you |can you |did you )?remember what (?:i|we) (?:told you|said|"
                            r"talked about)(?: (?:yesterday|last night|last time|earlier|the other day))?\s*[?.!]*\s*$|"
                            r"^\s*what did (?:we talk about|i tell you)(?: (?:yesterday|last night|last time|earlier))?"
                            r"\s*[?.!]*\s*$", re.I)
_WORKOUT_TODAY = re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:a )?good workout(?: for)? today|what (?:should|do) i "
                             r"(?:work out|train|lift|hit|do at the gym)(?: today| tonight| tomorrow)?|what workout should i do"
                             r"(?: today| tonight| tomorrow)?|(?:give me |suggest )?a workout for (?:today|tomorrow)|what(?:'s| is) "
                             r"(?:my |the )?workout (?:for )?(?:today|tomorrow)|what(?:'s| is) (?:a )?good workout(?: for)? "
                             r"tomorrow)\s*[?.!]*\s*$", re.I)
_WOOD_NEXT = re.compile(r"^\s*(?:hey mia,? )?(?:what (?:woodworking )?project should i (?:do|build|make|try)(?: next)?"
                         r"(?: in the shop| in woodworking| with wood)?|what(?:'s| is) a good (?:first )?woodworking "
                         r"project|what should i build in (?:the|my) shop(?: next)?|(?:give me |any )?woodworking "
                         r"project ideas?|what woodworking project (?:should i|to) (?:do|build|make|try)(?: next)?)"
                         r"\s*[?.!]*\s*$", re.I)
_SPENT_PERIOD = re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:did|have) (?:i|we) (?:spend|spent)|what did (?:i|we) spend|"
                           r"what(?:'s| is| was) (?:my|our) (?:total )?spending)(?! on\b)(?! for\b)\b(?P<rest>[^?]*)"
                           r"\s*[?.!]*\s*$", re.I)
_BIGGEST_CATEGORY = re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is| was| are| were) (?:my|our) (?:biggest|largest|top|"
                               r"main) (?:expense|spending)(?: categor(?:y|ies))?|where (?:does|did) (?:all )?(?:my|our) "
                               r"money go|what (?:do|did) (?:i|we) spend the most on)(?P<rest>[^?]*?)\s*[?.!]*\s*$", re.I)
_SHOP_MADE = re.compile(r"^\s*(?:hey mia,? )?(?:(?:what|how much) did (?:i|we) make (?:from|at|with|off) (?:the |my "
                        r")?(?:shop|workshop|woodshop|business)|how much did (?:the|my) (?:shop|workshop|woodshop|"
                        r"business) make|what(?:'s| are| were) (?:the|my) shop'?s? (?:sales|revenue|profit)|"
                        # his sales said plainly (a whole-turn sweep, 2026-12-03: each went to the model)
                        r"how much (?:did|have) (?:i|we) sell|what did (?:i|we) sell|what(?:'s| is| are| were) (?:my|our) "
                        r"(?:sales|business doing|shop doing)|how(?:'s| is) (?:my|our|the) (?:shop|business) doing"
                        r"(?= (?:this|last) (?:week|month|year)))"  # with no period, the business's morning page
                        r"(?P<rest>[^?]*?)\s*[?.!]*\s*$", re.I)
_DEBT_FIRST = re.compile(r"^\s*(?:hey mia,? )?(?:(?:should|do) i pay (?:off |down )?(?:the |my )?[\w ]{2,30}? or (?:the |my )?"
                         r"[\w ]{2,30}? first|which (?:debt|one|loan|card) (?:should|do) i pay (?:off |down )?first|what "
                         r"should i pay (?:off |down )?first|which debt first)\s*[?.!]*\s*$", re.I)
_REMINDERS_LIST = re.compile(r"^\s*(?:hey mia,? )?(?:what (?:reminders|alarms) do i have|what are my reminders|(?:list|show)"
                             r" (?:me )?my reminders|what am i being reminded (?:of|about)|my reminders)\s*[?.!]*\s*$", re.I)
_REMINDER_CANCEL = re.compile(r"^\s*(?:hey mia,? )?(?:please )?(?:cancel|delete|remove|stop|turn off|kill|drop)\s+(?P<what>"
                              r"(?:all (?:of )?(?:my |the )?reminders|every reminder|(?:the |my )?[\w' -]{2,40}? "
                              r"(?:reminder|alarm)s?))\s*[.!]*\s*$", re.I)
# "cancel the dentist (appointment)": a calendar event of his whose title holds every word (the calendar conversation
# check, 2026-11-26: the model had said "That isn't available on this MIA"); only cancel, delete or remove
_EVENT_CANCEL = re.compile(r"^\s*(?:hey mia,? )?(?:please )?(?:cancel|delete|remove)\s+(?:the |my |that )?(?P<what>[\w' -]{2,40}?)"
                           r"(?P<kind>\s+(?:appointment|appt|event|meeting|visit))?(?:\s+(?:on\s+|for\s+)?(?P<day>today|"
                           r"tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday))?\s*[.!]*\s*$", re.I)
_GREETING = re.compile(r"^\s*(?:good (?:morning|afternoon|evening)|morning|hi|hello|hey|howdy|yo)(?:,? (?:mia|there))?"
                       r"\s*[.!]*\s*$", re.I)
_YESTERDAY = re.compile(r"^\s*(?:hey mia,? )?what (?:did|have) (?:i|we) (?:do|done|get done|got(?:ten)? done|accomplish(?:ed)?) "
                        r"(?P<when>yesterday|today|this week|last week)\s*[?.!]*\s*$", re.I)
_DUE_MONTH = re.compile(r"^\s*(?:hey mia,? )?what(?:'s| is| bills are| bills do i have| do i have) (?:due|coming due|"
                        r"coming up)(?: for)? (?:this month|the rest of the month|in the next (?:30|thirty) days|next "
                        r"month|this coming month)\s*[?.!]*\s*$|^\s*what bills are due (?:this month|the rest of the "
                        r"month)\s*[?.!]*\s*$|^\s*(?:hey mia,? )?(?:what bills (?:are|do i have) (?:still (?:due|left|"
                        r"unpaid)|left(?: to pay)?|unpaid)|what(?:'s| is) still (?:due|left to pay))(?: this month)?\s*[?.!]*\s*$",
                        re.I)  # "what bills are still due?" too (the money conversation check)
_NEED_FOR = re.compile(r"^\s*(?:hey mia,? )?what (?:do|would) (?:i|we) (?:still )?need (?:for|to make|to cook) (?:the |my |a "
                       r"|that )?(?P<dish>[\w' -]{2,40}?)\s*[?.!]*\s*$", re.I)
_THINKING_OF_BUILDING = re.compile(r"^\s*(?:hey mia,? )?(?:i'?m|i am|we'?re|we are) (?:thinking (?:about|of)|planning(?: on| to)?|"
                                   r"wanting to|going to|gonna) (?:build(?:ing)?|put(?:ting)? up) (?:a |an |some )?"
                                   r"(?P<what>[\w' -]{3,40}?)\s*[.!?]*\s*$", re.I)
_SAID_AS = {"stairs": "set of stairs", "steps": "set of steps", "shelving": "shelving unit", "shelves": "set of shelves",
            "compost": "compost bin", "stringer": "set of stair stringers"}
_AFFORD_ONCE = re.compile(r"^\s*(?:hey mia,? )?can (?:i|we) afford (?:to (?:spend|buy|get) )?(?:a |an )?\$\s?(?P<amount>\d[\d,]*"
                          r"(?:\.\d{1,2})?)(?!.*\b(?:(?:a|per|each|every) (?:week|month|year)|weekly|monthly|yearly|payments?|"
                          r"subscriptions?|rent)\b)(?:\s+(?!this month\b|right now\b|now\b|today\b|a month\b|monthly\b|"
                          r"per\b|each\b|every\b)(?:on (?:a |an )?)?[a-z][\w' -]{1,30}?)?(?:\s+(?:this month|right now|now|today))?\s*[?.!]*\s*$",
                          re.I)  # "a $300 chainsaw" too (the money conversation check); never a monthly cost
# "pay the electric bill", "I paid the electric bill", "mark the water bill paid": one of his bills marked paid
# (mark_bill_paid), only a bill of his by its whole name (the money conversation check: the model had once asked for
# the bill's amount to add it)
_BILL_PAID = re.compile(r"^\s*(?:hey mia,? )?(?:ok(?:ay)?,?\s+)?(?:please\s+)?(?:(?P<verb>(?:i\s+)?(?:just\s+)?paid|pay)\s+(?:the |my "
                        r"|our )?(?P<name>[\w&' -]{2,30}?)(?P<bill> bill)?|mark\s+(?:the |my |our )?(?P<name2>[\w&' -]{2,30}?)"
                        r"(?P<bill2> bill)?(?: as)? paid)(?: today| this month)?\s*[.!]*\s*$", re.I)


def _bill_said(bills, name: str, said_bill: bool):
    """Pure logic. The bill of his his words name: "the phone bill" is a bill named "Phone Bill" before one named
    "Phone"; the name alone otherwise (the Fable review)."""
    from core.assistant_tools import by_name

    if said_bill:
        return by_name(bills, name + " bill") or by_name(bills, name)
    return by_name(bills, name) or by_name(bills, name + " bill")


def _paid_this_time(bill, today):
    """Pure logic. The day it was paid when that payment is this time round's (within its period, or ever for a
    one-off), else None."""
    from datetime import date as _date

    period = {"weekly": 7, "biweekly": 14, "monthly": 31, "quarterly": 92, "yearly": 366}.get(
        str(getattr(bill, "recurrence", "") or "").lower())
    try:
        paid = _date.fromisoformat(str(getattr(bill, "last_paid_date", "") or "")[:10])
    except ValueError:
        return None
    return paid if period is None or 0 <= (today - paid).days < period else None
# "how much is left this month?": a money word or a money period said; a bare "how much is left?" is money only after
# her own money reply (core/her_asks), never after a feed or a loan question (the Fable review)
_MONEY_LEFT = re.compile(r"^\s*(?:hey mia,? )?(?:and\s+|so\s+|ok(?:ay)?,?\s+)?(?:how much money (?:is|do (?:i|we) have|have (?:i|we) "
                         r"got) left(?: over)?(?:\s+(?:this month|for the month|after (?:the |my |those )?bills|to spend))*|"
                         r"(?:how much (?:is|do (?:i|we) have|have (?:i|we) got) left(?: over)?|what(?:'s| is) left)(?:\s+(?:this "
                         r"month|for the month|after (?:the |my |those )?bills|to spend|in the budget))+)\s*[?.!]*\s*$", re.I)
_SIDE_HUSTLE = re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is| would be) a good side (?:hustle|business|gig|income)(?: for "
                          r"me)?|how (?:can|could) i (?:make|earn) (?:some )?(?:extra|side) (?:money|income|cash)|"
                          r"what (?:side hustle|side business) (?:should|could|can) i (?:do|start|try))\s*[?.!]*\s*$", re.I)
_STOP_REMINDING = re.compile(r"^\s*(?:hey mia,? )?(?:please )?(?:stop|quit|don'?t keep) reminding me (?:to|about|of) "
                             r"(?P<what>.+?)\s*[.!]*\s*$", re.I)
_TRACK_SPENDING = re.compile(r"^\s*(?:hey mia,? )?(?:can|could|will) you (?:track|log|watch|keep track of|record) (?:my |our )"
                             r"(?:spending|expenses|money|purchases)(?: automatically| for me| on your own)?\s*[?.!]*\s*$",
                             re.I)
_MORNING_ROUTINE = re.compile(r"^\s*(?:hey mia,? )?(?:can you )?(?:set up|make|build|create|start) (?:a |my )?(?:morning "
                              r"routine(?: for (?:my )?mornings?)?|routine for (?:my )?mornings?)\s*[?.!]*\s*$", re.I)
_WHEN_PAID = re.compile(r"^\s*(?:hey mia,? )?(?:when|whenever|every time) (?:i|we) get paid,? remind me to (?P<what>.+?)"
                        r"\s*[.!]*\s*$", re.I)
_MONTHLY_BILL = re.compile(r"^\s*(?:hey mia,? )?remind me (?:on the (?P<day1>first|1st|\d{1,2}(?:st|nd|rd|th)) of (?:every|"
                           r"each) month |every month |monthly )?to (?P<what>pay (?:the |my )?(?:rent|mortgage|[\w ]+? bill))"
                           r"(?: (?:every|each) month| monthly| on the (?P<day2>first|1st|\d{1,2}(?:st|nd|rd|th)))*"
                           r"\s*[.!]*\s*$", re.I)
_LAST_DONE = re.compile(r"^\s*(?:hey mia,? )?when (?:did|was) (?:i|we) last (?P<what>[\w' -]{3,50}?)\s*[?.!]*\s*$|"
                        r"^\s*(?:hey mia,? )?when was the last time (?:i|we) (?P<what2>[\w' -]{3,50}?)\s*[?.!]*\s*$", re.I)
# "remind me to feed the chickens at 6pm" and "remind me at 6 to feed the chickens": a time with no day, the alarm's
# (a sweep, 2026-12-03: these went to the model); "this evening" and "tonight" read with it
_AT_TIME = re.compile(r"^\s*(?:hey mia,? )?(?:please )?(?:can you |could you )?remind me (?:to (?P<what>.+?) at (?P<h>\d{1,2})"
                      r"(?::(?P<m>\d{2}))?\s*(?P<ap>am|pm|a\.m\.|p\.m\.)?(?: (?P<part>tonight|this (?:morning|afternoon|"
                      r"evening)))?|at (?P<h2>\d{1,2})(?::(?P<m2>\d{2}))?\s*(?P<ap2>am|pm|a\.m\.|p\.m\.)?(?: (?P<part2>"
                      r"tonight|this (?:morning|afternoon|evening)))?,? to (?P<what2>.+?))\s*[.!?]*\s*$", re.I)
# "add eggs and milk to my shopping list", "put eggs on the grocery list" (a sweep, 2026-12-03: the first went to the
# model, the second was kept as a thing done)
_ADD_GROCERY = re.compile(r"^\s*(?:hey mia,? )?(?:please )?(?:can you |could you )?(?:add|put) (?P<items>[\w ,'&.-]{2,80}?) "
                          r"(?:to|on|onto) (?:my|the|our) (?:shopping|grocery|groceries) list\s*[.!?]*\s*$", re.I)
# a timer, an alarm at a time, and a note said plainly (a whole-turn sweep, 2026-12-03: each went to the model)
_TIMER = re.compile(r"^\s*(?:hey mia,? )?(?:please )?(?:(?:set|start) (?:a |the |an? )?timer for (?P<spec>[\w .-]{1,25}?"
                    r"(?:minutes?|mins?|hours?|hrs?|seconds?|secs?))|(?:set|start) (?:a |an )?(?P<spec2>\d{1,3} "
                    r"(?:minutes?|mins?|hours?|hrs?)) timer)(?: for (?:the )?(?P<what>[a-z][a-z ]{1,30}?))?\s*[.!]*\s*$",
                    re.I)
_TIMER_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:(?:how (?:much time|long)(?: is)? (?:left|to go) on|how long until|when (?:does|"
                        r"will)) (?:the|my) (?:(?P<what>[a-z]+) )?timer(?: go off| (?:is )?done)?|(?P<stop>cancel|stop|turn "
                        r"off|clear|kill) (?:the|my) (?:(?P<what2>[a-z]+) )?timer)\s*[?.!]*\s*$", re.I)
_WAKE_AT = re.compile(r"^\s*(?:hey mia,? )?(?:please )?(?:set (?:an |my |the )?alarm (?:for|at)|wake me(?: up)? at|get me up "
                      r"at) (?P<h>\d{1,2})(?::(?P<m>\d\d))?\s*(?P<ap>a\.?m\.?|p\.?m\.?)?(?: (?:tomorrow|tomorrow "
                      r"morning|in the morning))?\s*[.!]*\s*$", re.I)
# a statement only (the review): never "note that down", a question, or something for her to write ("write down a
# recipe for bread", "jot down some ideas": the model's)
_NOTE_THAT = re.compile(r"^\s*(?:hey mia,? )?(?:please )?(?:(?:make a )?note that|take a note:|make a note:|(?:jot|write) "
                        r"down(?::| that))(?! (?:down|please|it|this|that)\s*[.!]*\s*$)(?! (?:an? |some |the |my )?(?:"
                        r"recipes?|ideas?|steps?|goals?|lists?|plans?|poems?|stor(?:y|ies)|letters?|instructions?|notes? "
                        r"(?:for|on|about))\b) (?P<what>[^?]{3,200}?)\s*[.!]*\s*$", re.I)


def _clock_of(hour: str, minute: str, half: str) -> str:
    """Pure logic. "6", "30", "am" as "06:30" (24-hour); with no am or pm said, a morning hour from 4 to 11 as is and
    the rest asked ("" when it doesn't read: 13 with "am", 0, a minute past 59)."""
    h, m = int(hour), int(minute or 0)
    if m > 59 or h > 23:
        return ""
    half = (half or "").replace(".", "").lower()
    if half:
        if not 1 <= h <= 12:
            return ""
        h = (0 if h == 12 else h) + (12 if half == "pm" else 0)
    elif not (4 <= h <= 11 or 13 <= h <= 23):
        return ""  # "at 2" reads two ways: the model asks
    return f"{h:02d}:{m:02d}"


_IN_A_WHILE = re.compile(r"^\s*(?:hey mia,? )?(?:please )?(?:can you |could you )?remind me in (?P<spec>[\w .-]{1,40}?"
                         r"(?:minutes?|mins?|hours?|hrs?|half an hour|a half hour|half hour|and a half)) to (?P<what>.+?)"
                         r"\s*[.!?]*\s*$", re.I)
_MOTIVATION = re.compile(r"^\s*(?:hey mia,? )?(?:i (?:really )?need (?:some )?motivation|motivate me|give me (?:some )?"
                         r"motivation|i'?m (?:feeling )?(?:so |really )?unmotivated|i can'?t get motivated|i have no "
                         r"motivation)(?: to (?P<task>(?:finish|work on|start|do|get to|tackle|build|clean) [\w' -]{2,40}?))?"
                         r"(?: today| right now)?\s*[.!?]*\s*$", re.I)
_VEHICLE_KIT = re.compile(r"\b(?:truck|car|vehicle|jeep|suv|van)(?:'s)? (?:emergency |winter |road(?:side)? |survival )?kit\b|"
                          r"\b(?:emergency|winter|road(?:side)?|survival) kit for (?:my |the |a )?(?:truck|car|vehicle|"
                          r"jeep|suv|van)\b|\bkeep in (?:my |the )?(?:truck|car|vehicle)\b", re.I)
_TEACH_SOMETHING = re.compile(r"^\s*(?:hey mia,? )?(?:teach me something(?: new| today| useful)?|(?:tell|show) me something "
                              r"(?:new|useful) to learn|what can i learn today|give me a lesson|teach me a skill)\s*[.!?]*\s*$",
                              re.I)
_MONTH_VS = re.compile(r"^\s*(?:hey mia,? )?(?=.*\b(?:spend|spent|spending)\b)(?!.*\b(?:income|earn\w*|made|make|saved?|"
                       r"save|time|hours?|minutes?|at|business|shop)\b)(?:did (?:i|we)|have (?:i|we) been|am i|"
                       r"are we|was i|were we|what did (?:i|we) spend|how does|how's|how is|compare|is|what's|my)\b"
                       r".{0,60}?(?:\bon (?P<cat>[\w&' -]{2,30}?)\s+)?(?:(?:so far )?this month\s+)?(?:than|vs\.?|"
                       r"versus|compared? (?:to|with)|against|and|to)\s+(?:i did\s+|what i spent\s+)?last month\s*[?.!]*\s*$|^\s*(?:hey mia,? )?"
                       r"(?:my )?(?P<cat2>[\w&' -]{2,30}?)(?: spending)? this month (?:vs\.?|versus|compared (?:to|with)) "
                       r"last month\s*[?.!]*\s*$", re.I)
# "what materials do I need for 5 birdhouses?", "how many cutting boards can I make with what I have?": his recipe
# against his stock (core/craft_recipes.say_needs, say_can_make; a sweep, 2026-12-03: each went to the model)
_RECIPE_NEEDS = re.compile(r"^\s*(?:hey mia,? )?what (?:materials|supplies|stuff|wood|lumber) (?:do|would|will) (?:i|we) need "
                           r"(?:for|to (?:make|build)) (?:(?P<n>\d{1,3}|a dozen|a couple(?: of)?|an?|one|two|three|four|five|six|"
                           r"seven|eight|nine|ten|eleven|twelve|fifteen|twenty) )?(?:(?P<b>batch(?:es)?|loads?|runs?) of )?"
                           r"(?!(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|"
                           r"fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|hundred|dozen|couple)"
                           r"\b)(?P<what>[a-z][a-z0-9' -]{1,40}?)\s*[?.!]*\s*$", re.I)  # a count it can't read is the model's
_RESTOCK_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:what (?:materials|supplies|lumber|wood|shop supplies)(?: am i| are we| do i| "
                          r"do we)? (?:low on|running low on|need to (?:re)?order|need to restock|need to buy more of)|"
                          r"what (?:do|should) (?:i|we) need to restock|(?:am i|are we) (?:low|running low) on (?:any )?"
                          r"(?:materials|supplies)|what(?:'s| is) low in the shop)\s*[?.!]*\s*$", re.I)
# "start a build of 3 birdhouses", "let's make 2 batches of hot honey": a craft.start card for his yes (a sweep,
# 2026-12-03: it went to the model); only a recipe of his
_BUILD_START = re.compile(r"^\s*(?:hey mia,? )?(?:(?:please )?(?:start|begin|set up|queue up) (?:a |the |an? new )?(?:build|batch|job) "
                          r"(?:of|for) |(?:let'?s|i'?m going to|i want to) (?:start )?(?:build|make) |start (?:building|"
                          r"making) )(?:(?P<n>\d{1,2}|a dozen|a couple(?: of)?|an?|one|two|three|four|five|six|seven|"
                          r"eight|nine|ten|eleven|twelve) )?(?:(?P<b>batch(?:es)?|runs?) of )?(?!(?:thirteen|fourteen|"
                          r"fifteen|twenty|thirty|forty|fifty|hundred|dozen|couple)\b)(?P<what>[a-z][a-z0-9' -]{1,40}?)"
                          r"(?: today| this week| now)?\s*[.!]?\s*$", re.I)
_CAN_MAKE = re.compile(r"^\s*(?:hey mia,? )?how many (?P<what>[a-z][a-z0-9' -]{1,40}?) can (?:i|we) (?:make|build)(?: (?:with|from) "
                       r"(?:what (?:i|we) (?:have|'ve got)|the (?:lumber|wood|materials|stuff|stock) (?:i|we) (?:have|'ve "
                       r"got))| right now| now)?\s*[?.!]*\s*$", re.I)
# "how many birdhouses have I sold (this year)?": that product's sales (money_periods.sold_of; a sweep, 2026-12-03)
_SOLD_HOW_MANY = re.compile(r"^\s*(?:hey mia,? )?how many (?P<what>[a-z][a-z' -]{1,40}?) (?:have|did) (?:i|we) (?:sold|sell)"
                            r"(?P<when>(?: (?:ever|so far|in total|altogether|all time))?(?: this (?:year|month|week)| last "
                            r"(?:year|month|week)| in (?:january|february|march|april|may|june|july|august|september|"
                            r"october|november|december)(?: \d{4})?)?)\s*[?.!]*\s*$", re.I)
_BEST_SELLER = re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is| are) selling (?:the )?(?:best|most)|"  # a sweep, 2026-12-03
                          r"what(?:'s| is| are) (?:my )?(?:best[- ]sell(?:ing|er)s?|top[- ]sell(?:ing|er)s?)"
                          r"(?: products?| items?)?|what (?:sells|sold) (?:the )?(?:best|most)|what did (?:i|we) sell (?:the )?most(?: "
                          r"of)?|which (?:of my )?products? (?:sells?|sold) "
                          r"(?:the )?(?:best|most))(?P<when> this (?:year|month|week)| last (?:year|month|week)| in (?:january|february|"
                          r"march|april|may|june|july|august|september|october|november|december)(?: \d{4})?)?"
                          r"\s*[?.!]*\s*$", re.I)
_HARDWARE_NEEDS = re.compile(r"^\s*(?:hey mia,? )?(?:what do (?:i|we) (?:need|have to get|need to (?:get|buy|pick up)) (?:from|at) "
                             r"(?:the )?(?:hardware store|lumber ?yard|lowe'?s|home depot|menards|tractor supply|farm store)|"
                             r"what (?:do|does) (?:i|we|my projects?) (?:still )?need (?:to buy )?for (?:my|our|the) projects?)"
                             r"\s*[?.!]*\s*$", re.I)
_OVERDUE = re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is| am i)|whats|is (?:there )?anything|anything|do i have anything) "
                      r"(?:overdue|past due|late|behind on)(?: (?:today|right now|now))?\s*[?.!]*\s*$|^\s*(?:show me |list )?"
                      r"(?:what'?s |everything )?overdue\s*[?.!]*\s*$", re.I)
# "I practiced for 30 minutes today", "practiced guitar for an hour": a session on his course (log_practice), before
# what-he-did's "Noted" took it (the guitar conversation check, 2026-11-26)
_PRACTICED = re.compile(r"^\s*(?:i\s+)?(?:just\s+)?(?:practiced|practised|played)(?:\s+(?:the\s+|my\s+)?(?P<what>(?!for\b)[a-z][\w' -]{1,25}?))?"
                        r"\s+(?:for\s+)?(?P<n>\d+(?:\.\d+)?|an?|half an?|one|two)\s*(?P<unit>minutes?|mins?|hours?|hrs?)"
                        r"(?:\s+on\s+(?P<on>[\w' -]{2,30}?))?(?:\s+(?:today|tonight|this morning|this evening))?\s*[.!]*\s*$",
                        re.I)
_STORM_READY = re.compile(r"^\s*(?:hey mia,? )?(?:(?:how (?:prepared|ready) am i|am i (?:prepared|ready)|are we (?:prepared|ready)|how "
                          r"(?:prepared|ready) are we) for|what (?:should|do|must) (?:i|we) (?:do|get ready|have ready|prep) "
                          r"(?:to get ready )?(?:before|for)|how (?:do|should|can) (?:i|we) (?:get ready|prepare|prep) for) "
                          r"(?:a |an |the )?(?:big |bad )?(?P<kind>(?:winter |ice |snow )?storm|snowstorm|"
                          r"thunderstorm|blizzard|ice storm|hurricane|tornado|power outage|outage)(?: this weekend| this week|"
                          r" tomorrow| tonight)?\s*[?.!]*\s*$|"
                          # "a storm is coming, what should I do to get ready?" (a sweep of homestead trouble, 2026-12-10)
                          r"^\s*(?:hey mia,? )?(?:there(?:'s| is) )?(?:a |an |the )?(?:big |bad )?(?P<coming>(?:winter |ice |snow )?"
                          r"storm|snowstorm|thunderstorm|blizzard|ice storm|hurricane)(?: is)? (?:coming|on (?:the|its) way|"
                          r"headed (?:our|my) way|forecast)(?: (?:this weekend|this week|tomorrow|tonight))?(?:,? (?:what "
                          r"(?:should|do|can) (?:i|we) do(?: to get ready)?|how (?:do|should) (?:i|we) (?:get ready|"
                          r"prepare)|get me ready))?\s*[?.!]*\s*$", re.I)
# a tornado warning now: shelter first (core/storm_ready.TORNADO_NOW; a sweep of homestead trouble, 2026-12-10)
_TORNADO_NOW = re.compile(r"^\s*(?:hey mia,? )?(?:(?:there(?:'s| is) |we have |we've got |we got )?(?:a |the )?tornado "
                          r"(?:warning|siren|sirens|emergency|is coming|coming|on the ground|headed (?:our|my|this) way)|"
                          r"the (?:tornado )?sirens? (?:are|is) (?:going off|sounding|on))(?:,? (?:what (?:do|should) "
                          r"(?:i|we) do|help))?\s*[?.!]*\s*$", re.I)
_CUT_BACK = re.compile(r"^\s*(?:hey mia,? )?(?:so\s+|ok(?:ay)?,?\s+)?(?:where|what) (?:can|could|should) (?:i|we) (?:(?:cut back|spend "
                       r"less|save money)(?: on| back on)?(?: spending| money)?|(?:cut|trim)(?: back)? (?:on )?(?:spending|"
                       r"money|costs|expenses))(?: this month)?\s*[?.!]*\s*$|"
                       r"^\s*(?:hey mia,? )?(?:help me )?(?:cut back|spend less)(?: on spending)?\s*[?.!]*\s*$|"
                       # a whole-turn sweep, 2026-12-03: it went to the model
                       r"^\s*(?:hey mia,? )?how (?:can|could|do|should) (?:i|we) (?:cut|reduce|lower|trim)(?: back)?(?: on)? "
                       r"(?:my |our )?(?:spending|expenses|costs|bills)\s*[?.!]*\s*$", re.I)
# "the tenant paid $1800 today", "rent came in, $1,800": rent on his one rental (record_rental_income), the property
# named when he has several (the rentals conversation check, 2026-11-26: "I don't have a property called 'the tenant'")
_RENT_IN = re.compile(r"^\s*(?:hey mia,? )?(?:(?:the |my |our )?(?:tenants?|renters?)(?: (?:at|in|on) (?P<prop>[\w' .-]{2,40}?))? "
                      r"(?:just )?paid(?: me| us)?(?: the)?(?: rent)?(?: of)?|(?:the )?rent (?:came in|is in)(?: "
                      r"(?:at|for|on) (?P<prop2>[\w' .-]{2,40}?))?,?(?: for| at)?|(?:i |we )?got (?:the )?rent(?: (?:for|from) "
                      r"(?P<prop3>[\w' .-]{2,40}?))?,?(?: of)?)\s*\$\s?(?P<amt>\d[\d,]*(?:\.\d{1,2})?)(?: (?:in )?rent)?"
                      r"(?: (?:today|this month|just now))?\s*[.!]*\s*$", re.I)
_DUE_TODAY = re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is)|whats|what do i have) due (?:today|for today)\s*[?.!]*\s*$|"
                        r"^\s*(?:hey mia,? )?what(?:'s| is) (?:on )?(?:my )?(?:list|plate) (?:for )?today\s*[?.!]*\s*$", re.I)
_REPORTS_LIST = re.compile(r"^\s*(?:hey mia,? )?(?:(?:what|which) (?:reports|updates) (?:do|will) you (?:send|give) me|what (?:are )?"
                           r"my (?:standing |scheduled )?reports|what do you (?:send|tell) me on a schedule|list my "
                           r"(?:standing |scheduled )?reports)\s*[?.!]*\s*$", re.I)
_REPORTS_STOP = re.compile(r"^\s*(?:hey mia,? )?(?:ok(?:ay)?,?\s+)?(?:please\s+)?(?:stop|cancel|drop|turn off) (?:the |my |that )?"
                           r"(?:(?:daily|morning|evening|weekly|monthly|monday|tuesday|wednesday|thursday|friday|saturday|"
                           r"sunday|money|due|spending|week)\s+)+(?:one|report|update)s?(?: you send me)?\s*[.!]*\s*$", re.I)
_PROJECT_COST = re.compile(r"^\s*(?:hey mia,? )?(?:what|how much) (?:has|have|did) (?:the |my |our )?(?P<p>[\w' -]{2,40}?) "
                           r"(?:project |build )?cost (?:me|us)(?: so far| in all| in total| altogether)?\s*[?.!]*\s*$|"
                           r"^\s*(?:hey mia,? )?(?:what(?:'s| is) the )?(?:whole|total|full|true) cost of (?:the |my |our )?"
                           r"(?P<q>[\w' -]{2,40}?)(?: project| build)?(?: so far)?\s*[?.!]*\s*$", re.I)
_PROJECT_COMING = re.compile(r"^\s*(?:hey mia,? )?(?:how(?:'s| is| are) (?:the |my |our )?(?P<a>[\w' -]{2,40}?) "
                             r"(?:coming(?: along)?|going|doing|looking|progressing)|how far along (?:is|am i (?:on|with)) "
                             r"(?:the |my |our )?(?P<b>[\w' -]{2,40}?)|where (?:am i|are we|do i stand) (?:on|with) (?:the |my "
                             r"|our )?(?P<c>[\w' -]{2,40}?)|(?:what's the |give me the )?status (?:of|on) (?:the |my |our )?"
                             r"(?P<d>[\w' -]{2,40}?))(?: project)?\s*[?.!]*\s*$", re.I)
_HOMESTEAD_MONTH = re.compile(r"^\s*(?:hey mia,? )?(?:what should (?:i|we) (?:be )?(?:doing|do|work on)|what(?:'s| is) there to "
                              r"do|what needs doing|what are the chores) (?:on|around) (?:the |my |our )?(?:homestead|farm|"
                              r"place|land|property)(?: this month| in (?P<month>january|february|march|april|may|june|july|"
                              r"august|september|october|november|december))?\s*[?.!]*\s*$|^\s*(?:hey mia,? )?(?:homestead|farm) "
                              r"(?:chores|jobs|tasks|work) (?:for )?this month\s*[?.!]*\s*$|"
                              # the garden or yard too, only with the month said: "this week" is the garden week's
                              r"^\s*(?:hey mia,? )?(?:what should (?:i|we) (?:be )?(?:doing|do|work on)|what(?:'s| is) there "
                              r"to do|what needs doing) in (?:the |my |our )?(?:garden|yard)(?: this month| in "
                              r"(?P<month2>january|february|march|april|may|june|july|august|september|october|november|"
                              r"december))\s*[?.!]*\s*$|"
                              # a season said (a sweep, 2026-12-02: "what should I do on the homestead in winter?" and
                              # "what needs doing before winter?" went to the model)
                              # the homestead named, except "what needs doing" and "get done before" (the review: a bare
                              # "what should I do this summer?" may be a vacation or a workout)
                              r"^\s*(?:hey mia,? )?(?:(?:(?:what should (?:i|we) (?:be )?(?:doing|do|work on)|what(?:'s| is) "
                              r"there to do|what are the chores) (?:on|around) (?:the |my |our )?(?:homestead|farm|place|land|"
                              r"property)|what needs doing(?: (?:on|around) (?:the |my |our )?(?:homestead|farm|place|land|"
                              r"property))?|what should (?:i|we) get done(?: (?:on|around) (?:the |my |our )?(?:homestead|farm|"
                              r"place|land|property))?) (?:in|for|before|this) (?P<season>winter|spring|summer|fall|autumn)|"
                              r"how (?:do|should|can) (?:i|we) (?:get|ready) (?:the |my |our )?(?:homestead|farm|place|land|"
                              r"property) (?:ready )?for (?P<season2>winter|spring|summer|fall))\s*[?.!]*\s*$", re.I)
_SEASON_MONTH = {"winter": "december", "spring": "april", "summer": "july", "fall": "october", "autumn": "october"}
# the month before a season, for "before winter" and "ready for spring" (the review: only winter's had been)
_BEFORE_MONTH = {"winter": "october", "spring": "march", "summer": "may", "fall": "august", "autumn": "august"}
_IN_SEASON = {"winter": (12, 1, 2), "spring": (3, 4, 5), "summer": (6, 7, 8), "fall": (9, 10, 11), "autumn": (9, 10, 11)}
_MONEY_PULSE = re.compile(r"^\s*(?:(?:give me |what's |what is )?(?:my |the )?(?:money pulse|weekly money check)|"
                          r"how(?:'s| is) (?:my )?money (?:this week|(?:looking|doing)(?: this week)?)|"
                          r"how(?:'s| is) my money this week looking|how are my finances this week|how am i doing "
                          r"(?:on|with) money this week)\s*[?.!]*\s*$", re.I)


def _run_own(context, name: str, arguments: dict):
    """Runs one of her tools for a code route, or None when it isn't on this MIA or fails (the model then answers)."""
    actions = getattr(context, "assistant_actions", None)
    if actions is None or name not in getattr(actions, "_actions", {name: 1}):
        return None
    try:
        return actions.execute(context, name, arguments)
    except Exception:
        log.exception("Couldn't run %s", name)
        return None


_COMMAND_FIRST = re.compile(r"^\s*(?:hey mia,?\s+)?(?:please\s+)?(?:remind|add|log|put|note|write|save|keep track|record|"
                            r"schedule|make a note|i (?:put|added|bought|got|did|packed|need to)|we (?:put|added|bought))\b",
                            re.I)  # a command or a statement, never a question to answer (the cross-route review)


_DAYS_RE = "monday|tuesday|wednesday|thursday|friday|saturday|sunday"
_PART_TIMES = {"morning": "8am", "afternoon": "2pm", "evening": "6pm", "night": "8pm"}


def reshaped(prompt: str) -> str:
    """Pure logic. A sentence put in the shape her routes read, its meaning kept (the cross-route review,
    2026-11-26): a greeting before a question set aside ("good morning, what's my week look like?" is the question);
    the weekday first ("every Monday remind me to ...") and a part of the day after it ("every Saturday morning")
    read as "remind me every Saturday to ... at 8am", a bare hour kept in its part of the day (`_with_part`)."""
    said = prompt or ""
    greeted = re.match(r"^\s*(?:good (?:morning|afternoon|evening)|hi|hello|hey|morning)(?:,? mia)?\s*[,!.]+\s*(?P<rest>\S.{5,})$",
                       said, re.I)
    if greeted:
        said = greeted.group("rest")
    first = re.match(rf"^\s*(?:hey mia,?\s+)?(?:every|each) ({_DAYS_RE})s?(?: (morning|afternoon|evening|night))?,?\s+"
                     r"remind me to\s+(.+?)\s*[.!]?\s*$", said, re.I)
    if first:
        return f"Remind me every {first.group(1)} to {_with_part(first.group(3), first.group(2))}"
    part = re.match(rf"^\s*(?:hey mia,?\s+)?(?:please\s+)?remind me every ({_DAYS_RE}) (morning|afternoon|evening|night)\s+to\s+"
                    r"(.+?)\s*[.!]?\s*$", said, re.I)
    if part:
        return f"Remind me every {part.group(1)} to {_with_part(part.group(3), part.group(2))}"
    return said


def _with_part(task: str, part: str) -> str:
    """Pure logic. A task with its part of the day as a time: its default ("at 8am") when it names no hour, or its
    bare hour made the afternoon's or the evening's ("at 7" on an evening is 7pm); a task with "at noon" or an hour with
    am or pm as it is (the Fable review, 2026-11-26)."""
    if not part:
        return task
    part = part.lower()
    if re.search(r"\bat (?:noon|midnight|\d{1,2}(?::\d{2})?\s*(?:am|pm|a\.m\.|p\.m\.))\b", task, re.I):
        return task
    bare = re.search(r"\bat (\d{1,2})(:\d{2})?\s*$", task)
    if bare:
        hour = int(bare.group(1))
        ampm = "am" if part == "morning" or (part == "night" and hour == 12) else "pm"
        return task[:bare.start()] + f"at {hour}{bare.group(2) or ''}{ampm}"
    return f"{task} at {_PART_TIMES[part]}"


def _own_tool_reply(context, prompt: str):
    """The homestead's own read-only answers by the words that are their question (the live sweep, 2026-11-25: "why
    aren't my hens laying?" was asked about stress, "how much feed do I have left?" asked what feed, "should I water
    the garden?" said there was no garden, and "how do I can tomatoes?" got back "How to can tomatoes."):
    why_hens_not_laying, should_i_water, get_eggs (its feed runway) and canning_time; and what she may do on her own,
    a time with no day ("remind me to feed the chickens at 6pm": core/reminders_view.at_time) and a list's items read
    from his words into add_grocery_item ("add milk and eggs to my shopping list", a sweep of 2026-12-03),
    her grants (list_grants). "How's the homestead?" is its days in one line (core/homestead_health), "how's my
    money this week?" its pulse (core/money_pulse), "what did you learn this week?" the week's learning
    (core/learned_week), "how should I rotate my beds next year?" (core/crop_rotation, a crop's rule for "can I plant
    tomatoes where they were last year?"), "how big a garden do I need for 4 people?" and "make it my garden plan"
    (core/food_plan), "what did the homestead produce this month?" (core/production; "what did I make" is money,
    never this), "how's my bed waterer doing?" (an invention's live panel), "teach me about off grid solar" her course
    started with his words (`_TEACH_ABOUT`), "I have an idea for a self-watering planter" her brainstorm (only when one
    of her blocks answers it: a birthday party is the model's), "what can I sell at the farmers market?"
    (core/market_offer), "what's the most profitable thing I make?" (earnings_per_hour), "is the homestead paying for
    itself?" (core/production.paying), "how do I make more money from the homestead?" (core/money_moves), "how much
    solar do I need?" (size_solar), "how are my hobbies going?" this month across them (core/hobby_progress), "what does
    my week look like?" the week with its look-ahead (get_week); a sentence that opens as a command or a statement
    ("remind me to ...", "add ...", "I put ...": `_COMMAND_FIRST`) never gets her own tools' answers or the vehicle's
    kit, except the maker business's own whole-sentence commands ("log 3 hours on the business today"); the maker's
    everyday sentences (core/maker_said: a hold, a day's sales, posts, hours, requests, events) come before the rest, and "should I pay X or Y first?" only when X and Y are two of his debts (the cross-route review); "we're out of milk" the grocery list
    (add_grocery_item, never the pantry; only for groceries: food and household words, or what's in
    his pantry or on his list, never "out of the woods", "out of hope" or "out of diesel": `_groceries`), "do you remember what I told
    you yesterday?" her record of it (list_past_conversations), "what's a good workout for today?" (or tomorrow) his own next
    workout (core/workout_today), "what woodworking project should I do next?" his next piece
    (core/woodworking.next_project; "build next ... shop", the business's, stays make_next's), "how much did I
    spend last month?", "my biggest expense category this year" and "what did I make from the shop this month?"
    (core/money_periods; only when what follows is a period: "at Costco last month" is the model's), "can I afford a
    $500 purchase this month?" this month's records against it (core/money_periods.afford; a monthly cost is the
    afford plan's), "should I pay
    off the card or the truck first?" his own debts compared (get_debt_payoff_plan), his reminders listed and one
    cancelled by its words (never all on one sentence), "good morning" back in kind with the day, and "what did I do
    yesterday?" (or today, this week, or last week: sweeps 165 and 167) (core/reminders_view), his hens counted or when they came
    (core/flock.hens_said), one crop's year or planting (core/harvest_log.crop_said), "what did I sell last week?" the
    period's sales (core/money_periods.sold_in), and last, after every other route, a build's materials, lumber,
    tools or progress (core/build_questions), his hay (core/hay_said) and one thing in his pantry (core/pantry_said), "what's due this month?" to the month's end, overdue first
    (core/assistant_today_actions.due_through), and the automation asks she can't or mustn't claim (core/reminders_view:
    "stop reminding me to ..." only stops one that's there, "when did I last change the oil?" from his maintenance
    record (or his history: "when did I last work out?"), "remind me in 2 hours to ..." (or "an hour and a half") with the clock worked out, spending tracked automatically, a morning routine,
    "when I get paid remind me", rent reminded as a bill only when said monthly), a report on a schedule kept only
    when her code answers its question (core/standing_reports), "I'm thinking about building a chicken coop" what she can work
    out for it (core/build_calcs's structures, only one named on its own and with no size said), "I need motivation (to finish the shed)" his own reasons and one small step (core/motivation), "teach me
    something" a lesson from her own courses (core/teach_something), "did I spend more this month than last month?" the
    months side by side (core/money_periods.compare), "what's my best-selling product?" by units sold
    (core/money_periods.best_sellers; one product's, `_SOLD_HOW_MANY`: money_periods.sold_of), his recipe against
    his stock (`_RECIPE_NEEDS`, `_CAN_MAKE`: core/craft_recipes.say_needs, say_can_make; a count in words to twenty,
    "batches of", a count it can't read the model's; "start a build of 3 birdhouses", `_BUILD_START`: a craft.start
    card for his yes; "what materials am I low on?", `_RESTOCK_ASK`: material_manager.say_restock), "what do I need
    from the hardware store?" his
    projects' open needs (never a guess from his expenses), "I caught a 3 pound bass at the pond" one catch, as said (core/catch_actions.parse), "how much is left this month?" the month's records after what's due (core/money_periods.afford), "I paid the
    electric bill" that bill of his marked paid (mark_bill_paid; never twice for one time round, and "pay the electric
    bill" is what's due and how to mark it, since she pays nothing),
    "where can I cut back?" his chosen spending against
    his usual and his recurring bills (core/money_periods.cut_back), "how prepared am I for a winter storm?" (or "a storm
    is coming, what should I do?") the checklist from his records (core/storm_ready.ready_for), "there's a tornado
    warning" shelter now (core/storm_ready.TORNADO_NOW), "cancel the dentist appointment" that event of his, or a question first (core/reminders_view.cancel_event), "I practiced for 30 minutes today" a session on
    his
    course (log_practice: the course named whole, never "guitar hero"; unnamed only as "practiced", never a day or a
    game), "the tenant paid $1800 today" rent on his rental or investment property (record_rental_income; never his own rent,
    never the same payment twice), "what's due today?" today's things then the overdue (core/today.due_today_said), "what reports do you send
    me?" and "stop the Sunday one" her standing reports (core/standing_reports), "what would a 24 by 32 house cost to build?" its materials priced by phase (core/build_cost), "how are my savings goals?" a month and a paycheck for each (core/savings_goals), "plan my paycheck" its
    bills, budgets, goals and what's free (core/paycheck_plan), "price the 24 by 32 house at Lowe's" a store's prices
    read by her browser (core/store_prices), "what's next on the house?" and "can I pour Thursday?" the build's
    order and the weather each phase needs (core/build_sequence), "what's overdue?"
    everything
    overdue on his list
    (core/today.overdue_said), "what has the shed cost me?" its money and hours
    (core/project_status.whole_cost), or a machine's costs ("the truck": get_tool_costs), "how's the shed coming along?" that project's picture
    (core/project_status, only for a project his words name whole), "what should I be doing on the homestead this
    month?" (or "in march", or a season on the homestead: "in winter" its month, "before spring" the month before it,
    "already here" said when it is) that month's items and the
    season's usual work (core/homestead_year.this_month), "what should be in my truck's
    emergency kit?" Ready.gov's car kit against his records (core/ready_kit.say_vehicle), "what's a good side
    hustle for me?" from what he already sells,
    keeps and owns (core/side_hustle), "what do I need for the chili?" a saved recipe's missing
    ingredients (core/assistant_domain_actions.needs_for; anything not a recipe of his is the model's), "tell me when..." a watch from his whole sentence
    when core/condition_watch can read it (watch_condition) and "what are you watching?" every watch (list_watches),
    "what do I need for my trip?" tomorrow's trip before he goes (core/trip_eve), and "send an invoice to Sarah" her
    order's invoice card (`_INVOICE_TO`: draft_invoice, only drafted for his press), "should I buy or build a chicken
    coop?" her build's cost against a bought one (`_BUY_OR_BUILD`: core/assistant_plan_actions.buy_or_build), and
    "when is Mike's order due?" a customer of his open orders (`_ORDER_DUE`: list_orders, only for a name in his
    business book, as the invoice is), "how much does Mike owe me?" (`_IOU_ASK`: core/iou_book.say), "add an order
    for 2 birdhouses for Mike" or "Mike ordered a bench" (a customer of his: `_ORDER_ADD`,
    `_ORDER_ORDERED`: add_order, which asks
    for a customer he doesn't have and a price it can't read) and "mark Mike's order done" (`_ORDER_MARK`:
    order_status, only for a customer of his; "done" and "finished" are Ready, made but not handed over), and
    "what's the next step on the shed?" (`_PROJECT_NEXT`: core/project_manager.next_step, only a project of his),
    "add fix the gate to my list" a mission (`_JOB_ADD`: add_mission, DEC-0300; a job said with its verb only), and
    a timer, an alarm at a time and a note said plainly (`_TIMER`: an alarm that far ahead; `_WAKE_AT`: add_alarm at
    `_clock_of`'s time; seconds in a timer the model's; a timer's time left or cancelled, `_TIMER_ASK`; `_NOTE_THAT`: add_note, a statement only, never a recipe
    or ideas for her to write; a project's next step never by a money word, "my truck loan"). Which of `_OWN_TOOLS` answers is `_own_tool_for`'s (each route's own gate in one place). None otherwise."""
    said = prompt.replace("’", "'")
    if _HOMESTEAD_HEALTH.match(said):  # "how's the homestead?": its days in one line (core/homestead_health)
        from core import homestead_health

        try:
            return homestead_health.line(context)
        except Exception:
            log.exception("Couldn't say the homestead's health")
            return None
    if _LEARNED_WEEK.match(said):  # "what did you learn this week?" (core/learned_week)
        from core import learned_week

        try:
            return learned_week.say(context)
        except Exception:
            log.exception("Couldn't say what she learned this week")
            return None
    if _HOBBIES.match(said):  # "how are my hobbies going?": this month across them (core/hobby_progress)
        from core import hobby_progress

        try:
            return hobby_progress.say(context)
        except Exception:
            log.exception("Couldn't say the hobbies' progress")
            return None
    from core import standing_reports

    report = standing_reports.parse(said)
    if report is not None and standing_reports.answer(context, report["question"]) is not None:
        # "every Sunday tell me what's due this week": kept from his words, only when her code answers it (never "every
        # morning tell me the weather and my day", the morning briefing's, nor "tell me a story every night")
        kept = _run_own(context, "keep_standing_report", {"question": said})
        if kept:
            return kept
    if _WATCH_ASK.match(said) or _WATCHING.match(said):  # "tell me when...": a watch read from his whole sentence
        from core import condition_watch                  # (core/condition_watch), never the model's few words
        from core.weather import unit_for

        actions = getattr(context, "assistant_actions", None)
        if _WATCHING.match(said):
            name = "list_watches"
        elif condition_watch.parse(said, celsius=unit_for(context) == "celsius") is not None:
            name = "watch_condition"
        else:
            name = ""
        if name and actions is not None and name in getattr(actions, "_actions", {name: 1}):
            try:
                return actions.execute(context, name, {"question": said} if name == "watch_condition" else {})
            except Exception:
                log.exception("Couldn't run %s", name)
                return None
    if _TRIP_EVE.match(said) and re.search(r"\btrip\b|\bpack|\bbefore i go\b", said, re.I):  # "what do I need for my trip?": tomorrow's trip, before he goes (core/trip_eve)
        from core import trip_eve

        try:
            return trip_eve.say(context)
        except Exception:
            log.exception("Couldn't say the trip's list")
            return None
    out = _OUT_OF.match(said)
    if out and _groceries(context, out.group(1).strip()):  # "we're out of milk": the grocery list, never the pantry
        return _run_own(context, "add_grocery_item", {"items": out.group(1).strip(), "question": said})
    if _REMEMBER_TALK.match(said):  # "do you remember what I told you yesterday?": her own record of it
        return _run_own(context, "list_past_conversations", {"question": said})
    low = said.lower()
    paid_bill = _BILL_PAID.match(said)
    budget = getattr(context, "budget", None)
    if paid_bill and budget is not None and hasattr(budget, "all_bills") and not re.search(r"\$|\d", said):
        from datetime import date as _date

        try:
            name = paid_bill.group("name") or paid_bill.group("name2")
            bill = _bill_said(budget.all_bills(), name, bool(paid_bill.group("bill") or paid_bill.group("bill2")))
            if bill is not None:
                already = _paid_this_time(bill, _date.today())
                if already is not None:  # never a second payment for the same time round (the Fable review)
                    return f"{bill.name} is already marked paid ({already:%B} {already.day})."
                if (paid_bill.group("verb") or "").lower().strip() == "pay":  # MIA pays nothing: say what's due
                    from core.region import money

                    amount = float(getattr(bill, "amount", 0) or 0)
                    return (f"I can't pay it for you, but I can keep track: {bill.name}"
                            + (f" is {money(amount)}" if amount else "") + ". Once it's paid, say \"I paid the "
                            f"{bill.name.lower().replace(' bill', '')} bill\" and I'll mark it.")
                return context.assistant_actions.execute(context, "mark_bill_paid", {"name": bill.name})
        except Exception:
            log.exception("Couldn't mark the bill paid")
    if _MONEY_LEFT.match(said):  # "how much is left this month?": the month's records (core/money_periods.afford)
        from core import money_periods

        try:
            return money_periods.afford(context, None)
        except Exception:
            log.exception("Couldn't say what's left this month")
            return None
    once = _AFFORD_ONCE.match(said)
    if once:  # "can I afford a $500 purchase this month?": this month's records against it (core/money_periods)
        from core import money_periods

        try:
            return money_periods.afford(context, float(once.group("amount").replace(",", "")))
        except Exception:
            log.exception("Couldn't say whether it's affordable")
            return None
    from core import money_periods as _mp

    sold_when = _mp.SOLD_ASK.match(said)
    if sold_when:  # "what did I sell at the market last week?": the period's sales what sold, before the shop's totals
        # (money_periods.sold_in, sweep 165)
        try:
            return _mp.sold_in(context, sold_when.group("when"))
        except Exception:
            log.exception("Couldn't list the period's sales")
            return None
    asked = _SHOP_MADE.match(said) or _BIGGEST_CATEGORY.match(said) or _SPENT_PERIOD.match(said)
    if asked:  # money over a period (core/money_periods), only when what follows is a period
        from core import money_periods

        try:
            if money_periods.only_period(asked.group("rest")):
                if asked.re is _SHOP_MADE:
                    return money_periods.shop_made(context, said)
                if asked.re is _BIGGEST_CATEGORY:
                    return money_periods.biggest(context, said)
                answer = money_periods.spent(context, asked.group("rest"))
                if answer:
                    return answer
        except Exception:
            log.exception("Couldn't say the money for that period")
            return None
    debt_or = _DEBT_FIRST.match(said) and re.search(r"\bor\b", said)
    if debt_or:  # "the electric bill or buy feed first?" names no two debts: the model's
        try:
            from core.assistant_domain_actions import _debts_named

            ranked = context.budget.debt_payoff_priority()
            if len(_debts_named(ranked, said)) != 2:
                debt_or = None
        except Exception:  # noqa: BLE001
            debt_or = None
        if debt_or is None:
            debt_or = False
    if _DEBT_FIRST.match(said) and debt_or is not False:  # "should I pay off the card or the truck first?"
        found = _run_own(context, "get_debt_payoff_plan", {"question": said})
        if found:
            return found
    from core import flock as _flock, harvest_log as _harvest_log

    if _flock.HENS_ASK.match(said) or _harvest_log.CROP_YEAR_ASK.match(said) or _harvest_log.PLANTED_ASK.match(said):
        # his hens counted or their age (core/flock.hens_said), one crop's year or planting (core/harvest_log.crop_said):
        # sweep 165, 2026-12-07, each had gone to the model
        try:
            found = _flock.hens_said(context, said) or _harvest_log.crop_said(context, said)
        except Exception:  # noqa: BLE001 - the model answers instead
            log.exception("Couldn't answer about the hens or a crop")
            found = None
        if found:
            return found
    stopping = _REMINDER_CANCEL.match(said)
    if stopping and re.match(r"\s*(?:hey mia,? )?(?:please )?(?:turn off|stop|kill)\b", said, re.I) and \
            re.search(r"\balarms?\b", stopping.group("what"), re.I):
        stopping = None  # "turn off the wake up alarm" while it rings is silencing it, never deleting it
    if _REMINDERS_LIST.match(said) or stopping or _GREETING.match(said) or _YESTERDAY.match(said):
        # his reminders, a greeting, yesterday (core/reminders_view)
        from core import reminders_view

        try:
            if _REMINDERS_LIST.match(said):
                return reminders_view.listing(context)
            if _GREETING.match(said):
                return reminders_view.greeting(context, said)
            asked = _YESTERDAY.match(said)
            if asked:  # yesterday, this week or last week (sweep 165)
                when = asked.group("when").lower()
                if when == "yesterday":
                    return reminders_view.yesterday(context)
                if when == "today":  # sweep 167
                    return reminders_view.today(context)
                return reminders_view.week(context, last=when == "last week")
            found = reminders_view.cancel(context, stopping.group("what"))
            if found:
                return found
            return reminders_view.stop_reminding(context, stopping.group("what"))  # never a claim it stopped
        except Exception:
            log.exception("Couldn't answer about reminders")
            return None
    cancelling = _EVENT_CANCEL.match(said) if stopping is None else None
    if cancelling and not re.search(r"\b(?:reminders?|alarms?|subscriptions?|orders?|plans?|projects?|reports?)\b",
                                    cancelling.group("what"), re.I):
        from core import reminders_view

        try:
            found = reminders_view.cancel_event(context, cancelling.group("what"), bool(cancelling.group("kind")),
                                                cancelling.group("day") or "",
                                                kind=(cancelling.group("kind") or "").strip())  # None: no event fits
            if found:
                return found
        except Exception:
            log.exception("Couldn't cancel the event")
    building = _THINKING_OF_BUILDING.match(said)
    if building and not re.search(r"\d", building.group("what")):  # a size said is the material tools' to take
        from core.assistant_plan_actions import STRUCTURES

        what = building.group("what").lower().strip()
        # only a structure on its own ("a chicken coop", "a new deck this spring"), never "a pitch deck", "a wall
        # between us" or "a shelter for the homeless" (the Fable review, 2026-11-26)
        named = next((n for names, _calc in STRUCTURES for n in names
                      if re.fullmatch(rf"(?:(?:new|small|big|little|simple|bigger|second|another|my|our)\s+)?"
                                      rf"{re.escape(n)}(?:\s+(?:this|next)\s+(?:weekend|week|spring|summer|fall|"
                                      rf"winter|month|year))?", what)), None)
        if named:
            kind = _SAID_AS.get(named, named)
            example = {"chicken coop": "a 4 by 8 chicken coop", "coop": "a 4 by 8 coop", "raised bed": "a 4 by 8 raised bed",
                       "deck": "a 12 by 16 deck", "fence": "100 feet of privacy fence"}.get(named, f"a {kind}")
            return (f"Good project. I can work out the materials and cuts for a {kind} at your size, what they'd cost from "
                    f"your prices, and what's already on hand. Say \"materials for {example}\" and I'll do it, or give "
                    f"me your size.")
    if _SIDE_HUSTLE.match(said):  # "what's a good side hustle for me?": from what he already has (core/side_hustle)
        from core import side_hustle

        try:
            return side_hustle.say(context)
        except Exception:
            log.exception("Couldn't say a side hustle")
            return None
    need = _NEED_FOR.match(said)
    if need:  # "what do I need for the chili?": a saved recipe's missing ingredients, never a cure or a build
        from core.assistant_domain_actions import needs_for

        try:
            found = needs_for(context, need.group("dish"))
        except Exception:
            log.exception("Couldn't say what a recipe needs")
            found = None
        if found:
            return found
    for pattern, name in ((_STOP_REMINDING, "stop"), (_TRACK_SPENDING, "track"), (_MORNING_ROUTINE, "routine"),
                          (_WHEN_PAID, "paid"), (_MONTHLY_BILL, "bill")):
        found = pattern.match(said)
        if not found:
            continue
        from core import reminders_view  # never a claim she did what she can't (the automation sweep, 2026-11-26)

        try:
            if name == "stop":
                return reminders_view.stop_reminding(context, found.group("what"))
            if name == "track":
                return reminders_view.TRACK_SPENDING
            if name == "routine":
                return reminders_view.MORNING_ROUTINE
            if name == "paid":
                return reminders_view.when_paid(context, found.group("what"))
            if not re.search(r"\b(?:every|each) month\b|\bmonthly\b", said, re.I):
                continue  # a one-off ("remind me to pay the vet bill") is the reminder's own route
            return reminders_view.bill_reminder(found.group("what"), found.group("day1") or found.group("day2") or "")
        except Exception:
            log.exception("Couldn't answer %s", name)
            return None
    done = _LAST_DONE.match(said)
    if done:  # "when did I last change the oil?": his maintenance record, never a guess (core/reminders_view)
        from core import reminders_view

        try:
            asked = done.group("what") or done.group("what2")
            found = reminders_view.last_done(context, asked) or reminders_view.last_in_history(context, asked)
        except Exception:
            log.exception("Couldn't say when it was last done")
            found = None
        if found:
            return found
    timed = _AT_TIME.match(said)
    if timed and not re.search(r"\b(?:every|each|daily|weekly|monthly|tomorrow|today|monday|tuesday|wednesday|thursday|"
                                r"friday|saturday|sunday|week|weekend|month|year|january|february|march|april|may|june|"
                                r"july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sept?|oct|"
                                r"nov|dec)\b|\b\d{1,2}(?:st|nd|rd|th)\b|\b(?:first|second|third|last) of\b|\bin (?:an?|"
                                r"\d+|a few|one|two|three) (?:minutes?|hours?|days?|weeks?)\b", said, re.I):
        # a day or date said anywhere is the calendar's or the model's (_reminder_reply; the review)
        from core import reminders_view

        g = timed.groupdict()
        try:
            found = reminders_view.at_time(context, int(g["h"] or g["h2"]), int(g["m"] or g["m2"] or 0),
                                           g["ap"] or g["ap2"] or "", g["part"] or g["part2"] or "",
                                           g["what"] or g["what2"])
        except Exception:
            log.exception("Couldn't set the reminder")
            found = None
        if found:
            return found
    grocery = _ADD_GROCERY.match(said)
    if grocery and getattr(context, "assistant_actions", None) is not None:  # the items read from his words
        whole = grocery.group("items")
        # one thing named with "and" stays whole (the review)
        for pair in ("mac and cheese", "macaroni and cheese", "half and half", "half-and-half", "bread and butter",
                     "pork and beans", "franks and beans", "salt and vinegar", "sour cream and onion"):
            whole = re.sub(re.escape(pair), pair.replace(" and ", "\x00").replace("-and-", "\x01"), whole, flags=re.I)
        items = [i.strip().replace("\x00", " and ").replace("\x01", "-and-")
                 for i in re.split(r",|\s+and\s+|\s+&\s+", whole) if i.strip()]
        items = [re.sub(r"^(?:and\s+)?(?:some|a|an|more)\s+", "", i, flags=re.I) for i in items]
        if any(re.fullmatch(r"(?:that|it|this|those|them|these|everything|all of (?:it|them))", i, re.I) for i in items):
            items = []  # "add that to my list": what "that" is is the conversation's (the review)
        if items:
            try:
                return context.assistant_actions.execute(context, "add_grocery_item", {"items": items, "question": said})
            except Exception:
                log.exception("Couldn't add to the grocery list")
    timer = _TIMER.match(said)
    if timer and not re.search(r"\bsec(?:ond)?s?\b", said, re.I):  # "set a timer for 10 minutes": an alarm that far ahead (core/reminders_view; a sweep, 2026-12-03)
        from core import reminders_view

        try:
            found = reminders_view.in_a_while(context, timer.group("spec") or timer.group("spec2"), "",
                                              (timer.group("what") or "timer").strip())
        except Exception:
            log.exception("Couldn't set the timer")
            found = None
        if found:
            return found
    timing = _TIMER_ASK.match(said)
    if timing:  # "how much time is left on the timer?", "cancel the timer" (core/reminders_view; a sweep, 2026-12-03)
        from core import reminders_view

        what = timing.group("what") or timing.group("what2") or ""
        try:
            if timing.group("stop"):
                return reminders_view.cancel_timer(context, what)
            return reminders_view.timer_left(context, what)
        except Exception:
            log.exception("Couldn't read the timer")
            return None
    wake = _WAKE_AT.match(said)
    if wake and getattr(context, "assistant_actions", None) is not None:
        clock = _clock_of(wake.group("h"), wake.group("m"), wake.group("ap"))
        if clock:  # "set an alarm for 6am", "wake me up at 5:30": add_alarm at that time (a sweep, 2026-12-03)
            try:
                return context.assistant_actions.execute(context, "add_alarm", {
                    "label": "Wake up" if re.search(r"\bwake\b", said, re.I) else "Alarm", "time": clock})
            except Exception:
                log.exception("Couldn't set the alarm")
                return None
    noted = _NOTE_THAT.match(said)
    if noted and getattr(context, "assistant_actions", None) is not None:
        text = noted.group("what").strip().rstrip(".")
        try:  # "note that the well pump made a noise": a note, undoable (a sweep, 2026-12-03)
            return context.assistant_actions.execute(context, "add_note", {"title": text[:1].upper() + text[1:]})
        except Exception:
            log.exception("Couldn't keep the note")
            return None
    later = _IN_A_WHILE.match(said)
    if later:  # "remind me in 2 hours to check the oven": the clock worked out in code
        from core import reminders_view

        try:
            found = reminders_view.in_a_while(context, later.group("spec"), "", later.group("what"))
        except Exception:
            log.exception("Couldn't set the reminder")
            found = None
        if found:
            return found
    if _VEHICLE_KIT.search(said) and not _COMMAND_FIRST.match(said) and \
            re.match(r"\s*(?:hey mia,?\s+)?(?:what|which|check|do i|should i|how)\b", said, re.I):
        from core import ready_kit  # the vehicle's own kit, never the house's 72-hour bag

        try:
            return ready_kit.say_vehicle(context)
        except Exception:
            log.exception("Couldn't check the vehicle kit")
            return None
    versus = _MONTH_VS.match(said)
    if versus:  # "did I spend more this month than last month?" (core/money_periods.compare)
        from core import money_periods
        from core.budget_manager import EXPENSE_CATEGORIES

        category = ""
        if versus.group("cat") or versus.group("cat2"):
            what = (versus.group("cat") or versus.group("cat2")).strip()
            if re.search(r"\b(?:and|or)\b|,", what):
                return None  # "groceries and gas": two categories are the model's
            category = next((c for c in EXPENSE_CATEGORIES if c.lower() == what.lower()), None) or next(
                (c for c, words in _SPENT_ON if re.search(words, what, re.I)), None)
            if category is None and not (versus.group("cat2") and what.lower() in ("spending", "money")):
                return None  # a thing it can't put in a category: the model's
            category = category or ""
        try:
            return money_periods.compare(context, category)
        except Exception:
            log.exception("Couldn't compare the months")
            return None
    starting = _BUILD_START.match(said)
    if starting:  # a build of his recipe put up for his yes (core/craft_recipes.start_build)
        from core import craft_recipes
        from core.assistant_business_voice_actions import _COUNTS

        count = (starting.group("n") or "1").lower()
        try:
            started = craft_recipes.start_build(context, starting.group("what"),
                                                int(count) if count.isdigit() else _COUNTS.get(count, 1),
                                                batches=bool(starting.group("b")))
        except Exception:
            log.exception("Couldn't put the build up")
            started = None
        if started:
            return started
    needs = _RECIPE_NEEDS.match(said)
    making = None if needs else _CAN_MAKE.match(said)
    if needs or making:  # his recipe against his stock (core/craft_recipes), only a recipe of his
        from core import craft_recipes

        try:
            if needs:
                from core.assistant_business_voice_actions import _COUNTS

                count = (needs.group("n") or "1").lower()
                n = int(count) if count.isdigit() else _COUNTS.get(count, 1)
                answer = craft_recipes.say_needs(context, needs.group("what"), n, batches=bool(needs.group("b")))
            else:
                answer = craft_recipes.say_can_make(context, making.group("what"))
        except Exception:
            log.exception("Couldn't check the recipe against his stock")
            answer = None
        if answer:
            return answer
    if _RESTOCK_ASK.match(said) and getattr(context, "materials", None) is not None:
        from core.material_manager import say_restock

        try:  # "what materials am I low on?": his materials at or below their reorder levels (a sweep, 2026-12-03)
            return say_restock(context.materials.all_materials())
        except Exception:
            log.exception("Couldn't check his materials")
            return None
    owe_ask = _IOU_ASK.match(said)
    if owe_ask and getattr(context, "ious", None) is not None:  # "how much does Mike owe me?" (core/iou_book.say)
        from core import iou_book

        return iou_book.say(context.ious, owe_ask.group("who") or owe_ask.group("who2") or owe_ask.group("who3"))
    sold = _SOLD_HOW_MANY.match(said)
    if sold:  # "how many birdhouses have I sold?": a product of his, by its whole name (core/money_periods.sold_of)
        from core.assistant_business_voice_actions import product_exactly
        from core import money_periods

        product = product_exactly(context, sold.group("what"))
        if product is not None:
            try:
                return money_periods.sold_of(context, product, sold.group("when") or "")
            except Exception:
                log.exception("Couldn't count the product's sales")
                return None
    best = _BEST_SELLER.match(said)
    if best:  # "what's my best-selling product?": units sold from the ledger, never stock (core/money_periods)
        from core import money_periods

        try:
            return money_periods.best_sellers(context, best.group("when") or "")
        except Exception:
            log.exception("Couldn't say his best seller")
            return None
    if _HARDWARE_NEEDS.match(said):  # "what do I need from the hardware store?": his projects' open needs
        try:
            from core.assistant_requirement_actions import needs_sentence

            said_needs = needs_sentence(context, "")
            if said_needs in ("Nothing's still needed.",):
                return "Nothing's on your projects' needs lists right now, so nothing I know of to pick up."
            return said_needs
        except Exception:
            log.exception("Couldn't read his projects' needs")
            return None
    try:  # "I caught a 3 pound bass at the pond": the catch as said, in code (core/catch_actions.parse)
        from core import catch_actions

        caught = catch_actions.parse(said)
    except Exception:
        log.exception("Couldn't read the catch")
        caught = None
    if caught is not None:
        actions = getattr(context, "assistant_actions", None)
        if actions is not None:
            return actions.execute(context, "log_catch", caught)
    if _CUT_BACK.match(said):  # "where can I cut back?": what he chooses, against his usual (core/money_periods.cut_back)
        from core import money_periods

        try:
            return money_periods.cut_back(context)
        except Exception:
            log.exception("Couldn't say where to cut back")
            return None
    if _TORNADO_NOW.match(said):  # a tornado warning now: shelter, in fixed words, before anything else
        from core import storm_ready

        return storm_ready.TORNADO_NOW
    storm = _STORM_READY.match(said)
    if storm:  # "how prepared am I for a winter storm?": the checklist from his records (core/storm_ready.ready_for)
        from core import storm_ready

        try:
            kind = (storm.group("kind") or storm.group("coming")).lower()
            if kind.endswith("outage"):  # the outage plan's first steps (core/outage_plan)
                from core import outage_plan

                return outage_plan.reply(context, "be ready for a power outage")
            return storm_ready.ready_for(context, kind)
        except Exception:
            log.exception("Couldn't say how ready he is")
            return None
    practiced = _PRACTICED.match(said)
    if practiced:  # a practice session on his course: the one named, else the only one started (core/paths)
        from core import paths

        book = getattr(context, "paths", None)
        try:
            started = [paths.program_of(context, p) for p in (book.started() if book is not None else [])]
            started = [p for p in started if p is not None]
            what = re.sub(r"^(?:the|my)\s+", "", (practiced.group("what") or "").strip().lower())
            named = paths.find_program(context, what) if what else None
            if named is not None and what not in {named.name.lower(), named.id.lower()} | set(
                    re.findall(r"[a-z]+", named.name.lower())) - {"and", "the", "basics", "with", "of"}:
                named = None  # "guitar hero", "go fish", "survival mode": never the course (the Fable review)
            on = (practiced.group("on") or "").lower()
            unnamed_ok = not what and practiced.group(0).lower().lstrip().lstrip("i ").startswith(("practiced", "practised",
                                                                                                    "just practi"))
            if re.search(r"\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|yesterday|weekend|xbox|"
                         r"playstation|phone|computer|switch)\b", on):
                named, unnamed_ok = None, False  # a day it doesn't read, or a game, is never a session today
            program = named if named is not None and named in started else (
                started[0] if len(started) == 1 and unnamed_ok else None)
            if program is not None:
                n = practiced.group("n").lower()
                amount = {"a": 1, "an": 1, "one": 1, "two": 2, "half a": 0.5, "half an": 0.5}.get(n) or float(n)
                minutes = amount * (60 if practiced.group("unit").lower().startswith("h") else 1)
                if 0 < minutes <= 600:
                    return _run_own(context, "log_practice", {"minutes": minutes, "path": program.id,
                                                              "worked_on": practiced.group("on") or ""})
        except Exception:
            log.exception("Couldn't log the practice")
    rent_in = _RENT_IN.match(said)
    estate = getattr(context, "real_estate", None)
    if rent_in and estate is not None:  # rent on his rental, the property named or his only one
        from core.real_estate_manager import is_sold

        try:
            named = (rent_in.group("prop") or rent_in.group("prop2") or rent_in.group("prop3") or "").strip()
            from core.real_estate_manager import SCHEDULE_E_ELIGIBLE_PROPERTY_TYPES

            owned = [p for p in estate.all_properties() if not is_sold(p)
                     and getattr(p, "property_type", "") in SCHEDULE_E_ELIGIBLE_PROPERTY_TYPES]  # a rental or investment
            prop = None
            if named:
                fits = [p for p in owned if named.lower() in p.name.lower()]
                prop = fits[0] if len(fits) == 1 else None
            elif len(owned) == 1:
                prop = owned[0]
            if prop is None and owned:
                return "Which property? " + ", ".join(p.name for p in owned) + "."
            if prop is not None:
                from datetime import date as _date

                from core.region import money

                amount = float(rent_in.group("amt").replace(",", ""))
                today_iso = _date.today().isoformat()
                already = [e for e in (estate.income_for_property(prop.property_id, today_iso, today_iso)
                                       if hasattr(estate, "income_for_property") else [])
                           if abs(float(getattr(e, "amount", 0) or 0) - amount) < 0.005]
                if already:  # the same payment said twice is never two (the Fable review)
                    return (f"I already have {money(amount)} rent for {prop.name} today, so I didn't add it again. If it "
                            f"really was a second payment, add it on the Real Estate page.")
                return _run_own(context, "record_rental_income", {"property_name": prop.name, "amount": amount})
        except Exception:
            log.exception("Couldn't record the rent")
    if _DUE_TODAY.match(said):  # "what's due today?": today's things, then what's overdue (core/today.due_today_said)
        from core import today as _today

        try:
            return _today.due_today_said(context)
        except Exception:
            log.exception("Couldn't say what's due today")
            return None
    if _REPORTS_LIST.match(said):  # "what reports do you send me?": her own list (core/standing_reports)
        return _run_own(context, "list_standing_reports", {})
    if _REPORTS_STOP.match(said):  # "stop the Sunday one": that report, or which one asked (core/standing_reports)
        from core import morning_briefing

        if not morning_briefing._OFF.search(said):  # "stop the morning report" is the briefing's own off switch
            return _run_own(context, "stop_standing_report", {"question": said})
    try:  # "plan my paycheck", "what should I do with my next paycheck?" (core/paycheck_plan)
        from core import paycheck_plan

        paycheck = paycheck_plan.reply(context, said)
    except Exception:
        log.exception("Couldn't plan the paycheck")
        paycheck = None
    if paycheck:
        return paycheck
    try:  # "how are my savings goals?", "how much should I save each paycheck for the house?" (core/savings_goals)
        from core import savings_goals

        saving = savings_goals.reply(context, said)
    except Exception:
        log.exception("Couldn't read the savings goals")
        saving = None
    if saving:
        return saving
    try:  # "what's next on the house?", "can I pour Thursday?": the build's order and weather (core/build_sequence)
        from core import build_sequence

        sequenced = build_sequence.reply(context, said)
    except Exception:
        log.exception("Couldn't read the build's order")
        sequenced = None
    if sequenced:
        return sequenced
    try:  # "price the 24 by 32 house at Lowe's", "my local hardware store is ...": store prices (core/store_prices)
        from core import store_prices

        at_store = store_prices.reply(context, said)
    except Exception:
        log.exception("Couldn't read store prices")
        at_store = None
    if at_store:
        return at_store
    try:  # "what would a 24 by 32 house cost to build?": the house list priced by phase (core/build_cost)
        from core import build_cost

        house_cost = build_cost.say_house(context, said)
    except Exception:
        log.exception("Couldn't price the house")
        house_cost = None
    if house_cost:
        return house_cost
    if _OVERDUE.match(said):  # "what's overdue?": his whole list's overdue (core/today.overdue_said)
        from core import today as _today

        try:
            return _today.overdue_said(context)
        except Exception:
            log.exception("Couldn't say what's overdue")
            return None
    costing = _PROJECT_COST.match(said)
    if costing:  # "what has the shed cost me?": its money and his hours (core/project_status.whole_cost)
        from core import project_status, project_time

        try:
            project = project_time.project_named(context, costing.group("p") or costing.group("q"), whole=True)
            if project is not None and project.name.lower() not in _assets(context):
                return project_status.whole_cost(context, project)  # a machine of the same name stays get_tool_costs'
            named = re.sub(r"^(?:the|my|our)\s+", "", (costing.group("p") or costing.group("q") or "").lower()).strip()
            fits = [a for a in _assets(context) if named and a.split()[-len(named.split()):] == named.split()]
            if project is None and len(fits) == 1:  # "what has the truck cost me?": the machine's own costs
                return _run_own(context, "get_tool_costs", {"tool": fits[0]})
        except Exception:
            log.exception("Couldn't say what the project cost")
    coming = _PROJECT_COMING.match(said)
    if coming:  # "how's the shed coming along?": the project's picture from his records (core/project_status)
        from core import project_status, project_time

        try:
            named = next(g for g in coming.groups() if g)
            project = project_time.project_named(context, named, whole=True)  # "the garden" is never Garden Fence
            if project is not None:
                return project_status.say(context, project)
        except Exception:
            log.exception("Couldn't say how the project is coming")
    month_asked = _HOMESTEAD_MONTH.match(said)
    if month_asked:  # "what should I be doing on the homestead this month?" (core/homestead_year)
        from core import homestead_year

        try:
            season = month_asked.group("season") or month_asked.group("season2") or ""
            month = month_asked.group("month") or month_asked.group("month2") or ""
            here = ""
            if season:  # "before winter" is the month before; "in winter" winter's (its own month when it's winter now)
                before = re.search(r"\bbefore\b|\bready for\b", said, re.I)
                month = (_BEFORE_MONTH if before else _SEASON_MONTH)[season.lower()]
                if datetime.now().month in _IN_SEASON[season.lower()]:
                    month = ""  # this season's own month
                    if before:
                        here = f"{season.capitalize()} is already here, so this month's work: "
            said_month = homestead_year.this_month(context, month=month)
            return here + said_month if here else said_month
        except Exception:
            log.exception("Couldn't say the homestead's month")
            return None
    if _TEACH_SOMETHING.match(said):  # "teach me something": a lesson from her own courses (core/teach_something)
        from core import teach_something

        try:
            return teach_something.say(context)
        except Exception:
            log.exception("Couldn't teach something")
            return None
    motivated = _MOTIVATION.match(said)
    if motivated:  # "I need motivation (to finish the shed)": his own reasons and one small step (core/motivation)
        from core import motivation

        try:
            return motivation.say(context, task=motivated.group("task") or "")
        except Exception:
            log.exception("Couldn't give motivation")
            return None
    if _DUE_MONTH.match(said):  # "what's due this month?": the month to its end, overdue first (get_week's sources)
        from core.assistant_today_actions import due_through

        try:
            return due_through(context, said)
        except Exception:
            log.exception("Couldn't say what's due this month")
            return None
    if _WOOD_NEXT.match(said) and ("wood" in low or ("shop" in low and "next" not in low)):  # his next piece
        from core import woodworking

        try:
            return woodworking.next_project(context)
        except Exception:
            log.exception("Couldn't say the next woodworking project")
            return None
    if _WORKOUT_TODAY.match(said):  # "what's a good workout for today?": from his own training (core/workout_today)
        from core import workout_today

        try:
            return workout_today.say(context, tomorrow=bool(re.search(r"\btomorrow\b", said, re.I)))
        except Exception:
            log.exception("Couldn't say today's workout")
            return None
    if _MY_WEEK.match(said):  # "what does my week look like?": the week and its look-ahead (get_week, core/week_ahead)
        actions = getattr(context, "assistant_actions", None)
        if actions is not None and "get_week" in getattr(actions, "_actions", {"get_week": 1}):
            try:
                return actions.execute(context, "get_week", {})
            except Exception:
                log.exception("Couldn't say the week")
                return None
    if _MONEY_PULSE.match(said):  # "how's my money this week?": its pulse in a line (core/money_pulse)
        from core import money_pulse

        try:
            return money_pulse.say(context)
        except Exception:
            log.exception("Couldn't say the money pulse")
            return None
    actions = getattr(context, "assistant_actions", None)
    if actions is None:
        return None
    job = _JOB_ADD.match(said)
    if job and "add_mission" in getattr(actions, "_actions", {"add_mission": 1}):
        what = " ".join((job.group("what") or job.group("what2")).split()).strip(" ,.")
        try:  # "add fix the gate to my list": a mission (DEC-0300), undoable
            return actions.execute(context, "add_mission", {"name": what[:1].upper() + what[1:]})
        except Exception:
            log.exception("Couldn't make the job a mission")
            return None
    if _COMMAND_FIRST.match(said):
        # "remind me to ask the vet why the hens aren't laying" is the reminder's, not the diagnosis; only the maker's
        # own whole-sentence commands ("log 3 hours on the business today", core/maker_said) are answered here
        from core import maker_said

        return maker_said.said(context, said)
    taught = _TEACH_ABOUT.match(said)
    if taught and "start_learning" in getattr(actions, "_actions", {"start_learning": 1}):
        from core import paths

        subject = taught.group("x").strip(" ?.!")
        if paths.find_program(context, subject) is not None:  # one of her courses: started with his words, never
            try:                                              # the model's empty "what would you like to learn?"
                return actions.execute(context, "start_learning", {"interest": subject})
            except Exception:
                log.exception("Couldn't start the course for %s", subject)
                return None
    billed = _INVOICE_TO.match(said)
    customers = [str(getattr(c, "name", "")).lower().split() for c in getattr(getattr(context, "business", None),
                                                                            "customers", None) or []]
    if billed and any(all(w in name for w in billed.group("who").lower().split()) for name in customers) and \
            "draft_invoice" in getattr(actions, "_actions", {"draft_invoice": 1}):  # a customer of his (the review)
        try:  # "send an invoice to Sarah": her order's invoice drafted for his Send, never sent (a sweep, 2026-12-03)
            return actions.execute(context, "draft_invoice", {"order": billed.group("who")})
        except Exception:
            log.exception("Couldn't draft the invoice")
            return None
    if _BUY_OR_BUILD.match(said) and _BUY_OR_BUILD_SAID.search(said):
        from core.assistant_plan_actions import buy_or_build

        try:  # "should I buy or build a chicken coop?": her build's cost against a bought one (a sweep, 2026-12-03)
            weighed = buy_or_build(context, said)
        except Exception:
            log.exception("Couldn't weigh buying against building")
            weighed = None
        if weighed:
            return weighed
    added = _ORDER_ADD.match(said.replace("’", "'"))
    ordered = None if added else _ORDER_ORDERED.match(said.replace("’", "'"))
    if ordered and not any(all(w in name for w in ordered.group("who").lower().split()) for name in customers):
        ordered = None  # "Grandma ordered pizza": only a customer of his ordering is an order
    if ordered:
        from core.assistant_business_voice_actions import product_exactly

        if product_exactly(context, ordered.group("what")) is None:
            ordered = None  # "Mike ordered lunch": only a product he makes (the review)
    added = added or ordered
    if added and "add_order" in getattr(actions, "_actions", {"add_order": 1}) and added.group("who").lower().split()[
            0] not in ("me", "him", "her", "them", "us", "it", "the", "my", "our", "his", "their", "today", "tomorrow",
                       "next", "this", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"):  # "an order of feed for the hens" is his own shopping, never a customer's
        try:  # "add an order for 2 birdhouses for Mike": kept, undoable (a sweep, 2026-12-03)
            return actions.execute(context, "add_order", {
                "what": added.group("what"), "quantity": added.group("n") or "1", "customer": added.group("who"),
                "price": added.group("price") or "", "each": added.group("each") or added.group("each2") or "",
                "due": added.group("due") or ""})
        except Exception:
            log.exception("Couldn't add the order")
            return None
    marked = _ORDER_MARK.match(said.replace("’", "'"))
    if marked and "order_status" in getattr(actions, "_actions", {"order_status": 1}):
        who = marked.group("who") or marked.group("who2") or marked.group("who3")
        if any(all(w in name for w in who.lower().split()) for name in customers):
            status = (marked.group("st") or marked.group("st2") or marked.group("st3")).lower()
            status = "ready" if status in ("done", "finished") else status  # made, not yet handed over (the review)
            try:  # "mark Mike's order done": a customer of his, undoable (a sweep, 2026-12-03)
                return actions.execute(context, "order_status", {"order": who, "status": status})
            except Exception:
                log.exception("Couldn't mark the order")
                return None
    stepped = _PROJECT_NEXT.match(said)
    if stepped and not re.search(r"\b(?:loan|payments?|bills?|budget|balance|debt|card|mortgage|note|lease)\b", said,
                                 re.I):
        from core.project_manager import next_step

        try:  # "what's the next step on the shed?": only a project of his (a sweep, 2026-12-03)
            step = next_step(context, stepped.group("what") or stepped.group("what2") or stepped.group("what3"))
        except Exception:
            log.exception("Couldn't find the project's next step")
            step = None
        if step:
            return step
    due = _ORDER_DUE.match(said)
    who = due and (due.group("who") or due.group("who2") or due.group("who3"))
    if who and any(all(w in name for w in who.lower().split()) for name in customers) and \
            "list_orders" in getattr(actions, "_actions", {"list_orders": 1}):
        try:  # "when is Mike's order due?": a customer of his, his open orders (a sweep, 2026-12-03); never Amazon's
            return actions.execute(context, "list_orders", {"customer": who})
        except Exception:
            log.exception("Couldn't list the customer's orders")
            return None
    from core import maker_said

    made = maker_said.said(context, said)  # the maker business's everyday sentences (a day test, docs/HANDOFFS/H-0105)
    if made:
        return made
    found = _own_tool_for(context, said)
    if found is None:
        # last, one thing in his pantry asked plainly (core/pantry_said, sweep 165), after every other route had its
        # chance: "how many jars of salsa do I have?"
        from core import build_questions, hay_said, pantry_said

        try:  # then a build's needs and his hay (core/build_questions, core/hay_said; sweep 165)
            return build_questions.said(context, said) or hay_said.said(context, said) or pantry_said.said(context, said)
        except Exception:  # noqa: BLE001 - the model answers instead
            log.exception("Couldn't read the pantry")
            return None
    name, words = found
    try:
        return actions.execute(context, name, {"question": said} if words else {})
    except Exception:
        log.exception("Couldn't run %s", name)
        return None


def found_words_need_recipes(context, said: str):
    """Pure logic over his recipes. For suggest_recipes' foods-named route: True when a saved recipe of his uses every
    food his words name, False when his words name foods none of his recipes use, None when they name no foods."""
    from core.assistant_domain_actions import _MADE_WITH, recipes_with

    if not _MADE_WITH.search(said):
        return None
    try:
        return bool(recipes_with(context, said))
    except Exception:  # noqa: BLE001  no kitchen or a recipe that won't read: the model's
        return False


def _own_tool_for(context, said: str):
    """Which of `_OWN_TOOLS` answers these words: (name, pass the words) for the first whose pattern matches and whose
    own gate lets it (one of the land's sums only when core/land_sums answers, a brainstorm only with one of her
    blocks, an invention's state only when he has one and names
    it or says "my invention", pricing goods only when one of his recipes is named, a load's cost only when one of
    his loads is, when upkeep was last done only when one of his tasks is, a meal only when it's food, foods to cook with only when a saved recipe of his uses them all (`found_words_need_recipes`), when to order propane only from his tank's readings, one debt's payoff only for a debt of his, a planting depth
    (the seeds a cell need no crop),
    a harvest (garlic's too) or a crop's plants only for a crop she knows, how often only for his task or a job core/maintenance_said.TYPICAL knows, a safe cooking temperature only
    for a food core/kitchen_sums.SAFE_TEMPS knows, a shop rule only when core/shop_facts has one, a truck's rule only when core/truck_facts does, work's burn only for an activity core/body_sums.METS has and a body rule only when its table has one, a making figure only when core/making_facts has it, a garden trouble only for one core/garden_trouble names, a water-system figure only for one core/water_system has, rigging water, a homemade wind turbine, sun-heated water, pedal power, a rocket stove, a solar food dryer (core/solar_dryer), a root cellar (core/root_cellar), a sand filter, power from a creek, what his land could give, what he could build from the parts he has only for two parts or his junk (core/junk_pile.answers), or a salvaged part only when core/improvise (or core/solar_heat, core/pedal_power, core/rocket_stove, core/water_filter, core/hydro_power) answers, a freezer's time only for a food core/kitchen_sums.freezer_known has (a money sum that can't be read never crashes the turn), a battery's
    runtime or a controller only when core/power_sums
    reads its figures, a sum or a
    loan's payoff or the sales a target takes only when core/money_math works it out, a
    product's margin only for a product of his (or "what sells best?", core/product_pricing.RANK_ASK), one crop's year put by only for a crop the food plan puts by, eggs on hand only with a flock, a
    good's price only for a good core/farm_prices knows, a purchase's price only for one core/buying_prices has, a 3D print's figures only when asked (core/print_sums), a cooking time only when one is asked (core/kitchen_sums.cook_time), a load's cost for one of his or a common appliance (core/power_picture.COMMON), a livestock fact only for an animal core/animal_facts has, a
    garden number only for a crop the food plan has,
    his tank's level only for a source he tracks that his words
    name, a learning path's progress only for one he's started (a salvage build
    by its own name, "my windmill"), a
    soap's lye only for soap, a batch, his oils or an amount of oil (never "my drain oil clog"), meat, smoking and hanging only for an animal or cut
    core/butchering knows (a smoking wood for a meat it has woods for), a crop's keeping only for a crop it has or fresh
    eggs (never boiled eggs or egg salad), a good with no recipe of his at the market's price, buying or renting only for a tool it knows, a spacing only for a crop, pruning only for a fruit tree,
    a firewood's heat only with a wood, a cord or burning said, a learning path only with a lesson word or its name),
    and
    that's
    registered; None for the model. `_own_tool_reply` runs it and `_why_reply` asks it which answer a "why?"
    follows."""
    actions = getattr(context, "assistant_actions", None)
    for name, pattern, words in _OWN_TOOLS:
        if not pattern.search(said):
            continue
        if name == "invention_ideas":
            from core import inventions as _inv

            if not _inv.brainstorm(said)["blocks"]:
                continue  # "an idea for a birthday party" is the model's: none of her blocks answers it
        if name == "invention_design":
            book = getattr(context, "inventions", None)
            if not getattr(book, "inventions", None):
                continue  # "how's my X doing?" is an invention's only when he has one
            if not re.search(r"\bmy inventions?\b", said, re.I) and book.named(said) is None:
                continue  # "how's my garden doing?", "the invention of the printing press": not his invention
        if name == "load_cost":
            from core import power_picture as _pp

            if _pp.load_named(_pp.loads(context)[0], said) is None and _pp.common_named(said) is None:
                continue  # the car, the business, an ad: the model's, never one of his loads or a common one
        if name == "product_margin":
            from core.product_pricing import RANK_ASK, product_named

            if product_named(context, said) is None and not RANK_ASK.search(said):
                continue  # "am I making money on rentals?", a product he doesn't have: never a product's margin
        if name in ("battery_run", "charge_controller"):
            from core import power_sums as _ps

            if (_ps.battery_run if name == "battery_run" else _ps.charge_controller)(context, said) is None:
                continue  # no amp-hours and watts, no panels' watts: never a runtime made up
        if name == "equipment_rule":
            from core import equipment_rules as _eq

            if _eq.equipment_rule(context, said) is None:
                continue  # a machine's rule its table has
        if name == "craft_rule":
            from core import craft_rules as _cr

            if _cr.craft_rule(context, said) is None:
                continue  # a craft its table has
        if name == "woods_rule":
            from core import woods_rules as _wr

            if _wr.woods_rule(context, said) is None:
                continue  # a subject its table has (never a mushroom identified from words)
        if name == "offgrid_rule":
            from core import offgrid_rules as _og

            if _og.offgrid_rule(context, said) is None:
                continue  # a system its table has
        if name == "know_about":
            from core.capabilities import know_about as _know

            if _know(context, said) is None:
                continue  # a topic her tools answer, never "what do you know about me" (her memory's)
        if name == "making_food":
            from core import kitchen_making as _km

            if _km.making_food(context, said) is None:
                continue  # a step its table has
        if name == "grow_rule":
            from core import crop_growing as _cg

            if _cg.grow_rule(context, said) is None:
                continue  # a crop its table has, never any "why are my ..."
        if name == "house_fix":
            from core import house_fixes as _hf

            if _hf.house_fix(context, said) is None:
                continue  # a fix its table has, never any "how do I fix ..."
        if name == "animal_care":
            from core import animal_care as _ac

            if _ac.care_rule(context, said) is None:
                continue  # a care question its table has, with its animal
        if name == "enterprise_sums":
            from core import enterprise_sums as _en

            if _en.enterprise(context, said) is None:
                continue  # an enterprise its table has, never stocks or a job's pay
        if name == "land_rule":
            from core import land_rules as _lr

            if _lr.land_rule(context, said) is None:
                continue  # a rule its table has
        if name == "fix_rule":
            from core import fix_rules as _fx

            if _fx.fix_rule(context, said) is None:
                continue  # a check its table has, never "why won't my car start" (the garage's own)
        if name == "money_rule":
            from core import money_rules as _mr

            if _mr.money_rule(context, said) is None:
                continue  # a rule its table has, never "do I pay taxes on my house" or selling a truck
        if name == "cook_time":
            from core import kitchen_sums as _ks

            if _ks.cook_time(context, said) is None:
                continue  # a cooking time only when its words ask one
        if name == "print_sum":
            from core import print_sums as _pr

            if _pr.print_rule(context, said) is None:
                continue  # a print's figures only when its words ask one
        if name == "buying_price":
            from core import buying_prices as _bp

            if _bp.say(context, said) is None:
                continue  # only a purchase its table has: a goat's is the farm table's, a cord of wood the firewood's
        if name == "service_rate":
            from core import service_rates as _sr

            if _sr.rate(context, said) is None:
                continue  # a job its table has, never a dozen eggs (the farm table's) or a phone's charge
        if name in ("cup_weight", "kitchen_swap"):
            from core import kitchen_swaps as _kw

            if (_kw.cup_weight if name == "cup_weight" else _kw.kitchen_swap)(context, said) is None:
                continue  # an ingredient its tables know, never "I don't have any money"
        if name == "salvage_from_parts":
            from core import junk_pile as _jp

            if not _jp.answers(said):
                continue  # one part is salvage_part's; "what can I make for dinner?" never a junk pile (DEC-0310)
        if name in ("rig_water", "rig_wind", "rig_hot_water", "rig_pedal", "rig_rocket", "rig_filter", "rig_hydro",
                    "rig_dryer", "rig_cellar", "salvage_part"):
            from core import hydro_power as _hp
            from core import improvise as _im
            from core import pedal_power as _pp
            from core import rocket_stove as _rs
            from core import root_cellar as _rc
            from core import solar_dryer as _sd
            from core import solar_heat as _sh
            from core import water_filter as _wf

            if {"rig_water": _im.rig_water, "rig_wind": _im.rig_wind, "rig_hot_water": _sh.rig_hot_water,
                "rig_pedal": _pp.rig_pedal, "rig_rocket": _rs.rig_rocket, "rig_filter": _wf.rig_filter,
                "rig_hydro": _hp.rig_hydro, "rig_dryer": _sd.rig_dryer, "rig_cellar": _rc.rig_cellar,
                "salvage_part": _im.part_said}[name](said) is None:
                continue  # a pump and a source, or a part, core/improvise knows (DEC-0310)
        if name == "water_rule":
            from core import water_system as _ws

            if _ws.water_rule(said) is None:
                continue  # a figure its table has, never any "what size..."
        if name == "debt_free" and not re.search(r"\bdebts?\b|\bdebt[- ]free\b", said, re.I):
            from core.debt_math import debt_named

            budget = getattr(context, "budget", None)
            try:
                mine = [p.debt for p in budget.debt_payoff_priority()] if budget is not None else []
            except Exception:  # noqa: BLE001  a budget that won't read: the model's
                mine = []
            if debt_named(mine, said) is None:
                continue  # "when will my house be paid off?" with no such debt of his: the model's, never all of them
        if name == "garden_trouble":
            from core import garden_trouble as _gt

            if _gt.trouble(said) is None:
                continue  # a pest or problem its table names, never any "how do I stop..."
        if name == "making_rule":
            from core import making_facts as _mf

            if _mf.making_rule(said) is None:
                continue  # a figure only when its table has one
        if name == "body_rule":
            from core import body_sums as _bs

            if _bs.body_rule(said) is None:
                continue  # a rule of thumb only when the table has one (the review)
        if name == "work_burn":
            from core import body_sums as _bs

            if _bs.work_burn(None, said) is None:
                continue  # an activity it knows, never a food's calories
        if name == "freezer_life":
            from core import kitchen_sums as _ks

            if not _ks.freezer_known(said):
                continue  # coffee, ice, a food it has no figure for: never the meat list (the review)
        if name == "land_sum":
            from core import land_sums as _ls

            if _ls.land_sum(context, said) is None:
                continue  # one of the land's sums only when one answers (the review)
        if name == "truck_rule":
            from core import truck_facts as _tf

            if _tf.truck_rule(said) is None:
                continue  # a rule of thumb only when the table has one
        if name == "shop_rule":
            from core import shop_facts as _sf

            if _sf.shop_rule(said) is None:
                continue  # a rule of thumb only when the table has one
        if name == "safe_temp":
            from core import kitchen_sums as _ks

            if not any(re.search(p, said, re.I) for p, _f, _t in _ks.SAFE_TEMPS) and not re.search(
                    r"\b(?:bear|boar|wild hog|meat)\b", said, re.I):
                continue  # "what temperature is the greenhouse": never a food's
        if name in ("arithmetic", "markup", "interest", "loan_payoff", "savings_growth", "sales_needed"):
            from core import money_math as _mm

            fn = {"arithmetic": _mm.arithmetic, "markup": _mm.markup, "interest": _mm.interest,
                  "loan_payoff": _mm.payoff, "savings_growth": _mm.savings_growth,
                  "sales_needed": _mm.sales_needed}[name]
            try:
                parsed = fn(context, said)
            except Exception:  # noqa: BLE001  a sum that can't be read is never a crashed turn (the review)
                log.exception("Money math couldn't read %r", said)
                parsed = None
            if parsed is None:
                continue  # "what is 2x4 lumber", a payoff with no payment: never a sum made up
        if name == "maintenance_how_often":
            from core import maintenance_said as _ms

            if _ms.how_often(context, said) is None:
                continue  # his task on the thing named, or a vehicle's oil; anything else is the model's (the review)
        if name == "firewood_species":
            from core.firewood import species_named

            if species_named(said) is None and not re.search(r"\b(?:cord|fire ?wood|wood|burn\w*)\b", said, re.I):
                continue  # "how many btus in a therm?": the converter's, never the firewood table
            if re.search(r"\b(?:paint\w*|stain\w*|epoxy|poly\w*|varnish\w*|finish\w*|seal\w*|lacquer|glue\w*|filler|"
                         r"putty|mortar|concrete|cement|treated|oil(?:ed)?|wax\w*|caulk\w*|on (?:the |my )?wood)\b", said,
                         re.I):
                continue  # a finish, glue or treated wood curing: never firewood (treated wood is never burned: the review)
        if name == "crop_spacing":
            from core.garden_facts import crops_named

            if not crops_named(said):
                continue  # "how far apart should I put the fence posts?": never a crop's spacing
        if name == "prune_when":
            from core.orchard import kind_in, without_prune

            if kind_in(without_prune(said)) is None and not re.search(
                    r"\bfruit trees?\b|\b(?:raspberr\w*|blackberr\w*|brambles?)\b", said, re.I):  # canes too (2026-12-02)
                continue  # "when should I prune my roses?", "the lilacs": never a fruit tree's
        if name == "buy_or_rent":
            from core.buy_or_rent import tool_in

            if tool_in(said) is None:
                continue  # "should I buy a house?", "rent or buy a car": never a tool's sums
        if name == "store_life":
            from core import garden_facts

            if re.search(r"\beggs?\b", said, re.I) and not garden_facts.fresh_eggs(said):
                continue  # boiled eggs, egg salad, hatching: never fresh eggs' keeping
            if not any(re.search(rf"\b(?:{p})\b", said, re.I) for p, _l, _h in garden_facts.STORE.values()) and \
                    not garden_facts.fresh_eggs(said):  # fresh eggs in the shell are the route's own
                continue  # "how long do canned goods last?", "how long will my battery last?": never a crop's keeping
        if name in ("meat_yield", "smoke_time", "hang_time"):
            from core import butchering

            known = (butchering.animal_in(said) if name == "meat_yield" else
                     butchering._named(butchering.SMOKE if name == "smoke_time" else butchering.HANG, said))
            if name == "smoke_time" and butchering.ASKS_WOOD.search(said):  # which wood for a meat, any it names
                known = next((w for p, w in butchering.WOODS if re.search(rf"\b(?:{p})\b", said, re.I)), None)
            if known is None:
                continue  # "smoke my bees", a moose's hanging: never a table's answer it doesn't have
        if name == "propane_lasts" and re.search(r"\border\b|\bcall\b|\bpropane (?:truck|guy|company)\b", said, re.I):
            from core.winter_house import propane_order

            if propane_order(context, said) is None:
                continue  # when to order, with no readings of his tank: the model's, never "how many gallons?"
        if name == "suggest_recipes" and found_words_need_recipes(context, said) is False:
            continue  # foods named with no saved recipe of his using them all: the model's general ideas
        if name == "soap_lye_said":
            from core.soap_said import _AMOUNT, oils_in

            if not re.search(r"\b(?:soap|batch|bars?)\b", said, re.I) and not oils_in(said)[0] and \
                    not re.search(_AMOUNT + r"(?:oils?|fats?)\b", said, re.I):
                continue  # "lye for my drain" or "my drain oil clog": never a soap recipe; "lye for 2 pounds of oil" is

        if name == "learning_progress":
            from core import paths

            book = getattr(context, "paths", None)
            program = paths.find_program(context, said)
            if book is None or program is None or program.id not in book.started():
                continue  # "how's my day going?", "how's the truck coming along?": never a learning path's
            if not (re.search(r"\b(?:practic\w*|lessons?|course|learning|path|studying|skill)\b", said, re.I)
                    or program.name.lower() in said.lower() or re.search(rf"\b{re.escape(program.id)}\b", said, re.I)
                    or program.id.startswith("salvage_")):
                continue  # "my emergency fund", "my battery bank": a path's words, but no lesson asked about; a salvage
                # build he started is the build itself ("how far along am I with my windmill?", a sweep 2026-12-10)
        if name == "garden_numbers":  # only for a crop the food plan has ("how many apples from one tree": the model's)
            from core import garden_facts as _gf

            if _gf.garden_numbers(context, said).startswith("Which crop?"):
                continue
        if name == "animal_facts":  # only for an animal its tables have ("how long are llamas pregnant?": the model's)
            from core import animal_facts

            if animal_facts.say(context, said).startswith("Which animal?"):
                continue
        if name == "get_energy":  # only when he tracks the source his words name ("propane"); else the model's
            store = getattr(context, "energy", None)
            try:
                sources = store.all_energy_sources() if store is not None else []
            except Exception:  # noqa: BLE001 - the model answers instead
                sources = []
            if not any((s.source_type and s.source_type.lower() in said.lower()) or
                       (s.name and s.name.lower() in said.lower()) for s in sources):
                continue
        if name == "farm_price":
            from core import farm_prices

            if farm_prices.named(said) is None:
                continue  # "how much is my truck worth?", "what do stocks sell for": never a farm good's price
            if re.search(r"\bcost (?:to|of) (?:feed\w*|butcher\w*|process\w*|rais\w*|keep\w*|hous\w*|slaughter\w*|"
                         r"winter\w*|vaccinat\w*|breed\w*)\b", said, re.I):
                continue  # "the cost to feed a pig" is never what a pig sells for (the review, 2026-12-02)
        if name == "get_eggs" and re.match(r"\s*(?:hey mia,? )?how many (?:eggs|dozens?|cartons)\b", said, re.I) \
                and not list(getattr(getattr(context, "flock", None), "flocks", None) or []):
            continue  # "how many eggs do I have?" with no flock: the pantry's, never "No flock in MIA yet"
        if name == "what_to_preserve" and re.search(r"\b(?:jars|quarts|pints) of\b|\bhow much (?:[a-z]+ )?[a-z]+ (?:do|"
                                                    r"should|would) (?:i|we)\b", said, re.I):  # one crop's form
            from core import food_plan

            if food_plan.crop_row(food_plan.preserve(1), said) is None:
                continue  # "how much money should I freeze..." or a crop the food plan doesn't put by: never the list
        if name == "harvest_when":
            from core.planting_now import crop_named

            from core.garden_facts import names_garlic

            if crop_named(said) is None and not names_garlic(said):
                continue  # "when do I harvest honey?": never a crop's answer (garlic's own, fall-planted)
        if name == "crop_plants_for":
            from core.garden_facts import plants_for

            if plants_for(context, said) is None:
                continue  # a crop the food plan doesn't count (basil, pumpkins): the model's
        if name == "planting_depth":
            from core.garden_facts import names_garlic
            from core.planting_now import crop_named

            # garlic the bulb, never a garlic press or society garlic (the review, 2026-12-02)
            if crop_named(said) is None and not re.search(r"\bhow many\b", said, re.I) and not names_garlic(said):
                continue  # "how deep should I plant a fence post?": never a seed's depth (seeds a cell need no crop)
        if name == "log_meal_eaten":
            from core.meals_said import meal_said

            if meal_said(said) is None:
                continue  # "I had a great time for lunch", "had a meeting for lunch": never food
        if name == "maintenance_last_done":
            from core import maintenance_said as _ms

            if _ms.task_named(context, said)[0] is None:
                continue  # "when did I last check my email": the history's and the model's, never a smoke detector
        if name == "price_my_goods":
            from core import goods_price as _gp

            if _gp.recipe_named(context, said) is None:
                from core import farm_prices as _fp

                if _fp.named(said) and (actions is None or "farm_price" in getattr(actions, "_actions", {"farm_price": 1})):
                    return "farm_price", True  # sourdough with no recipe of his: what it sells for (a sweep, 2026-12-01)
                continue  # a service, a used couch, his firewood: the model's and the product plan's, never a recipe
        if actions is not None and name not in getattr(actions, "_actions", {name: 1}):
            continue
        return name, words
    return None


_TEACH_ABOUT = re.compile(r"^\s*(?:hey mia,? )?(?:teach me(?: about| how to| about how to)?|i(?: want| would like|['’]d like) "
                          r"to learn(?: about| how to)?|help me learn(?: about)?|how do i get started (?:with|in))\s+"
                          r"(?P<x>.+)$", re.I)


_DEBT_ASK = re.compile(r"^\s*how much (?:is|do (?:i|we) (?:still )?owe on|is left on|do (?:i|we) have left on) (?:my|the|our) "
                       r"(?P<debt>[\w' -]+?)(?: balance)?\s*\??\s*$", re.I)


def _debt_line(context, prompt: str):
    """"How much is my truck loan?" from his debts (the live sweep, 2026-11-25: the word "truck" had offered the
    maintenance tools, and the model said the balance wasn't in them): the one debt his words name, its balance, rate
    and minimum. None otherwise.
    Only with a debt word said (loan, card, owe, balance): "how much is my truck?" is its value. "My card" alone is his
    one credit card (none when he has two)."""
    found = _DEBT_ASK.match(prompt.replace("’", "'"))
    budget = getattr(context, "budget", None)
    if not found or budget is None or not hasattr(budget, "all_debts") or not re.search(
            r"\b(?:loan|card|debt|balance|owe|left on)\b", prompt, re.I):
        return None  # "how much is my truck?" is its value (the Fable review)
    generic = {"loan", "card", "debt", "balance", "the", "my", "credit"}
    said = set(re.findall(r"[a-z0-9]+", found.group("debt").lower())) - generic
    named = [d for d in budget.all_debts() if said and said == set(re.findall(r"[a-z0-9]+", d.name.lower())) - generic]
    if not said and re.search(r"\bcard\b", found.group("debt"), re.I):  # "my card": his one credit card
        named = [d for d in budget.all_debts() if "card" in str(getattr(d, "debt_type", "") or "").lower()]
    if len(named) != 1:
        return None
    from core.region import money

    d = named[0]
    rate = f" at {float(d.interest_rate):g}%" if getattr(d, "interest_rate", None) else ""
    minimum = f", {money(float(d.minimum_payment))} a month minimum" if getattr(d, "minimum_payment", None) else ""
    return f"{d.name}: {money(float(d.balance))} left{rate}{minimum}."


_PAID_ASK = re.compile(r"^\s*(?:did|have) (?:i|we) (?:already )?pa(?:y|id) (?:the |my |our )?(?P<bill>[\w' -]+?)(?: bill)?"
                       r"(?: yet| already| this month)?\s*\??\s*$", re.I)  # the bill's own name, whole (by_name)
_HOW_MANY_HAVE = re.compile(r"^\s*how many (?!days\b|weeks\b|months\b|hours\b|years\b)(?P<what>[\w' -]+?) (?:do|have) (?:i|we) "
                            r"(?:have|got|got left|left)(?: in stock| on hand| left)?\s*\??\s*$", re.I)
# "how much plywood do I have?" across every store, and "where's my drill?" (core/stock_lookup; the workshop check)
_HOW_MUCH_HAVE = re.compile(r"^\s*(?:hey mia,? )?how (?:much|many) (?!days\b|weeks\b|months\b|hours\b|years\b|time\b|money\b|"
                            r"cash\b|debt\b|water\b|feed\b|firewood\b|wood\b|food\b|fuel\b|gas\b)(?P<what>[\w' -]+?) "
                            r"(?:do|have) (?:i|we) (?:have|got|got left|left)(?: in stock| on hand| left)?\s*\??\s*$", re.I)
_WHERE_IS = re.compile(r"^\s*(?:hey mia,? )?where(?:'s| is| are|'re) (?:my|the|our) (?P<what>[\w' -]{2,40}?)(?: at)?\s*\??\s*$",
                       re.I)
# "do I have a table saw?", "do we have any wood glue?": what his stores hold of it, only when one does (a whole-turn
# sweep, 2026-12-03: it went to the model); never an appointment, a reason or a minute
_DO_I_HAVE = re.compile(r"^\s*(?:hey mia,? )?do (?:i|we) (?:still )?(?:have|own|got) (?!(?:an? |any |some |enough )?(?:time|"
                        r"money|appointments?|plans?|meetings?|anything|something|minute|chance|to|idea|reason|work|"
                        r"school|class|homework)\b)(?!.*\b(?:today|tonight|tomorrow|this (?:week|weekend)|due)\b)"
                        r"(?:an? |any |some |enough )?(?P<what>[\w' -]{2,40}?)(?: left| on hand| in stock| in the shop)?"
                        r"\s*\??\s*$", re.I)


_WHY = re.compile(r"^\s*(?:why|why\s+(?:is\s+that|that|so|those)|why (?:that|so|those) (?:many|much|few|long)(?: "
                  r"(?:calories|weeks|pounds|lbs?|kg))?|how did you (?:work|figure) (?:that|it|those) out|how "
                  r"do you know(?: that)?|where (?:did|do) (?:that|those|these|the) (?:numbers?|figures?)? ?come from|"
                  r"show (?:me )?your work|what'?s that based on|what is that based on)\s*[?.!]*\s*$", re.I)


def _why_tools() -> dict:
    """Each code answer that can say why: its own-tool name -> why(context, question)."""
    from core import crop_rotation, food_plan, inventions, production, weight_said

    return {"food_plan": food_plan.why, "crop_rotation": crop_rotation.why, "homestead_production": production.why,
            "invention_ideas": lambda context, question: inventions.why_ideas(question),
            "calories_to_eat": weight_said.why_calories, "set_fitness_target": weight_said.why_calories,
            "set_weight_goal": weight_said.why_goal}


def _why_reply(context, conversation, prompt: str):
    """"Why?" (or "how did you work that out?") right after one of her code answers: that answer's own reasons, from
    its module (`_why_tools`: the figures, the rule, the records it read), never a justification the model makes
    up. Which answer it follows is asked of `_own_tool_for`, the same gate that answered it, so a brainstorm the model
    had ("an idea for a birthday party") isn't given her reasons. None when the last question wasn't one of those
    (the model has it)."""
    if conversation is None or not _WHY.match(prompt or ""):
        return None
    asked = [str(getattr(m, "content", "") or "") for m in getattr(conversation, "messages", []) or []
             if getattr(m, "role", "") == "user"]
    if asked and asked[-1].strip() == prompt.strip():
        asked = asked[:-1]  # this "why?", already stored
    if not asked:
        return None
    last = asked[-1]
    whys = _why_tools()
    found = _own_tool_for(context, last)  # the same gate that answered it: a brainstorm the model had isn't hers
    if found is None or found[0] not in whys:
        return None
    try:
        return whys[found[0]](context, last)
    except Exception:
        log.exception("Couldn't say why for %s", found[0])
        return None


_QUESTION = re.compile(r"^\s*(?:hey mia,? )?(?:what|how|when|where|which|who|why|should|can|could|would|is|are|do|does|"
                       r"will)\b.{6,}", re.I)


# tools that record something as done or paid: never on words that say it still needs doing
_MARKS_DONE = frozenset({"complete_maintenance_task", "mark_task_done", "mark_bill_paid", "complete_mission",
                         "complete_lesson", "mark_goal_achieved", "mark_income_received", "finish_world_quest"})
_NOT_DONE = re.compile(r"\b(?:i|we)(?:'ve| have)? (?:still |really |probably )?(?:need|have|ought|got|gotta|should|must|"
                       r"plan|mean) to\b|^\s*(?:gotta|need to|have to|got to|time to|going to|gonna)\b|\b(?:i|we)(?:'m| am|"
                       r"'re| are) (?:going|gonna|planning|about) to\b|\b(?:i|we)(?:'ll| will|'d better| had better) "
                       r"(?:need to |have to )?(?:change|do|pay|fix|replace|finish)\b|\bremind me\b|\bneeds? (?:to be )?"
                       r"(?:doing|done|changing|changed|paid|paying|replaced|replacing)\b|\b(?:is|are|'s) (?:due|overdue)\b|"
                       r"\bdue for\b|\bhaven'?t (?:done|changed|paid)\b|\btomorrow\b", re.I)
# anything that says it's done (or asks to mark it so) lets a completion run: "I want to mark the oil change done",
# "oil change done, I'm going to do the filter next week", "I've paid the electric bill" (the review)
_DID_IT = re.compile(r"\b(?:already|just) (?:did|done|changed|paid|finished)|\b(?:i|we)(?:'ve| have)? (?:did|done|changed|"
                     r"paid|finished|replaced|completed)\b|\bmark\b|\b(?:is|are|'s) (?:done|finished|complete|paid)\b|"
                     r"\b(?:done|finished|complete)\b(?!\s+(?:yet|soon))|\bgot (?:it |them |(?:the |my |our )?\w+(?: \w+)? )?"
                     r"(?:paid|done|changed|finished|fixed|replaced)\b|\bgot paid\b", re.I)


# "ok I did the first one" right after she named things to do (the eighteenth sweep: the model said "now that you've
# taken care of the electric bill" and marked nothing)
_DID_THAT = re.compile(r"^\s*(?:ok,? |okay,? |alright,? |great,? |so )?(?:i(?:'ve| have)? (?:just |already )?(?:did|done|paid|"
                       r"finished|handled|took care of|knocked out) (?P<w>the first one|the first thing|that one|that|"
                       r"it|the (?:first|second|last) (?:one|thing))|(?P<w2>that'?s|it'?s|the first one'?s|first one(?:'s| "
                       r"is)) (?:done|paid|handled|taken care of))(?: (?:already|now|today))?\s*[.!]?\s*$", re.I)
_ORDINAL = {"first": 0, "second": 1, "last": -1}


def _did_that_reply(context, conversation, prompt: str):
    """"ok I did the first one", "paid it", "that's done" right after her reply named things to do: the bill or the
    open task it names (the first, second or last when he says which, by where her reply names them; else the one
    it names), marked through its own tool (mark_bill_paid, mark_task_done: undoable). None when her last reply
    names none of them, or several and he didn't say which (the model has it)."""
    found = _DID_THAT.match(prompt or "") if conversation is not None else None
    if not found:
        return None
    said = [m for m in getattr(conversation, "messages", []) or [] if getattr(m, "role", "") == "assistant"]
    if not said:
        return None
    last = str(getattr(said[-1], "content", "") or "")
    low = last.lower()
    named = []  # (where in her reply, tool, args, name)
    budget = getattr(context, "budget", None)
    bills = budget.all_bills() if budget is not None and re.search(r"\b(?:bills?|pay|paid|due)\b", low) else []
    for bill in bills:  # only when her reply is about paying: "the electric fence" is never the Electric bill
        word = bill.name.lower().replace(" bill", "").strip()
        at = low.find(word)
        if word and at >= 0:
            named.append((at, "mark_bill_paid", {"name": bill.name}, bill.name))
    tasks = getattr(context, "tasks", None)
    for task in (tasks.all_tasks() if tasks is not None else []):
        at = low.find(task.title.lower())
        if not task.done and len(task.title) > 3 and at >= 0:
            named.append((at, "mark_task_done", {"title": task.title, "done": True}, task.title))
    if not named:
        return None
    named.sort(key=lambda n: n[0])
    which = (found.group("w") or "").lower()
    pick = next((i for word, i in _ORDINAL.items() if word in which), None)
    if pick is None and len(named) > 1 and "first" not in which:
        return None
    _at, tool, args, _name = named[pick if pick is not None else 0]
    actions = getattr(context, "assistant_actions", None)
    if actions is None or tool not in getattr(actions, "_actions", {tool: 1}):
        return None
    return actions.execute(context, tool, args)


def left_on(context, project) -> str:
    """What's still open on one of his projects (`_LEFT_ASK`): its open tasks, soonest due first, with how many are
    done and the hours he's logged on it; none open or none at all said so, with how to add one. Read only."""
    from core import project_time

    tasks = list(context.tasks.tasks_for_project(project.project_id) or [])
    open_ = sorted((t for t in tasks if not t.done), key=lambda t: (not t.due_date, t.due_date or "", t.title))
    done = len(tasks) - len(open_)
    hours = project_time.total(project)
    logged = f" {hours:g} hours logged on it so far." if hours else ""
    if not tasks:
        return (f"No tasks on {project.name} yet ({project.status}). Say \"add a task to {project.name}: ...\" for each "
                f"step and I'll keep them.{logged}")
    if not open_:
        return f"Nothing left open on {project.name}: all {done} task{'s' if done != 1 else ''} done.{logged}"
    shown = "; ".join(t.title + (f" (due {t.due_date})" if t.due_date else "") for t in open_[:8])
    more = f", and {len(open_) - 8} more" if len(open_) > 8 else ""
    return (f"{len(open_)} left on {project.name}: {shown}{more}." + (f" {done} done." if done else "") + logged)


def _then_reply(context, conversation, prompt: str):
    """What comes after one of her code answers, from that answer (core/follow_on, the eleventh live sweep): "how much
    would that cost?" after the hay, the rabbits, the fruit trees or the hives is its cost; "make it a project" or "add
    those materials to my list" after a structure's cost or materials is the project started at his size with its
    materials on its needs list (start_plan_project; never the grocery list), only after a build she really priced
    (cost_reply, never an iPad or a recipe). The question it follows is his last one that wasn't itself a follow-on,
    and a project she already started in this conversation is said as started, never made twice. None when his words
    aren't one of those, or the question isn't one it follows (the model has it). Also (the twelfth sweep): a generator's or a solar array's cost; "how much should I sell it for?" after a
    part she just made; "what should I preserve from that?" after the food plan; "remind me to do that Saturday",
    titled from his last real question and made by `_reminder_reply` with its own day and time handling. And (the
    thirteenth): a winter's heat after the heat comparison, "how many 55 gallon barrels is that?" after an answer in
    gallons, "what if I paid $200 more a month?" after a debt question (core/debt_math.say_debt_free; after one debt's
    payoff, that debt's: say_one_paid_off), and "send
    them a reminder" after "who owes me?" (core/receivables.chase: invoice drafts for his yes, never sent), and "make
    more of those" after his best seller (core/money_periods.make_more: a build of its recipe for his yes); and "what
    about next month?" after what to plant, "how can I cut that?" after his loads, and a coop's cost after how big a
    coop is, for the hens the conversation named; and (the eighteenth) "where did it come from?" after what he took
    in, each source (core/money_periods.made); and (the nineteenth) "when are they ready?" after pigs, their weeks
    to butcher weight (core/homestead_estimates.pig_plan); and (the twentieth) "how much a week is that?" after a
    savings goal (core/savings_goals.per_week); and (the twenty-first) "what will it cost?" after "I want to build a
    10 by 12 shed" (core/assistant_plan_actions.build_wanted_reply); and (the eighty-fourth) "add that to my
    maintenance schedule" after an upkeep interval (core/follow_on.schedule_args: add_maintenance_task on the thing he
    named, never one he already has), the interval read again from his question's usual answer
    (core/maintenance_said.typical), never from whatever she said since; when she'd answered from his own task, that
    it's there already; and (the eighty-fifth) "remind me when it's time" after a planting date, that crop's next
    step on his calendar on its day (core/follow_on.planting_reminder), never after a planting question she didn't
    answer ("when should I start selling tomatoes?", `_garden_kit_reply`'s gate), also with his frost date said in
    between (a line giving the date, never "will frost kill my tomatoes?"); and (the eighty-sixth) "add that to my shopping list" after a feed, hay or seed amount, read from her
    answer to that question (core/follow_on.shopping_items) onto the grocery list; after a day's hay, how long
    first; and (the eighty-seventh) "save up for that" after something she priced, a savings goal at the top of her
    price (core/follow_on.savings_args), never after what he'd charge or sell for, the price worked out again in
    code and said back with where it came from. "What will it need?" after a build's cost is its materials for the
    newest structure his recent questions named, at the size said with it or in a follow-up to it, never lumber's
    or another question's (a sweep, 2026-12-03, and its review). "Remind me when it's time" also follows garlic's fall date and a
    tree's pruning window (core/follow_on.prune_reminder, one event a kind of his), each still found past his frost
    date given in between, a "remind me" before it or not. "Save up for that" also follows a purchase's price
    (core/buying_prices), worked out again in code."""
    from core import follow_on

    want = follow_on.kind(prompt)
    if not want or conversation is None:
        return None
    asked = [str(getattr(m, "content", "") or "") for m in getattr(conversation, "messages", []) or []
             if getattr(m, "role", "") == "user"]
    if asked and asked[-1].strip() == prompt.strip():
        asked = asked[:-1]
    if not asked:
        return None
    before = [follow_on.kind(q) for q in asked]
    base = next((i for i in range(len(asked) - 1, -1, -1) if not before[i]), None)  # past earlier follow-ons
    if base is None or len(asked) - base > 3:
        return None
    last = asked[base]
    actions = getattr(context, "assistant_actions", None)
    try:
        if want == "cost":
            found = _own_tool_for(context, last)
            if found:
                return follow_on.cost(context, found[0], last)
            from core.assistant_plan_actions import build_wanted_reply

            planned = build_wanted_reply(context, last)  # "what will it cost?" after "I want to build a 10x12 shed"
            if planned:
                return planned
            if re.search(r"\bhow (?:big|large) (?:of )?an? (?:chicken )?coop\b", last, re.I) and \
                    re.search(r"\bbuild\b", prompt, re.I):
                if re.search(r"\b(?:meat birds?|broilers?|cornish|ducks?|turkeys?|geese|goats?)\b", last, re.I):
                    return None  # a coop for meat birds or other stock isn't the layers' calculator
                said_count = re.search(r"\b(\d+) (?:hens|chickens|layers|birds)\b", last, re.I)  # his own first
                count = int(said_count.group(1)) if said_count else None
                if count is None:  # else the hens her own answer said ("about 3 hens"), the newest
                    said_before = " ".join(str(getattr(m, "content", "") or "") for m in
                                           getattr(conversation, "messages", []) or [] if getattr(m, "role", "") ==
                                           "assistant")
                    hens = re.findall(r"\babout (\d+) hens\b", said_before)
                    count = int(hens[-1]) if hens else None
                return follow_on.coop_cost(context, count) if count else None
            return None
        if want == "materials":  # "what will it need?" after a build's cost: its list at the newest size said
            from core import follow_through
            from core.assistant_plan_actions import STRUCTURES, size_words, structure_for

            recent = asked[-4:]
            at = next((i for i in range(len(recent) - 1, -1, -1) if structure_for(recent[i])), None)
            if at is None:
                return None
            calc, size = structure_for(recent[at]), ""
            # the newest size said in the structure's question or a follow-up to it ("what about 12 by 16?"), never
            # another question's ("how much is a 2x4 at the store?") nor lumber's ("2x6 floor joists": the review)
            for question in reversed(recent[at:]):
                if question is not recent[at] and follow_through.follow_on(question) is None:
                    continue
                numbers = size_words(question)
                if len(numbers) >= 2:
                    size = f"{numbers[0]:g} by {numbers[1]:g}"
                    break
            if not size:
                return None
            name = next((names[0] for names, c in STRUCTURES if c == calc), "")
            return _materials_reply(context, f"what do I need to build a {size} {name}?") if name else None
        if want == "preserve":
            found = _own_tool_for(context, last)
            if found and found[0] == "food_plan":
                from core import food_plan

                return food_plan.say_preserve(context, last)
            return None
        if want == "price":
            said_last = next((str(getattr(m, "content", "") or "") for m in reversed(getattr(conversation, "messages", [])
                              or []) if getattr(m, "role", "") == "assistant"), "")
            return follow_on.print_price(context, said_last) if said_last.startswith("Made ") else None
        if want == "next_month":
            found = _own_tool_for(context, last)
            if not found or found[0] != "what_to_plant":
                return None
            from core import planting_now

            return planting_now.say_next_month(context)  # its dates, the days counted from today
        if want == "schedule":
            found = _own_tool_for(context, last)
            if not found or found[0] != "maintenance_how_often":
                return None  # only after an upkeep interval she said
            from core import maintenance_said as _ms

            usual = _ms.typical(last)  # the usual interval for his question, never whatever she said since (the review)
            if usual is None:  # she answered from his own task: it's on his maintenance already
                task, asset = _ms.task_named(context, last)
                return (f"That's already on your maintenance: {task.title} on the {asset.name}." if task is not None
                        else None)
            args = follow_on.schedule_args(context, last, usual, prompt)
            if not isinstance(args, dict):
                return args  # its own sentence: a meter, his task already, or which of his things
            return actions.execute(context, "add_maintenance_task", args) if actions is not None else None
        if want == "when_time":
            # only after a planting date she said: his last question, or the one before his frost date ("my last frost
            # is April 20" said in between: the review)
            subject = last
            if base > 0 and re.search(r"\bfrost\b", last, re.I) and re.search(
                    r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? \d{1,2}\b|\b\d{1,2}/\d{1,2}\b",
                    last, re.I):  # his frost date given, never "will frost kill my tomatoes?" (the review): the
                # question before it that wasn't a follow-on ("remind me when it's time" may sit between)
                subject = next((asked[i] for i in range(base - 1, -1, -1) if not before[i]), last)
            found = _PLANT_WHEN.match(subject)
            pruned = _own_tool_for(context, subject) if not found else None
            if pruned and pruned[0] == "prune_when":  # a tree's pruning window (core/orchard.prune_when)
                args = follow_on.prune_reminder(context, subject)
                if not isinstance(args, list):
                    return args
                if actions is None:
                    return None
                return " ".join(actions.execute(context, "add_calendar_event", one) for one in args)
            if not found or (re.match(r"\s*(?!spring\b|string\b)\w+ing\b", found.group("rest"))
                             and not re.match(r"\s*(?:my|the|our)\b", found.group("rest"))):
                return None  # "when should I start selling tomatoes?" had no date of hers (_garden_kit_reply's gate)
            args = follow_on.planting_reminder(context, found.group("rest"))
            if not isinstance(args, dict):
                return args
            return actions.execute(context, "add_calendar_event", args) if actions is not None else None
        if want == "save":
            # the price worked out again in code, never a figure the model said: a structure's build cost, or the
            # cost of what one of her code answers sized (the hay, the rabbits, a generator); None is the model's
            priced = _build_cost_reply(context, last)
            if not priced:
                found = _own_tool_for(context, last)
                priced = follow_on.cost(context, found[0], last) if found else None
                if not priced and found and found[0] == "buying_price":  # a purchase's price (core/buying_prices)
                    from core import buying_prices

                    priced = buying_prices.say(context, last)
            if not priced:
                return None
            args = follow_on.savings_args(last, [priced], prompt)
            if not isinstance(args, dict):
                return args
            if actions is None:
                return None
            from core.region import money as _money

            said = actions.execute(context, "add_savings_goal", args)
            # where the figure came from, since "that" may have been answered in pounds or watts (the review)
            return f"From the price I worked out ({_money(args['amount'], ',.0f')} for {args['name']}): {said}"
        if want in ("shop", "list"):  # "add that to my shopping list" after feed or hay, before a build's materials
            msgs = list(getattr(conversation, "messages", []) or [])
            at = max((i for i, m in enumerate(msgs) if getattr(m, "role", "") == "user"
                      and str(getattr(m, "content", "") or "").strip() == last.strip()), default=None)
            answered = next((str(getattr(m, "content", "") or "") for m in msgs[at + 1:]
                             if getattr(m, "role", "") == "assistant"), "") if at is not None else ""
            items = follow_on.shopping_items(answered, last)  # her answer to that question, never whatever she said since
            if isinstance(items, str):
                return items  # a day's hay: how long, first
            if not items and want == "shop":
                return None
            if items:
                return actions.execute(context, "add_grocery_item", {"items": items, "question": prompt}) \
                    if actions is not None else None
        if want == "week":
            from core import savings_goals

            return savings_goals.per_week(context, last)  # None unless his last question was a savings goal's
        if want == "ready":
            if not re.search(r"\b(?:pigs?|hogs?|piglets?|feeder pigs?)\b", " ".join(asked[base:]), re.I):
                return None  # only the pigs' weeks are worked out here
            from core.homestead_estimates import pig_plan

            return pig_plan(context, " ".join(asked[base:]), "ready")
        if want == "source":
            found = _own_tool_for(context, last)
            if not found or found[0] != "money_made":
                return None
            from core import money_periods

            return money_periods.made(context, last, every=True)
        if want == "cut":
            found = _own_tool_for(context, last)
            if not found or found[0] not in ("biggest_loads", "load_cost"):
                return None
            from core import utility_bills

            return utility_bills.cut(context)
        if want == "more":
            if not re.search(r"\b(?:sold|sells|sell) (?:the )?(?:most|best)|best[- ]sell", last, re.I):
                return None  # "make more" after anything else is the model's
            from core import money_periods

            return money_periods.make_more(context)
        if want == "chase":
            if not re.search(r"\b(?:owes?|owed|unpaid|hasn'?t paid|haven'?t paid|outstanding)\b", last, re.I):
                return None  # "send them a reminder" after anything else is the model's
            from core import receivables

            return receivables.chase(context)
        if want == "winter":
            found = _own_tool_for(context, last)
            return follow_on.heat_winter(context) if found and found[0] == "heat_cost" else None
        if want == "containers":
            said_last = next((str(getattr(m, "content", "") or "") for m in reversed(getattr(conversation, "messages", [])
                              or []) if getattr(m, "role", "") == "assistant"), "")
            return follow_on.containers(said_last, float(follow_on.CONTAINERS_ASK.match(prompt).group("n")))
        if want == "debt_extra":
            found = _own_tool_for(context, last)
            if not found or found[0] != "debt_free":
                return None  # only after her own debt-free answer: a mortgage, a loan to come or the IRS is the model's
            from core.debt_math import say_debt_free, say_one_paid_off

            asked_n = follow_on.DEBT_EXTRA_ASK.match(prompt)
            n = float((asked_n.group("n") or asked_n.group("n2")).replace(",", ""))
            if not 0 < n < 50000:
                return None
            if not re.search(r"\bdebts?\b|\bdebt[- ]free\b", last, re.I):  # after one debt's payoff, that debt's
                one = say_one_paid_off(context, last, extra=n)  # (the twenty-second review)
                if one:
                    return one
            return say_debt_free(context, n)
        if want == "remind":
            # the question "that" is: his last real question, never a thanks or an earlier reminder (the review)
            topic = next((q for q in reversed(asked) if _QUESTION.match(q) and not re.search(r"\bremind me\b", q, re.I)),
                         None)
            if topic is None:
                return None
            when = follow_on.REMIND_ASK.match(prompt).group("when")
            subject = re.sub(r"\s+", " ", topic.strip().rstrip("?.! "))[:70]
            # the reminder route keeps its own day and time handling (a time, "tonight", next week's same weekday)
            return _reminder_reply(context, f"remind me to follow up on: {subject}, {when}", titled=True)
        from core.assistant_plan_actions import cost_reply

        priced = cost_reply(context, last)  # only a build she really priced: never an iPad, a recipe or a repair
        if not priced:
            from core.assistant_plan_actions import build_wanted_reply

            priced = build_wanted_reply(context, last)  # "I want to build a 10 by 12 shed" (the twenty-first sweep)
        if not priced or not priced.startswith("Materials for"):
            return None
        msgs = list(getattr(conversation, "messages", []) or [])
        at = max((i for i, m in enumerate(msgs) if getattr(m, "role", "") == "user"
                  and str(getattr(m, "content", "") or "").strip() == last.strip()), default=len(msgs))
        started = next((str(getattr(m, "content", "") or "") for m in msgs[at + 1:]  # since that question only
                        if getattr(m, "role", "") == "assistant"
                        and str(getattr(m, "content", "") or "").startswith("Started the project")), "")
        if started:  # what she did, never what his words said she did
            name = re.search(r'"([^"]+)"', started)
            return (f"That's started already{' as ' + name.group(1) if name else ''}: its materials are on its needs "
                    "list, your buying list for it, never the grocery list.")
        args = follow_on.project_args(last)
        if args is None or actions is None or "start_plan_project" not in getattr(actions, "_actions", {}):
            return None
        said = actions.execute(context, "start_plan_project", args)
        if want == "list" and said.startswith("Started"):
            said += " That needs list is your buying list for it; tick things off as you get them."
        return said
    except Exception:
        log.exception("Couldn't follow on from her answer")
        return None


def _follow_through_reply(context, conversation, prompt: str):
    """A short follow-up to one of her code answers, made whole (core/follow_through, the live sweep 2026-11-26:
    "what about this month?" after last month's spending, "and the card?" after the truck loan): his last question
    with the new words in place (the last one that wasn't itself a follow-up, each follow-up since folded in:
    core/follow_through.thread, so "and groceries?" after "what about this month?" is groceries this month), answered by the same code answers (`_records_reply`,
    `_own_tool_reply`, `_spent_on_reply`, `_water_on_hand_reply`, `_garden_kit_reply`: a crop's dates, `_led_reply`: an LED's resistor,
    `_everyday_reply`, and a build's cost or materials: "what about 12 by 16?"). His bare answer to her own
    last question ("about 4" after her firewood ask, "5 gallons" after "How much fuel?", his town, a build's size) is
    kept first (core/her_asks, given her last three replies so "add it to my projects" still finds the build). None when it isn't one, can't be joined, or no code answer takes the joined question (the
    model has it)."""
    from core import follow_through

    if conversation is not None:  # his bare answer to her own last question (core/her_asks)
        said = [str(getattr(m, "content", "") or "") for m in getattr(conversation, "messages", []) or []
                if getattr(m, "role", "") == "assistant"]
        if said:
            try:
                from core import her_asks

                kept = her_asks.reply(context, said[-1], prompt, tuple(said[-3:]))
                if kept:
                    return kept
            except Exception:
                log.exception("Couldn't keep his answer to her question")
    x = follow_through.follow_on(prompt)
    if x is None or conversation is None:
        return None
    asked = [str(getattr(m, "content", "") or "") for m in getattr(conversation, "messages", []) or []
             if getattr(m, "role", "") == "user"]
    if asked and asked[-1].strip() == prompt.strip():
        asked = asked[:-1]  # the new words, already stored
    # the thread: the question a chain of follow-ups leans on, each since folded in ("what about this month?", then
    # "and groceries?" is groceries this month)
    whole = follow_through.thread(asked, x)
    if not whole:
        return None
    return (_records_reply(context, whole) or _own_tool_reply(context, whole) or _spent_on_reply(context, whole)
            or _water_on_hand_reply(context, whole) or _garden_kit_reply(context, whole) or _led_reply(context, whole)
            or _build_cost_reply(context, whole) or _materials_reply(context, whole)  # "what about 12 by 16?"
            or _everyday_reply(context, whole))


def _records_reply(context, prompt: str):
    """Two of his own records, in code (the live sweep, 2026-11-25: the model was unsure and asked where the cutting
    boards were): "did I pay the electric bill?" from his bills (paid, or when it's due), and "how many cutting
    boards do I have?" from his products' stock. None otherwise, or when no record of his is named.
    A recurring bill paid within its period is paid; a bill's and a product's names are matched whole (`by_name`),
    and the stock is the Product's quantity_in_stock.
    And "how much is my truck loan?" from his debts (`_debt_line`); "how much plywood do I have?" and "where's my
    drill?" from every store that holds his things (core/stock_lookup). "Do I have a table saw?" is what his stores hold
    of it (`_DO_I_HAVE`, only when one does)."""
    said = prompt.replace("’", "'")
    line = _debt_line(context, said)
    if line is not None:
        return line
    found = _PAID_ASK.match(said)
    budget = getattr(context, "budget", None)
    if found and budget is not None and hasattr(budget, "all_bills"):
        from core.assistant_tools import by_name

        bill = by_name(budget.all_bills(), found.group("bill"))
        if bill is None:
            return None
        from datetime import date as _date

        from core.budget_manager import days_until_bill_due

        today = _date.today()
        period = {"weekly": 7, "biweekly": 14, "monthly": 31, "quarterly": 92, "yearly": 366}.get(
            str(bill.recurrence or "").lower())
        try:
            paid = _date.fromisoformat(str(bill.last_paid_date or "")[:10])
        except ValueError:
            paid = None
        if paid is not None and (period is None or 0 <= (today - paid).days < period):
            # paid this time round (a monthly one paid today is paid: the Fable review), never "not yet"
            return f"Yes: {bill.name} was paid {paid:%B} {paid.day}." + (
                "" if period is None else f" The next one is due in {days_until_bill_due(bill, today)} days.")
        left = days_until_bill_due(bill, today)
        if left is None:
            return f"I don't have a due date for {bill.name}, and no payment kept for it."
        if left < 0:
            return f"Not yet: {bill.name} is {-left} day{'' if left == -1 else 's'} overdue."
        return f"Not yet: {bill.name} is due {'today' if left == 0 else f'in {left} day' + ('' if left == 1 else 's')}."
    from core import stock_lookup

    asked = _HOW_MUCH_HAVE.match(said) or _DO_I_HAVE.match(said)
    if asked:  # every store that holds it, never only the products (the workshop conversation check)
        found_stock = stock_lookup.on_hand(context, asked.group("what"))
        if found_stock:
            return found_stock
    where = _WHERE_IS.match(said)
    if where:
        found_place = stock_lookup.where_is(context, where.group("what"))
        if found_place:
            return found_place
    found = _HOW_MANY_HAVE.match(said)
    products = getattr(context, "products", None)
    if found and products is not None and hasattr(products, "all_products"):
        from core.assistant_tools import by_name

        product = by_name(products.all_products(), found.group("what"))
        if product is None:
            return None
        count = getattr(product, "quantity_in_stock", getattr(product, "quantity", None))  # the Product's own field
        if not isinstance(count, (int, float)) or count != count or count < 0:
            return None  # none kept, NaN or below zero: the model's to ask
        return f"{product.name}: {count:g} on hand."
    return None


def _outage_reply(context, prompt: str):
    """Ready for the power going out: the first things to do and his own readiness (core/outage_plan.reply); the
    power going out now is the outage clock's (core/outage.py). None otherwise."""
    from core import outage_plan

    try:
        return outage_plan.reply(context, prompt)
    except Exception:
        log.exception("Couldn't answer the outage")
        return None


def _home_trouble_reply(context, prompt: str):
    """A burst or frozen pipe, a flooded basement, or no water from the well, in fixed words (core/home_trouble.reply);
    None otherwise."""
    from core import home_trouble

    return home_trouble.reply(prompt)


def _convert_reply(context, prompt: str):
    """"Convert 5 gallons to liters", "how many cups in a gallon?", "what's 70 degrees fahrenheit in celsius?", in code
    through convert_units (the live sweep, 2026-11-25: the model said only "The conversion is complete."). None when
    the words aren't a conversion or the units aren't ones it knows (the model's then)."""
    found = _CONVERT.match(prompt.replace("’", "'"))
    if not found:
        return None
    value = found.group("v") or found.group("v2") or found.group("v3") or "1"
    from_unit = (found.group("f") or found.group("f2") or found.group("f3") or "").strip()
    to_unit = (found.group("t") or found.group("t2") or found.group("t3") or "").strip()
    from_unit = re.sub(r"^degrees?\s+", "", from_unit, flags=re.I)
    to_unit = re.sub(r"^degrees?\s+", "", to_unit, flags=re.I)
    try:
        said = context.assistant_actions.execute(context, "convert_units", {
            "value": float(value.replace(",", "")), "from_unit": from_unit, "to_unit": to_unit})
    except Exception:
        log.exception("Couldn't convert")
        return None
    return said if said and not str(said).startswith(("I don't recognize", "I need")) else None


def _holiday_reply(context, prompt: str):
    """"When is Thanksgiving?", worked out in code (core/holidays.reply; the live sweep: "I don't have that
    information"). None otherwise."""
    from core import holidays

    try:
        return holidays.reply(context, prompt)
    except Exception:
        log.exception("Couldn't work out the holiday")
        return None


_OVER_BUDGET = re.compile(r"^\s*(?:hey mia,?\s+)?(?:(?:am i|are we|is anything|anything)\s+(?:over|under|on|within|staying "
                          r"on|staying within|keeping to|sticking to)\s+(?:my\s+|our\s+|the\s+)?budgets?|how (?:am i|are we) doing on "
                          r"(?:my\s+|our\s+|the\s+)?budgets?)"
                          r"(?:\s+(?:anywhere|on anything|at all|this month|yet|so far))?\s*\??\s*$", re.I)


def _spent_on_reply(context, prompt: str):
    """"How much did I spend on groceries this month?", in code from his own expenses (the live sweep, 2026-11-25:
    the money plan's model had said "the fact sheet only mentions..."): the category his words name (`_SPENT_ON`'s
    words, or a category's own name), this month unless he named another period (core/money_periods.period: last
    week, yesterday, last month, in October...). None when the
    words name no category, or there's no budget.
    "Am I over budget anywhere?" is his budgets, each spent against its target (budget_left, `_OVER_BUDGET`).
    A period it can't read ("last week") or two things are the model's; "so far" is all of it. A thing no category
    names ("fishing gear") is the expenses whose description names it (`_spent_by_words`), this year unless said; one
    of his things named ("the truck", "my mower") is what's tagged to it (core/homestead_costs.say_asset_spent), or
    with nothing tagged, what his expenses' own words say ("mower blades"). Asked "at" a store ("what did I spend at
    Tractor Supply?"), its expenses' words, or that none names it. "How much do I spend on gas?" is his usual, never
    with a period said ("this month" is the model's).
    Animals & Feed adds the flock book's feed beyond what the budget has (a bag logged in both counted once; a sweep,
    2026-12-01: "how much did I spend on feed?" had said nothing was logged with feed in the flock book). "How much do I spend on gas?" is his usual
    (`_usual_spend`: the last three whole months averaged)."""
    if _OVER_BUDGET.match(prompt):  # "am I over budget anywhere?": his budgets, from budget_left (the live sweep)
        try:
            return context.assistant_actions.execute(context, "budget_left", {})
        except Exception:
            log.exception("Couldn't read his budgets")
            return None
    usual = _SPEND_USUALLY.match(prompt.replace("’", "'"))
    if usual and not re.search(r"\b(?:this|last|next) (?:week|month|year)\b|\b(?:today|yesterday|so far|in (?:jan|feb|"
                               r"mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*)\b", usual.group("what"), re.I):  # "how much do I spend on gas?": his usual, the last three whole months averaged (a sweep, 2026-12-03)
        try:
            return _usual_spend(context, usual.group("what"), (usual.group("per") or "month").lower())
        except Exception:
            log.exception("Couldn't work out his usual spending")
            return None
    found = _SPENT_ON_ASK.match(prompt.replace("’", "'"))
    book = getattr(context, "budget", None)
    if not found or book is None or not hasattr(book, "total_expenses_by_category"):
        return None
    from datetime import date as _date, timedelta

    from core.budget_manager import EXPENSE_CATEGORIES
    from core.region import money

    what = found.group("what").strip()
    if re.search(r"\b(?:last|yesterday|today|week|weekend|year|month|ago|since|in (?:jan|feb|mar|apr|may|jun|jul|aug|"
                 r"sep|oct|nov|dec)\w*|\d{4}|and|or)\b|,", what, re.I):
        return None  # a period it doesn't read ("last week"), or two things: the model's (the eighteenth review)
    category = next((c for c in EXPENSE_CATEGORIES if c.lower() == what.lower()), None)
    category = category or next((c for c, words in _SPENT_ON if re.search(words, what, re.I)), None)
    today = _date.today()
    if category is None:  # one of his things ("the truck"): what's tagged to it; else what names it
        from core import homestead_costs

        asset = homestead_costs.asset_named(context, what) if len(what.split()) <= 4 else None
        if asset is not None:
            from core.money_periods import period

            when = (found.group("when") or "this year").lower()
            start, end, said = (None, today, "so far") if when == "so far" else (
                period(when, today) or (today.replace(month=1, day=1), today, "this year"))
            label = said if said.split()[0].lower() in ("this", "last", "today", "yesterday", "so") else f"in {said}"
            tagged, _by = homestead_costs.asset_spent(context, asset, start, end)
            if not tagged:  # nothing tagged to it: what his expenses' own words say ("mower blades"), as before
                worded = _spent_by_words(book, what, found.group("when") or "this year", today)
                if worded is not None and not worded.startswith("Nothing logged"):
                    return worded
            return homestead_costs.say_asset_spent(context, asset, start, end, label)
        worded = _spent_by_words(book, what, found.group("when") or "this year", today)
        if worded is None and re.search(r"\bspen[dt] at\b", prompt, re.I):  # a store (a sweep, 2026-12-03)
            return (f"Nothing logged {(found.group('when') or 'this year').lower()} names {what} in what it was for. "
                    f"Say the store as you buy (\"I spent $40 at {what}\") and I'll keep count of it.")
        return worded
    when = (found.group("when") or "this month").lower()
    if when == "so far":
        start, end, said = None, today, "so far"
    else:  # any period core/money_periods reads ("last week", "yesterday", "in October")
        from core.money_periods import period

        start, end, said = period(when, today) or (today.replace(day=1), today, "this month")
    try:
        spent = book.total_expenses_by_category(start.isoformat() if start else None, end.isoformat()).get(category, 0.0)
    except Exception:
        log.exception("Couldn't total his spending")
        return None
    flock = 0.0
    if category == "Animals & Feed":  # the flock book's feed bags Money doesn't have, a bag logged in both counted once
        flock = _flock_feed_not_in_budget(context, book, start.isoformat() if start else "", end.isoformat())
    if not spent and not flock:
        return f"Nothing logged under {category} {said}."
    if flock:
        return (f"{money(spent + flock)} on {category} {said}: {money(spent)} in your budget and {money(flock)} more "
                "in feed logged in the flock book.")
    return f"{money(spent)} on {category} {said}, from what you've logged."


# "how much do I spend on gas (a month)?": what he usually spends, never this month alone (a sweep, 2026-12-03: it went
# to the model)
_SPEND_USUALLY = re.compile(r"^\s*(?:hey mia,? )?how much (?:money )?do (?:i|we) (?:usually |normally |typically )?spend on "
                            r"(?P<what>[\w&' -]+?)(?: (?:a|per|each|every) (?P<per>month|week))?\s*\??\s*$", re.I)


def _usual_spend(context, what: str, per: str = "month") -> Optional[str]:
    """For "how much do I spend on gas?": the budget category his words name (`_SPENT_ON`'s words, or a category's own
    name), averaged over the last three whole months (a week's is that over 13), with the three months said; None
    when his words name no category or there's no budget (the model's)."""
    from datetime import date as _date, timedelta

    from core.budget_manager import EXPENSE_CATEGORIES
    from core.region import money

    book = getattr(context, "budget", None)
    if book is None or not hasattr(book, "total_expenses_by_category"):
        return None
    what = what.strip()
    category = next((c for c in EXPENSE_CATEGORIES if c.lower() == what.lower()), None)
    category = category or next((c for c, words in _SPENT_ON if re.search(words, what, re.I)), None)
    if category is None:
        return None
    end = _date.today().replace(day=1) - timedelta(days=1)  # the last whole month
    months = []
    for _ in range(3):
        start = end.replace(day=1)
        months.append(book.total_expenses_by_category(start.isoformat(), end.isoformat()).get(category, 0.0))
        end = start - timedelta(days=1)
    if not any(months):
        return (f"Nothing logged under {category} in the last three months, so I can't say what you usually spend. "
                f"Tell me as you spend (\"I spent {money(40)} on {what}\") and I'll keep count.")
    monthly = sum(months) / 3
    each = monthly if per == "month" else monthly * 12 / 52
    return (f"About {money(each)} a {per} on {category}, from the last three whole months ("
            + ", ".join(money(m) for m in reversed(months)) + "), from what you've logged.")


def _flock_feed_not_in_budget(context, book, since: str, until: str) -> float:
    """The flock book's feed bags between the days (ISO) that Money doesn't have: a bag counts as already in the
    budget only when an Animals & Feed expense of the same amount is within 3 days of it (each expense matched once),
    so a vet bill there never hides the flock book's feed."""
    from datetime import date as _d

    entries = getattr(getattr(context, "flock", None), "entries", None) or []
    bags = [x for x in entries if getattr(x, "kind", "") == "feed" and float(getattr(x, "cost", 0) or 0) > 0
            and since <= str(getattr(x, "date", "") or "")[:10] <= until]
    pool = [e for e in (book.all_expenses() if hasattr(book, "all_expenses") else [])
            if getattr(e, "category", "") == "Animals & Feed" and not getattr(e, "entity_id", "")]
    def day(value):
        """An ISO date, or None."""
        try:
            return _d.fromisoformat(str(value or "")[:10])
        except ValueError:
            return None

    extra = 0.0
    for bag in bags:
        cost, on = round(float(bag.cost), 2), day(bag.date)
        match = next((e for e in pool if round(float(e.amount or 0), 2) == cost and on is not None
                      and day(e.date) is not None and abs((day(e.date) - on).days) <= 3), None)
        if match is not None:
            pool.remove(match)
        else:
            extra += cost
    return round(extra, 2)


_GENERIC = {"gear", "stuff", "things", "supplies", "equipment", "items", "the", "my", "our", "a", "some", "new"}
# his hobbies' and the homestead's words, said as nothing logged when no expense names them; anything else is the model's
_HOBBY_WORDS = {"fishing", "hunting", "guitar", "woodworking", "camping", "garden", "gardening", "tool", "chicken",
                "fitness", "gym", "archery", "ammo", "bait", "tackle", "lumber", "seed", "soldering", "electronic",
                "arduino", "printer", "filament"}


def _spent_by_words(book, what: str, when: str, today):
    """His household's expenses in the period whose description names the thing ("fishing" for "fishing gear": the
    generic words left out, each a word's start, never inside another word), said with how many; None when the thing
    has no word to look for, or nothing names it and it isn't one of his hobbies' words (`_HOBBY_WORDS`)."""
    from core.money_periods import period
    from core.region import money

    words = [w for w in re.findall(r"[a-z]{3,}", what.lower()) if w not in _GENERIC]
    if not words or not hasattr(book, "all_expenses"):
        return None
    if when.lower() == "so far":
        start, end, said = None, today, "so far"
    else:
        start, end, said = period(when, today) or (today.replace(month=1, day=1), today, "this year")
    stems = [w[:-1] if w.endswith("s") and len(w) > 3 else w for w in words]
    hits = [e for e in book.all_expenses() if not getattr(e, "entity_id", "")
            and (start is None or start.isoformat() <= str(e.date)[:10]) and str(e.date)[:10] <= end.isoformat()
            and all(re.search(r"\b" + re.escape(s), str(e.description or ""), re.I) for s in stems)]
    when_said = said if said.split()[0].lower() in ("this", "last", "today", "yesterday", "so") else f"in {said}"
    if not hits:
        if not any(s in _HOBBY_WORDS for s in stems):
            return None  # "the shed", "Sarah", "everything": the model's, as before (the Fable review)
        return (f"Nothing logged {when_said} with \"{' '.join(words)}\" in what it was for, and no budget category "
                f"is {what}. Tell me as you buy (\"I spent $30 on a fishing reel\") and I'll keep count.")
    total = sum(e.amount for e in hits)
    one = len(hits) == 1
    return f"{money(total)} {when_said} on {what}, from {len(hits)} expense{'' if one else 's'} that name{'s' if one else ''} it."


def _build_cost_reply(context, prompt: str):
    """"How much would it cost to build a 10 by 12 chicken coop?" in code (core/assistant_plan_actions.cost_reply: the
    calculator's list priced by core/build_cost), and "I want to build a 10 by 12 shed" (build_wanted_reply: its
    cost and what to do next); None otherwise."""
    from core.assistant_plan_actions import build_wanted_reply, build_wanted_tail, cost_reply

    try:
        planned = build_wanted_reply(context, prompt)  # "I want to build a 10 by 12 shed" (the twenty-first sweep)
        if planned:
            return planned + build_wanted_tail()
        return cost_reply(context, prompt)
    except Exception:
        log.exception("Couldn't price the build")
        return None


def _materials_reply(context, prompt: str):
    """A materials question with its structure and size, in code (core/assistant_plan_actions.materials_reply: the
    calculators' list, never the model's); None otherwise."""
    from core.assistant_plan_actions import materials_reply

    try:
        return materials_reply(context, prompt)
    except Exception:
        log.exception("Couldn't work out the materials")
        return None


def _lesson_reply(context, prompt: str):
    """A how-to one of her courses teaches, in code (core/lesson_answer.reply: the lesson's steps, why and what to
    watch for, from the course's sources); None otherwise. A water bath asked of a low-acid food is
    core/canning_times.bath_no's plain no first, however it's asked ("is a water bath safe for green beans?"), since
    the lessons stand aside for it."""
    from core import canning_times, lesson_answer

    try:
        no = canning_times.bath_no(context, prompt)  # botulism's plain no first, however it's asked (the review)
        if no:
            return no
        return lesson_answer.reply(context, prompt)
    except Exception:
        log.exception("Couldn't answer from the lesson")
        return None


def _service_reply(context, prompt: str):
    """What MIA runs on, in code: "what breaks if <a service> stops?", "what does <it> need?", "what do you run on?"
    (core/service_map.py, T-0007); None when the words aren't for it."""
    from core import service_map

    try:
        return service_map.reply(context, prompt)
    except Exception:
        log.exception("Couldn't answer what MIA runs on")
        return None


def _greenhouse_reply(context, prompt: str):
    """The greenhouse node, in code: its setup in order ("let's set up the greenhouse", "what's next?",
    core/greenhouse_setup.py), "take over the greenhouse", "how's the greenhouse?" (core/greenhouse_link.py),
    and setting up its hardware, "flash the safety MCU", "prepare the Pi", "push the greenhouse to ..."
    (core/greenhouse_provision.py), and setting its targets, "set the greenhouse pH minimum to 6.4" then "yes, set it"
    (core/greenhouse_adjust.py); None when the words aren't for it."""
    from core import greenhouse_adjust, greenhouse_link, greenhouse_provision, greenhouse_setup

    try:
        return (greenhouse_adjust.reply(context, prompt) or greenhouse_setup.reply(context, prompt)
                or greenhouse_link.reply(context, prompt) or greenhouse_provision.reply(context, prompt))
    except Exception:
        log.exception("Couldn't follow the greenhouse words")
        return None


def _personal(conversation) -> bool:
    """Whether the conversation is a personal one (talk-it-out or another personal mode, or the private journal):
    no plain-word commands or lookups then.
    """
    from core.conversation_modes import PERSONAL_MODES

    return getattr(conversation, "mode", None) in PERSONAL_MODES or bool(getattr(conversation, "journal", False))


def run_assistant_turn(context: AppContext, conversation: Conversation, prompt: str, surface: str = "") -> AssistantTurn:
    """One turn, traced (core/turn_trace.py): how it was answered, how long it took, and on which device
    ("glasses", "phone"; "" for the PC), for the glasses.voice loop. After the reply, one offer: a note to keep
    (core/life_notes.py), else a way to track what they said they did (core/did_it.py). The whole turn runs under
    one trace id (core/trace.py, DEC-0280), so what it proposed, changed and recorded can be found from it.
    The turn's follow-up note is cleared when it ends, so it is never another turn's. For its length the
    conversation is "this chat" to the tools (core/conversation_manager.THIS_CHAT: "put this chat in a project")."""
    from core import trace
    from core.conversation_manager import THIS_CHAT
    from core.conversation_state import clear_turn_follow_up

    chat = THIS_CHAT.set(conversation)
    with trace.tracing():
        try:
            return _traced_turn(context, conversation, prompt, surface)
        finally:
            clear_turn_follow_up()  # the note is this turn's alone
            THIS_CHAT.reset(chat)


def _traced_turn(context: AppContext, conversation: Conversation, prompt: str, surface: str) -> AssistantTurn:
    """run_assistant_turn's work, under its trace id."""
    from core.turn_trace import record

    started = time.monotonic()
    if conversation is not None:
        conversation.surface = surface  # for a rating said out loud (core/failure_log.py)
    turn = _turn(context, conversation, prompt)
    if turn.route != "fixed":  # never after the safety floor or a reply to the log itself
        from core.life_notes import offer_after

        try:
            offer = offer_after(context, conversation, prompt)
        except Exception:
            log.exception("Couldn't offer to keep a note")
            offer = None
        if offer:  # a promise, decision, idea or goal set aside, offered for a yes (DEC-0054)
            add_message(conversation, "assistant", offer)
            turn.replies.append(offer)
        else:  # what they said they did, kept, and one way to track it offered (DEC-0148)
            from core.did_it import offer_after as did_offer

            try:
                track = did_offer(context, conversation, prompt)
            except Exception:
                log.exception("Couldn't take in what the person did")
                track = None
            if track:
                add_message(conversation, "assistant", track)
                turn.replies.append(track)
    record(context, conversation, prompt, turn, time.monotonic() - started, surface)
    return turn


def _turn(context: AppContext, conversation: Conversation, prompt: str) -> AssistantTurn:
    # Mode switches and the safety floor first (core/talk_it_out.py),
    # before the message is stored, so it's stored with the privacy its
    # own words asked for, and before the model, which the safety floor
    # never waits on.
    """One turn, in order: the lockdown phrase (core/lockdown.py), "stop", "stop everything" and "carry on"
    (core/stop.py), in code, first, then mode switches and the safety floor (before anything is stored or the model asked), then
    show-off, "look at this" (opens Look with the camera), "take me to the garage" (an area's hub, DEC-0130), "show me where it says that" (the library article her last answer came from, core/show_source.py), "show my license" (the ID wallet), "summarize this conversation" and "export this chat" (core/conversation_export.py), a taught skill being shown, started or answered (core/taught_skills.take_turn), a job being walked through (core/trade_actions.py), the greenhouse and its hardware (DEC-0150), what MIA runs on (core/service_map.py), plain-word commands, what they did (core/did_it.py), "ok I did the first one" after she named things to do (the bill or task marked through its own tool, `_did_that_reply`), question plans and direct lookups (none in a personal conversation), then the
    model with the tools offered for what was said; a tool the model calls that wasn't offered isn't run, one that
    marks something done or paid never runs on words that say it still needs doing (`_NOT_DONE`), and the
    same call twice in one reply runs once (a log or an add twice is two, like two egg collections), and the same
    answer twice is said once. Two or more changes in one reply are a job: each is said on her orb as it runs
    ("Step 2 of 3: ...") and kept as a checklist step with how it ended (core/job_steps.py, `AssistantTurn.steps`).
    Each turn starts by clearing the last one's follow-up note, and a follow-up to a tool's answer skips the
    question plans and code answers for the model with that tool (core/conversation_state.follows_a_tool).
    A reply that only echoes the question is never said as an answer (ECHO_REPLY).
    "Why?" and what follows one of her code answers ("how much would that cost?", "make it a project") are answered
    from that answer (`_why_reply`, `_then_reply`).
    An echo of one of his messages from a moment ago is caught too.
    Building an ESP32 lab along with MIA is taken in code there too, before the plans ("walk me through building the
    pot lab", then "next step": core/esp32_sim.reply).
    A scenario drill is taken in code too, after the lab's build ("give me a survival drill", then "B":
    core/drills.reply).
    A design of hers nothing builds yet is said in code as a plan (core/self_knowledge.plan_reply).
    A first-aid how-to is answered in the floor's own words (`_first_aid_reply`), and a burst or frozen pipe or a
    flooding basement in fixed words (`_home_urgent_reply`), and what a structure would cost to build
    (`_build_cost_reply`). "Why?" right after one of her code answers is that
    answer's own reasons (`_why_reply`).
    His upkeep ("when is my truck due for an oil change?", "the truck needs new brakes": `_upkeep_reply`) and an
    LED's resistor (`_led_reply`) are taken in code too, and a slab's concrete and a room's square feet
    (`_size_reply`; a slab with its thickness said ahead of the materials list, which takes every slab as 4 inches).
    What he spent on a category this month is said from his expenses (`_spent_on_reply`).
    When to start a crop and what's in a 72-hour kit are said from his records (`_garden_kit_reply`).
    Hours on a project are logged and read back in code (`_project_time_reply`); an outlet's voltage is said in fixed
    safe words (`_mains_reply`); a monthly reminder goes on his calendar (`_monthly_reminder_reply`); a unit
    conversion (`_convert_reply`) and a holiday's date (`_holiday_reply`) are worked out in code; a burst pipe or a
    flooded basement is said in fixed words (`_home_trouble_reply`), and when to fish from his catches
    (`_fish_when_reply`), and the power out with his own readiness (`_outage_reply`); the time, days until a holiday,
    square feet, a walk logged and an egg price are worked out in code (`_everyday_reply`); a load's watts are kept
    (`_load_watts_reply`); a bill paid or a product's stock is read from his records (`_records_reply`); the hens,
    the garden's water, the feed and canning go to their own tools (`_own_tool_reply`). A turn the
    model answers ends a question plan's thread
    (core/conversation_state.forget), and a reply that is only a humor example is never said.
    A how-to one of her courses teaches, from its lesson (`_lesson_reply`).
    Days of water: the pantry's and the property's (`_water_on_hand_reply`).
    A materials question with its size, from the calculators (`_materials_reply`).
    A claim of a change no tool made is said honestly; a reminder on a day goes on the calendar.
    A personal or off-the-record turn's claim is never kept in the Fix-It Log.
    The model's reply is polished with his words, so a loosely copied humor example goes.
    A course's next lesson, named, in code (`_next_lesson_reply`).
    A reminder every week goes on the calendar repeating (`_weekly_reminder_reply`).
    What he says he spent is recorded (`_spent_reply`).
    The morning briefing he asks for, set or turned off (`_morning_briefing_reply`).
    A quote from a job's words, a draft for his yes (`_job_quote_reply`).
    A tool call written out as the answer is never said (GARBLED_REPLY).
    A reminder every day goes on the calendar daily (`_daily_reminder_reply`).
    A plain go-ahead ("ok, start it") to her own 'Say "..." and I'll ...' runs those words
    (core/conversation_state.offered_phrase); a short follow-up to a code answer is made whole
    (`_follow_through_reply`); the sentence is put in the shape her routes read (`reshaped`: a greeting before a
    question set aside, "every Saturday morning remind me to ..." as "remind me every Saturday to ... at 8am").
    A reply is taken for a tool call only when it names one of her tools. The model's "the fact sheet" is never said
    aloud (response_composer.without_sheet_words, on the model's words only).
    Two logs in one sentence ("I spent $40 on screws and 2 hours on the shed") are each kept by their own code
    (`_two_things_reply`), before a single expense could take the whole sentence.
    """
    from core import stop  # "stop", "stop everything", "carry on": in code, before anything else (REQ-AUT-010)

    from core import lockdown
    from core.conversation_state import follows_a_tool, set_turn_follow_up

    set_turn_follow_up(prompt)  # a new turn: the last one's follow-up words never reach this one's lookups
    tool_follow = follows_a_tool(context, conversation, prompt)
    stopped = lockdown.handle(context, prompt) or stop.handle(context, prompt)
    if stopped is not None:
        add_message(conversation, "user", prompt)
        add_message(conversation, "assistant", stopped)
        return AssistantTurn(replies=[stopped], route="fixed")
    prepared = pre_turn(context, conversation, prompt)
    from core.conversation_state import offered_phrase

    offered = offered_phrase(conversation, prompt)  # "ok, start it" to her 'Say "..." and I'll ...': those words
    add_message(conversation, "user", prompt)
    if offered and prepared.fixed_reply is None:
        prompt = offered
    if prepared.fixed_reply is None:  # the shape her routes read: a greeting before a question, the weekday first
        prompt = reshaped(prompt)
    if prepared.fixed_reply is not None:
        add_message(conversation, "assistant", prepared.fixed_reply)
        after_fixed_reply(context, conversation)
        return AssistantTurn(replies=[prepared.fixed_reply], route="fixed")
    # Plain-word commands ("workout complete", "I weigh 182", "undo that"),
    # done by MIA's own code at once, no model (core/quick_commands.py).
    # Never in a private journal or talk-it-out mode.
    if not _personal(conversation):
        from core.show_off import INTRO, wants_show_off

        if wants_show_off(prompt):  # "show off for my friends" (DEC-0031)
            add_message(conversation, "assistant", INTRO)
            return AssistantTurn(replies=[INTRO], open="showoff.html", route="show off")
        from core.sight import LOOK_REPLY, wants_look

        looking = wants_look(prompt)  # "look at this": Look opens with the camera (DEC-0125)
        if looking is not None:
            from urllib.parse import quote

            add_message(conversation, "assistant", LOOK_REPLY)
            return AssistantTurn(replies=[LOOK_REPLY], open=f"look.html?camera=1&ask={quote(looking)}", route="look")
        from core.web_nexus import wants_area

        going = wants_area(prompt)  # "take me to the garage" (DEC-0130): the area's hub opens at once
        if going is not None:
            said = f"Opening {going[1]}."
            add_message(conversation, "assistant", said)
            return AssistantTurn(replies=[said], open=going[0], route="area")
        from core import show_source
        from core.person_settings import person_id

        source = show_source.reply(person_id(context), prompt)  # "show me where it says that" (brainstorm 3.2)
        if source is not None:
            add_message(conversation, "assistant", source[0])
            return AssistantTurn(replies=[source[0]], open=source[1], route="source")
        from core.id_wallet import wants_card

        card = wants_card(context, prompt)  # "show my driver's license": the card opens on screen, its number never said
        if card is not None:
            said = f"Here's your {card[1]}."
            add_message(conversation, "assistant", said)
            return AssistantTurn(replies=[said], open=card[0], route="wallet")
        from core.conversation_export import reply as taken_out

        try:  # "summarize this conversation", "export this chat as JSON": the whole of it, not its last messages
            out = taken_out(context, conversation, prompt)
        except Exception:
            log.exception("Couldn't summarise or export the conversation")
            out = None
        if out is not None:
            add_message(conversation, "assistant", out[0])
            return AssistantTurn(replies=[out[0]], open=out[1], route="conversation")
        from core.taught_skills import take_turn

        try:  # "watch me: ...", "that's it", "run <a taught skill>", the answer a running skill asked for (DEC-0123)
            last = next((m.content for m in reversed(conversation.messages[:-1]) if m.role == "assistant"), "")
            taught = take_turn(context, last, prompt)
        except Exception:
            log.exception("Couldn't follow the taught skill")
            taught = None
        if taught is not None:
            add_message(conversation, "assistant", taught)
            return AssistantTurn(replies=[taught], route="taught skill")
        from core.trade_actions import reply as job_reply

        try:  # a job in progress ("next", "checked", "why?", a stop rule's words) or "walk me through ..." (DEC-0149)
            walked = job_reply(context, prompt)
        except Exception:
            log.exception("Couldn't follow the job")
            walked = None
        if walked is None:
            walked = _greenhouse_reply(context, prompt)  # "take over the greenhouse", "flash the safety MCU" (DEC-0150)
        if walked is None:
            walked = _service_reply(context, prompt)  # "what breaks if Ollama stops?" (core/service_map.py, T-0007)
        if walked is None:
            walked = _lab_build_reply(context, conversation, prompt)  # "walk me through building the pot lab", "next"
        if walked is None:
            walked = _drill_reply(context, conversation, prompt)  # "give me a survival drill", then "B"
        if walked is None:
            walked = _home_urgent_reply(prompt)  # "a pipe burst!", "the basement is flooding": the water off, fixed words
        if walked is None:
            walked = _first_aid_reply(context, prompt)  # "how do you use a tourniquet?": the floor's own words
        if walked is None:
            walked = _lesson_reply(context, prompt)  # "how do I purify water from a creek?": her course's lesson
        if walked is None:
            walked = _water_on_hand_reply(context, prompt)  # days of water: the pantry's and the property's
        if walked is None:
            walked = _job_quote_reply(context, prompt)  # a quote from a job's words: a draft for his yes
        if walked is None:
            walked = _build_cost_reply(context, prompt)  # a structure, its size and "what would it cost"
        if walked is None:
            walked = _size_reply(context, prompt, thick_only=True)  # a slab's thickness said (the review: the
            # materials list below had made every slab 4 inches)
        if walked is None:
            walked = _materials_reply(context, prompt)  # a structure and its size: the calculators' list
        if walked is None:
            walked = _next_lesson_reply(context, prompt)  # a course's next step, or that it isn't started
        if walked is None:
            walked = _reminder_reply(context, prompt)  # "remind me to X on Saturday": on his calendar
        if walked is None:
            walked = _weekly_reminder_reply(context, prompt)  # "every Monday": a weekly event on his calendar
        if walked is None:
            walked = _monthly_reminder_reply(context, prompt)  # "every month": a monthly event on his calendar
        if walked is None:
            walked = _daily_reminder_reply(context, prompt)  # "every morning": a daily event on his calendar
        if walked is None:
            walked = _two_things_reply(context, prompt)  # two logs in one sentence: each its own, said together
        if walked is None:
            walked = _spent_reply(context, prompt)  # "I spent $30 on groceries": an expense, undoable
        if walked is None:
            walked = _upkeep_reply(context, prompt)  # his upkeep: when a task is due, a need added as a task
        if walked is None:
            walked = _led_reply(context, prompt)  # an LED's resistor, worked out in code
        if walked is None:
            walked = _size_reply(context, prompt)  # a slab's concrete and a room's square feet, in code
        if walked is None:
            walked = _spent_on_reply(context, prompt)  # what he spent on a category, from his expenses
        if walked is None:
            walked = _garden_kit_reply(context, prompt)  # a crop's dates from his frost, the kit against his records
        if walked is None:
            walked = _project_time_reply(context, prompt)  # the hours he puts into his projects, logged and read
        if walked is None:
            walked = _mains_reply(context, prompt)  # an outlet's voltage: a tester first, an electrician if off
        if walked is None:
            walked = _home_trouble_reply(context, prompt)  # the house's trouble: the main shutoff, the power first
        if walked is None:
            walked = _outage_reply(context, prompt)  # the power out: the first things, then his own stores
        if walked is None:
            walked = _why_reply(context, conversation, prompt)  # "why?" after a code answer: its own reasons
        if walked is None:
            walked = _then_reply(context, conversation, prompt)  # "how much would that cost?", "make it a project"
        if walked is None:
            walked = _did_that_reply(context, conversation, prompt)  # "ok I did the first one": marked, never only said
        if walked is None:
            walked = _follow_through_reply(context, conversation, prompt)  # a follow-up to a code answer, made whole
        if walked is None:
            walked = _records_reply(context, prompt)  # a bill paid or not, a product's stock, from his records
        if walked is None:
            walked = _own_tool_reply(context, prompt)  # the homestead's own answers the model passed over
        if walked is None:
            walked = _load_watts_reply(context, prompt)  # a load's watts, kept for the power picture
        if walked is None:
            walked = _everyday_reply(context, prompt)  # the time, days until, square feet, a walk, an egg price
        if walked is None:
            walked = _fish_when_reply(context, prompt)  # when to fish, from his own catches and the weather
        if walked is None:
            walked = _convert_reply(context, prompt)  # a unit conversion, worked out by the converter
        if walked is None:
            walked = _holiday_reply(context, prompt)  # a holiday's date, worked out
        if walked is None:
            walked = _morning_briefing_reply(context, prompt)  # the morning briefing he asks for, set or off
        if walked is None:
            walked = _plan_reply(prompt)  # "what is the Life Enrichment Protocol?": a plan, said as one
        if walked is not None:
            add_message(conversation, "assistant", walked)
            return AssistantTurn(replies=([prepared.notice] if prepared.notice else []) + [walked], route="code")
        from core.quick_commands import handle

        quick = handle(context, prompt)
        if quick is None:
            from core.did_it import reply as did_reply

            try:  # "I just put away the dishes and started the laundry" (DEC-0148): kept, counted, one offer, by
                did = did_reply(context, conversation, prompt)  # code; after the quick commands (a workout, a meal)
            except Exception:
                log.exception("Couldn't take in what the person did")
                did = None
            if did is not None:
                add_message(conversation, "assistant", did)
                return AssistantTurn(replies=([prepared.notice] if prepared.notice else []) + [did], route="code")
        if quick is None:
            # A detailed question a plan answers: lookups by code, one answer (DEC-0052, core/question_plans.py).
            from core.question_plans import answer as plan_answer

            # A question about MIA herself isn't one about the person's records (core/self_knowledge.py).
            # A follow-up to a tool's answer is the model's, with that tool (core/conversation_state.follows_a_tool).
            planned = None if (_about_her(prompt) or tool_follow) else plan_answer(context, conversation, prompt)
            if planned is not None:
                said, _sheet = planned
                add_message(conversation, "assistant", said)
                return AssistantTurn(replies=([prepared.notice] if prepared.notice else []) + [said],
                                     route=f"plan: {_sheet.plan}")
            quick = None if tool_follow else _direct_lookup(context, prompt)
        if quick is not None:
            add_message(conversation, "assistant", quick)
            return AssistantTurn(replies=([prepared.notice] if prepared.notice else []) + [quick], route="code")
    from core import conversation_state

    # the model answers this one, so the plan's thread is over: "how much space do they need?" two turns after "I'm
    # thinking about getting goats" is no follow-up to the project picture (the live sweep, 2026-11-25)
    conversation_state.forget(conversation)
    notices = []
    if prepared.notice:
        add_message(conversation, "assistant", prepared.notice)
        notices.append(prepared.notice)

    if context.llm is None:
        _observe(context, conversation, prompt, [], llm_available=False)
        return AssistantTurn(replies=notices, llm_available=False, route="no model")
    started = time.monotonic()
    messages, tools = build_chat_request(context, conversation, prompt)
    used = memories_used(context, prompt, messages)
    from core.tool_loop import run as run_loop  # lookups combined into one answer (DEC-0052)

    reply = run_loop(context, context.llm, messages, tools, prompt, named_tool(context, prompt, tools))
    offered = [t.get("function", {}).get("name", "") for t in tools]
    if reply is None:
        _observe(context, conversation, prompt, offered, llm_available=False)
        return AssistantTurn(replies=notices, llm_available=False, route="model, no answer", tools_offered=offered)

    if reply.tool_calls:
        calls_to_execute, skipped_calls = split_safe_tool_calls(reply.tool_calls, context.assistant_actions)
        if skipped_calls:
            skipped_names = ", ".join(tc.name for tc in skipped_calls)
            log.warning("Skipped destructive tool call(s) bundled with other calls in one reply: %s", skipped_names)
        replies = list(notices)
        seen_calls = set()
        said_by: dict = {}
        from core import job_steps, orb_state

        steps: list = []
        for tool_call in calls_to_execute:
            same = (tool_call.name, json.dumps(tool_call.arguments or {}, sort_keys=True, default=str))
            if same in seen_calls and not tool_call.name.startswith(("log_", "add_", "record_")):
                continue  # the same call twice in one reply runs once ("the power is out" said its clock twice)
            if tool_call.name in _MARKS_DONE and _NOT_DONE.search(prompt) and not _DID_IT.search(prompt):
                # "I need to change the oil in the truck" is never the oil change done (the sixteenth live sweep)
                note = ("Not marked done: you said it still needs doing. Tell me once it's done, or say \"remind me "
                        "Saturday\" and I'll put it on your calendar.")
                if note not in replies:
                    add_message(conversation, "assistant", note)
                    replies.append(note)
                continue  # the same call twice in one reply runs once ("the power is out" said its clock twice)
            seen_calls.add(same)
            if tool_call.name not in offered:  # only a tool offered this turn runs (2026-11-10)
                log.warning("The model called %s, which wasn't offered this turn; not run.", tool_call.name)
                confirmation = "I got that mixed up on my end. Could you say it another way?"
            else:
                # each change a step of the job: said live on her orb, kept with how it ended (core/job_steps.py)
                cards_before = job_steps.pending_count(context)
                with orb_state.doing(job_steps.running_words(len(steps) + 1, len(calls_to_execute), tool_call.name)):
                    confirmation = context.assistant_actions.execute(context, tool_call.name,
                                                                     with_his_day(tool_call.name, tool_call.arguments,
                                                                                  prompt))
                steps.append(job_steps.step(tool_call.name, confirmation, cards_before,
                                            job_steps.pending_count(context)))
            if confirmation in said_by.get(tool_call.name, ()):
                continue  # the same tool to the same answer twice: said once (a write that ran is still said)
            if not tool_call.name.startswith(("log_", "add_", "record_")):
                said_by.setdefault(tool_call.name, set()).add(confirmation)
            add_message(conversation, "assistant", confirmation)
            replies.append(confirmation)
        called = calls_to_execute[0].name if calls_to_execute else ""
        offer = _observe(context, conversation, prompt, offered, tool_called=called, reply=" ".join(replies),
                         seconds=time.monotonic() - started)
        if offer:
            replies.append(offer)
        return AssistantTurn(replies=replies, used=used, route="model, tools", tools_offered=offered,
                             tools_called=[c.name for c in calls_to_execute], steps=job_steps.checklist(steps))

    from core.response_composer import polish, without_sheet_words

    # Her own words without the model's habitual "Sure!" first and "let me know" last, on every surface, not
    # only the phone (docs/CONVERSATION_REVIEW.md), and never "the fact sheet" (her working) said aloud. An offer of
    # hers to do something stays.
    content = with_offer(conversation, polish(without_sheet_words(reply.content), prompt))
    from core.claim_check import honest

    content = honest(context, prompt, content, keep=not _personal(conversation)
                     and not getattr(conversation, "off_record", False))  # never "I've added a reminder" (claim_check)
    earlier = [m.content for m in (getattr(conversation, "messages", None) or [])[-6:] if m.role == "user"]
    from core.offline_library import FROM_WHAT_YOU_KNOW
    from core.personality import only_example

    if FROM_WHAT_YOU_KNOW in content:  # the library's note to the model, said back (the live sweep): never to him
        content = content.replace(FROM_WHAT_YOU_KNOW, "").replace(
            "The offline library has no packs yet (they can be fetched on the Knowledge page).", "").strip() or ECHO_REPLY

    if echoes(content, prompt) or any(echoes(content, said) for said in earlier) or only_example(content):
        content = ECHO_REPLY  # never the person's own words, or a humor example alone, said back as if an answer
    if _garbled(content, context):
        content = GARBLED_REPLY  # never a tool call written out as the answer, even after the retry without tools
    add_message(conversation, "assistant", content)
    _observe(context, conversation, prompt, offered, reply=content, seconds=time.monotonic() - started,
             garbled=_garbled(reply.content))
    return AssistantTurn(replies=notices + [content], followup=plan_followup(context, conversation, prompt), used=used,
                         route="model", tools_offered=offered)


def _defines(text: str) -> bool:
    """Whether the JSON is a function definition: a "description" beside its name, never inside the arguments
    (the sixteenth review: a made-up call whose arguments had a description had leaked as raw JSON).
    Parameters that are a schema ("properties") make it a definition too."""
    import json

    try:
        whole = json.loads(text)
        schema = isinstance(whole, dict) and isinstance(whole.get("parameters"), dict) and "properties" in whole["parameters"]
        return isinstance(whole, dict) and ("description" in whole or schema)
    except ValueError:
        found = re.search(r'"(?:parameters|arguments|args|input)"\s*:', text)
        return bool(found) and ('"description"' in text[:found.start()]
                                or bool(re.match(r'\s*\{\s*"properties"', text[found.end():])))


def _garbled(content: str, context=None) -> bool:
    """Whether the model's reply is a tool call written as text instead of made (a malformed call); with a context, only
    when the name it gives is one of her tools (the twelfth review: a JSON example he asked for, {"name": "Zac"}, had
    been replaced).
    With a context: a call's shape (a name, then parameters, arguments, args or input), as the whole reply or one
    fenced block, naming one of her tools in any case or a made-up snake_case one; never {"name": "Zac", "age": 30}
    or a fenced example with words around it.
    The name may sit anywhere in the object; a fenced block counts only when it names one of her tools, a made-up
    snake_case name only unfenced with parameters or arguments.
    A function definition he asked for (a "description" beside its parameters) is an answer.
    A description inside the arguments is still a call (`_defines`).
    Inside qwen's <tool_call> tags too, and one of hers named with nothing else ({"name": "list_alarms"})."""
    from core.llm_manager import _looks_like_malformed_tool_call

    try:
        if not _looks_like_malformed_tool_call(content):
            return False
    except Exception:
        return False
    if context is None:
        return True
    from core.llm_manager import untagged

    text = untagged(content)  # inside qwen's <tool_call> tags too (the Fable review)
    fenced = re.fullmatch(r"```(?:json)?\s*(.+?)\s*```", text, re.S)
    if text.startswith("```") and not fenced:
        return False  # a fenced example with words around it is an explanation
    text = fenced.group(1) if fenced else text
    if not text.lstrip().startswith("{"):
        return False
    named = re.search(r'"(?:name|function|tool)"\s*:\s*"([\w.]+)"', text)  # wherever it sits (the fourteenth review)
    tools = {str(t).lower() for t in (getattr(getattr(context, "assistant_actions", None), "_actions", {}) or {})}
    if named and named.group(1).lower() in tools and re.fullmatch(r'\{\s*"(?:name|function|tool)"\s*:\s*"[\w.]+"\s*\}',
                                                                  text.strip()):
        return True  # {"name": "list_alarms"}: one of hers, called with nothing (the Fable review)
    if not named or not re.search(r'"(?:parameters|arguments|args|input)"\s*:', text):
        return False  # {"name": "Zac", "age": 30} is an answer
    name = named.group(1)
    if name.lower() in tools:
        return True  # one of hers, in any case
    # a made-up tool's snake_case name, only unfenced and with parameters or arguments: a fenced function-call example
    # he asked for ("get_current_weather") is an answer
    return (not fenced and "_" in name and bool(re.search(r'"(?:parameters|arguments)"\s*:', text))
            and not _defines(text))  # a function definition he asked for is an answer


def echoes(content: str, prompt: str) -> bool:
    """Pure logic. Whether the model's reply is only the person's own words back ("How's my training going this
    week?" answered with itself: the live check through the whole turn, 2026-11-24)."""
    def norm(text):
        return " ".join(re.findall(r"[a-z0-9']+", str(text or "").lower()))

    said = norm(content)
    return bool(said) and said == norm(prompt)


ECHO_REPLY = "I didn't get an answer together for that one. Ask me again, or in other words, and I'll try once more."
GARBLED_REPLY = ("I got that mixed up on my end and didn't do it. Say it again, maybe in other words, and I'll try "
                 "once more.")


def _observe(context, conversation, prompt: str, offered: list, **outcome) -> Optional[str]:
    """Where MIA stumbled this turn (core/failure_log.py); never in the way of the answer."""
    from core.failure_log import observe_turn

    try:
        return observe_turn(context, conversation, prompt, tools_offered=offered, **outcome)
    except Exception:
        log.exception("The failure log couldn't record this turn")
        return None


def memories_used(context, prompt: str, messages: list[dict]) -> list[dict]:
    """The memories the model was actually given this turn: the turn's
    memories that made it into the system message (an action request's
    lean prompt carries none)."""
    from core.assistant_chat import turn_memories

    system = messages[0]["content"] if messages and messages[0].get("role") == "system" else ""
    return [{"id": m.memory_id, "text": m.text, "category": m.category}
            for m in turn_memories(context, prompt) if m.text and m.text in system]


def run_followup(context: AppContext, conversation: Conversation, followup: Optional[Followup]) -> None:
    """The after-reply background job: memory extraction, or organizing
    a journal session. Call after the reply is spoken/sent."""
    if followup is None or context.llm is None:
        return
    apply_followup(context, conversation, followup, context.llm.generate(followup.prompt))
