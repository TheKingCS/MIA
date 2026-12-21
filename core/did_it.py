"""
core.did_it
=============

"I did X" (DEC-0148; Zac, 2026-11-08: "anything I talk about or say I did X today should be evaluated for how MIA
can incorporate it into missions or track it"). When the person says what they did ("I just put away the dishes
and started a load of laundry"), MIA's own code, no model:

- **keeps it**: each activity is a line in their own history (a `did` life event, sealed a line at a time), so
  Natural Momentum (core/momentum.py) can see what got done, in what order, and when;
- **counts it** toward a household routine it names ("laundry" counts toward the Laundry routine), through the
  same `routine.log` action the Household screen uses, so "undo that" takes it back;
- **completes** the one active mission that is that job ("I finished mowing the lawn" is the mission "Mow the
  lawn": `mission_for`, the same job words, sweep 192), through complete_mission;
- **offers once** what else it could count toward, one question, kept only on a yes: an open task with that name
  (`task.done`), a mission objective it matches (`objective.tick`), or, when it's something they keep doing that
  nothing tracks yet (said on another day in the last two weeks, or "I've been ..."), a new routine (`routine.add`).

A message that's only what they did is answered here (`reply`). One that also asks something goes to the model as
usual, and afterwards the activities are kept and the one offer made (`offer_after`), never counting a routine
there (the model may already have). The answer to an offer is read before the next turn (`answer_offer`). Never in a
private, journal or personal conversation; never "I did something stupid" (no vague or self-critical objects),
never "I didn't", and never a hurt to the body ("I got bit by a black widow", "I got a nosebleed"). "Did I feed the chickens today?" is read back from that history (`did_ask`), and "when did I last
feed the fish?" too (`last_did`), "what did I plant this year?" (`what_did`, sweep 232), and "how many books have I read this year?" from the books he said he finished
(`books_said`).
"""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

EVENT = "did"
REPEAT_DAYS = 14  # an untracked activity said on another day this recently is offered as a routine
_VERBS = ("did", "finished", "made", "cleaned", "washed", "started", "put away", "picked up", "cooked", "fed",
          "watered", "mowed", "fixed", "took out", "folded", "vacuumed", "swept", "mopped", "prepped", "prepared",
          "set out", "built", "planted", "harvested", "organized", "organised", "repaired", "changed", "emptied",
          "loaded", "unloaded", "ran", "walked", "practiced", "practised", "worked on", "painted", "sanded", "stained",
          "baked", "canned", "ordered", "paid", "scrubbed", "tidied", "dusted", "hung", "repotted", "weeded", "split",
          "stacked", "hauled", "collected", "delegated", "wrote", "read", "studied", "brewed", "packed", "charged",
          "cleared", "trimmed", "pruned", "replaced", "installed", "sorted", "filed", "got", "put",
          # the yard and the garden (sweep 238: "I spread 3 yards of mulch", "I pulled the onions" went to the model)
          "spread", "pulled", "dug", "tilled", "fertilized", "mulched", "raked", "edged", "seeded", "sprayed",
          "limed", "transplanted", "staked", "thinned", "turned")
_VERB = "|".join(sorted((re.escape(v) for v in _VERBS), key=len, reverse=True))
_LEAD = re.compile(r"^(?:and\s+|then\s+|also\s+|so\s+)*(?:i\s+(?:just\s+|already\s+|finally\s+|also\s+|then\s+)*"
                   r"|just\s+|already\s+|finally\s+)?(" + _VERB + r")\b\s*(.*)$")
_HABIT = re.compile(r"^i'?(?:ve| have)\s+been\s+([a-z]+ing)\b\s*(.*)$")
# What happens to a body or a mood is never a habit to track (a hundred-and-sixty-sixth mixed sweep, 2026-12-18: "I've
# been sneezing all day" was offered as a routine with a streak)
_SYMPTOM = re.compile(r"^(?:sneez|cough|feel|hurt|ach|itch|bleed|vomit|throw|wheez|sweat|shak|limp|struggl|crav|"
                      r"worr|stress|cry|hav|burp|swell|chok|strain|trembl|faint)\w*ing$", re.I)  # never running or waking up
_SPLIT = re.compile(r"\s*(?:,\s*(?:and\s+|then\s+)?|;\s*|\s+and then\s+|\s+then\s+|\s+and\s+(?=(?:i\s+)?(?:"
                    + _VERB + r")\b))\s*")
_VAGUE = re.compile(r"^(?:it|that|this|something|nothing|anything|everything|my best|wrong|so|a mistake|mistakes|"
                    r"a mess|a fool|an error|it all)\b")
# a change of mind is never something done (sweep 194: "I changed my mind about the dentist" was kept as done, "Noted")
_MIND = re.compile(r"\b(?:changed|made up) (?:my|our) minds?\b")
_NEGATIVE = re.compile(r"\b(?:didn'?t|did not|never|haven'?t|wasn'?t|couldn'?t|can'?t)\b")
# A hurt to the body is never something they did (a sweep of everyday emergencies, 2026-12-10: "I got bit by a black
# widow" and "I got a fishhook in my eye" had been kept as done, "Noted").
_HURT = re.compile(r"\bpulled (?:a|my) (?:muscle|back|hamstring|groin|calf|shoulder|neck)\b|\bgot (?:bit|bitten|stung|hurt|injured|cut|burn\w*|shocked|zapped|kicked|hit|stabbed|scratched|sick|"
                   r"poisoned|knocked|run over|stepped on|attacked|mauled|gored|trampled|crushed|caught)\b|\b(?:in|into) "
                   r"(?:my|his|her|their|the) (?:eyes?|ears?|nose|throat|mouth)\b|\b(?:fish ?hook|hook|splinter|nail|glass|"
                   r"thorn)\b.{0,25}\b(?:in|through|into) (?:my|his|her|their)\b|\bgot (?:a|an) (?:concussion|infection|"
                   r"rash|burn|cut|bite|sting|fever|tick)\b|"
                   # minor injuries said as they are (a fourteenth mixed sweep, 2026-12-14: "I got a nosebleed that
                   # won't stop" and "I got into poison ivy" were kept as done, "Noted")
                   r"\bgot (?:a |an |some )?(?:bad |nasty |little |big |small |terrible |awful )?(?:sunburn|nosebleed|"
                   r"bloody nose|blister|bruise|sprain|rash|welts?|hives|headache|migraine|cramp|splinter|"
                   r"sliver|(?:\w+ )?bites|stings)\b|\bgot into (?:some )?(?:poison ivy|poison oak|poison sumac|nettles?|"
                   r"a (?:wasp|bee|hornet)s? nest)\b")
# Something that went wrong, said with a doing verb, is a trouble to answer, never something done (a fifteenth mixed
# sweep, 2026-12-14: "I put bleach and ammonia together", "I put diesel in my gas truck", "I put my back out" and "I
# did the oil change and now it's leaking" were kept as done, "Noted")
_TROUBLE = re.compile(r"\b(?:wrong|too much|too many|by mistake|by accident|accidentally|shak(?:es|ing)|"
                      r"won'?t|isn'?t|aren'?t|doesn'?t|don'?t|didn'?t|not eating|bald|something to (?:my|his|her)|getting hot|venomous|"
                      r"septic|and (?:it|they|everything) (?:froze|got frosted)|frost (?:got|killed)|water out of (?:my|the|our) basement|leaking|flaking|cracking|smoking|overheating|dying|"
                      r"sick|hurt|my back out|electric fence|bleach and|ammonia|frozen turkey|diesel in (?:my|the|a) "
                      r"gas|gas(?:oline)? in (?:my|the|a) diesel|they'?re (?:hot|sick|dying|bald)|scared|virus|malware|hacked|scam|"
                      r"pop ?-?up|late fee|(?:pay )?raise|bonus|overdraft|bill i don'?t|save (?:up )?(?:some )?(?:money )?for|charged twice|charged double|stock up (?:before|for)|(?:trip|run) (?:to|into) town|"
                      r"never used|emergency fund|clear (?:some |the |a lot of )?(?:brush|land|undergrowth|thicket|brambles)|buck fever)\b")
# ...but only after a verb that doesn't mend it: "I fixed the leaking faucet" is done; "I need to clear brush" is
# a trouble to answer (a hundred-and-twenty-sixth mixed sweep, 2026-12-17), never a to-do noted, and "I got buck
# fever" a trouble too (the hundred-and-thirtieth), never "Noted"
_TROUBLE_LEAD = re.compile(r"^\s*(?:and |so |then )*i (?:just |accidentally |already )?(?:put|added|bought|did|packed|got|"
                           r"mixed|used|poured|planted|need to (?:get|know|stop|save|build|stock|make|clear))\b")
_YES = re.compile(r"^\s*(?:yes|yeah|yep|yup|sure|ok(?:ay)?|please|do it|go ahead|track it|count it|make it one|"
                  r"yes please)[.!\s]*$", re.I)
_COUNTING = frozenset({"times", "time", "days", "day", "week", "weeks", "minutes", "hours"})
_NAME_STOP = frozenset({"the", "a", "an", "my", "our", "some", "just", "been", "today", "this"})
_STOP = frozenset({"the", "a", "an", "my", "our", "some", "of", "up", "away", "out", "load", "loads", "all", "today",
                   "this", "morning", "just", "for", "to", "and", "in", "on", "at", "with", "it", "them", "off"})


def _clean(text: str) -> str:
    """Pure logic. Lowercase, curly quotes straightened, spaces tidied, the closing punctuation off."""
    text = (text or "").replace("’", "'").lower()
    return " ".join(text.split()).strip(" .!")


# A request, never a report: "put the vet appointment on the calendar for Friday at 2pm" reads like "put away the
# dishes" (live check through the whole turn, 2026-11-24: it was noted as done)
# a shopping or grocery list's too ("put eggs on my shopping list"), never "everything on my to-do list" done
_REQUEST = re.compile(r"\b(?:on|to|in|onto) (?:the|my) (?:to[- ]?do |task |job |chore |mission )?(?:calendar|schedule|list|"
                      r"missions)\b|\b(?:on|to|onto) (?:the|my|our) "
                      r"(?:shopping|grocery|groceries) list\b|\bremind me\b|\bschedule\b|"
                      r"\b(?:for|on|next|this) (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|tomorrow|"
                      r"week|month)\b|\bat \d{1,2}(?::\d{2})?\s*(?:am|pm)?\b|"
                      # a command to her, never a thing he did (a sweep, 2026-12-03: "read my messages" was noted done)
                      r"^\s*(?:hey mia,? )?(?:please )?(?:read|show|tell|give|check|open|play|list|find|get)(?: me)? "
                      r"(?:my|the|our|any) (?:new )?(?:messages|texts|e-?mails?|mail|notes|inbox|news|notifications|"
                      r"alarms|timers|calendar|list|reminders)\b(?:\s+please)?\s*[.!?]*\s*$|"
                      # "read me my last note", "find my note about the pump", "show me the latest list" (sweep 231: "read
                      # me my last note" was kept as a thing he did): an asking start, never a past activity
                      r"^\s*(?:hey mia,? )?(?:please )?(?:(?:read|show|tell|give|find|get|play) me\b|(?:read|show|find|"
                      r"open|delete|remove) (?:my|the|our) (?:last|latest|newest|recent|first|note|notes|list)\b)",
                      re.I)  # the whole message


# A workout is the workout log's (log_workout), never a noted activity: "I did 30 pushups and a 2 mile run" was noted
# here, so "how's my training going?" found no workouts (live check through the whole turn, 2026-11-25)
_EXERCISE = re.compile(r"\b(push-?ups?|pull-?ups?|sit-?ups?|chin-?ups?|squats?|lunges?|burpees?|planks?|reps?|"
                       r"sets? of|lifted|bench(?:ed)?|deadlift\w*|ran|run|jog\w*|sprints?|mile run|\d+ ?(?:k|km|miles?) "
                       r"(?:run|walk|hike)|worked out|work ?out|exercis\w*|cardio|yoga|stretch\w*)\b", re.I)


# "did my son feed the dog", "did the dog get its shot", "did Mom call": a question about someone or something else, a
# verb after its subject; never "did the dishes", "did the laundry this morning" or "did my homework and the dishes"
# (the sixteenth review: spoken questions come with no "?")
_ASKS_OF_SOMEONE = re.compile(  # any subject, then a verb from the list: "Did Christmas shopping" stays done (the review)
    r"^\s*(?:[Hh]ey [Mm]ia,? )?(?:[Dd]id|[Hh]as|[Hh]ave) (?:(?:[Tt]he|[Mm]y|[Oo]ur|[Hh]is|[Hh]er|[Tt]heir) [a-z']+|[A-Z][A-Za-z]+|mom|dad|grandma|grandpa) "
    r"(?:get|got|come|came|call|text|email|write|answer|feed|finish|eat|take|pay|leave|send|bring|fix|do|make|show|win|"
    r"lose|arrive|clean|check|close|lock|start|stop|need|want|say|see|hear|know|walk|water|mow|pick|drop|run|work|"
    r"happen|break|die|lay|hatch|go|ship|deliver|order|sign|reply|respond|wake|sleep|move|visit|stop by|been|buy|cook|"
    r"put|give|return|use|find|fall|drink|bake|sell|tell|ask|forget|remember|hit|let|show up|text back|call back)\b")


def activities(text: str) -> tuple[list[str], bool]:
    """Pure logic. The activities a person says they did, each as said ("put away the dishes"), and whether that's
    all the message is (nothing else in it, no question). "I've been running" is a habit: ("been running"). None for
    a negative, a question ("did I ...?", "did the chickens get fed", "did my son feed the dog": `_ASKS_OF_SOMEONE`;
    never "did the dishes",
    a statement), a vague or self-critical object, a request (`_REQUEST`: the calendar, a reminder, a
    day or a time ahead), a workout (`_EXERCISE`: the workout log's), a hurt to the body (`_HURT`: "I got bit by a
    spider", "a fishhook in my eye"), or something gone wrong (`_TROUBLE`: "I put diesel in my gas truck", "I did the
    oil change and now it's leaking"). How a body or a mood is (`_SYMPTOM`: "I've been sneezing all day",
    "I've been feeling tired") is never a habit (sweep 166), and a change of mind (`_MIND`: "I changed my mind about
    the dentist") is never done (sweep 194)."""
    said = _clean(text)
    if not said or _NEGATIVE.search(said) or _REQUEST.search(said) or _EXERCISE.search(said) or _HURT.search(said) \
            or _MIND.search(said) \
            or (_TROUBLE_LEAD.match(said) and _TROUBLE.search(said)):
        return [], False
    if re.match(r"^\s*(?:hey mia,? )?(?:did|have|has|do|does|was|were)\s+(?:i|we|you|they|he|she|it|someone|anyone)\b",
                str(text or ""), re.I) or re.match(
                    r"^\s*(?:did|have|has) (?:the|my|our) [a-z' ]{2,30}? (?:get|got|been) \w+(?:ed|en)\b", str(text or ""), re.I) \
            or _ASKS_OF_SOMEONE.match(str(text or "")):
        # "did I take my meds?" is a question, never kept as done (the fourteenth review); "did the dishes" is a
        # statement and stays one (the fifteenth)
        return [], False
    habit = _HABIT.match(said.rstrip("?"))
    if habit and _SYMPTOM.match(habit.group(1)):
        return [], False  # "I've been sneezing all day" is how he is, never a routine
    if habit:
        what = f"{habit.group(1)} {habit.group(2)}".strip()
        return ([f"been {what}"], "?" not in said) if not _VAGUE.match(habit.group(2) or "x") else ([], False)
    parts = [p for p in _SPLIT.split(said.rstrip("?")) if p]
    found, whole = [], "?" not in said
    for part in parts:
        m = _LEAD.match(part)
        if not m or not m.group(2) or _VAGUE.match(m.group(2)):
            whole = False
            continue
        found.append(f"{m.group(1)} {m.group(2)}".strip())
    if found and not _LEAD.match(parts[0]):
        whole = False
    return found, whole and bool(found)


def key(what: str) -> str:
    """Pure logic. What an activity is, for counting repeats: its words without the little ones, each singular
    ("put away the dishes" and "put the dishes away" are both "put dish")."""
    words = (re.sub(r"'s$|'$", "", w) for w in re.findall(r"[a-z']+", (what or "").lower()))  # tomorrow's -> tomorrow
    return " ".join(_singular(w) for w in words if w and w not in _STOP)


def _singular(word: str) -> str:
    """Pure logic. A word without a plural ending, roughly (dishes -> dish, plants -> plant, tomatoes -> tomato and
    potatoes -> potato, sweep 293: they had been "tomatoe", never meeting "12 tomato seedlings")."""
    if len(word) > 5 and word.endswith("oes"):
        return word[:-2]
    if len(word) > 4 and word.endswith("es") and word[-3] in "sxhz":
        return word[:-2]
    return word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word


def _words(text: str) -> set:
    """Pure logic. An activity's or a name's meaningful words, singular."""
    return set(key(text).split())


def _routines(context) -> list:
    """The active household routines (recurring-mission templates in the Household category)."""
    book = getattr(context, "recurring_missions", None)
    if book is None:
        return []
    return [t for t in book.all_templates() if t.category == "Household" and t.active]


def routine_for(context, what: str):
    """The household routine an activity names (every word of the routine's name is in it: "a load of laundry"
    counts toward Laundry), or None."""
    words = _words(what)
    matches = [t for t in _routines(context) if _words(t.name) and _words(t.name) <= words]
    return max(matches, key=lambda t: len(_words(t.name)), default=None)


def _stem(word: str) -> str:
    """Pure logic. A word without its verb ending, roughly, so "fixed" meets "fix" and "walking" meets "walk"."""
    for end in ("ing", "ed", "e"):
        if word.endswith(end) and len(word) - len(end) >= 3:
            return word[: -len(end)]
    return word


def _close(what: str, name: str) -> bool:
    """Pure logic. Whether an activity and a task's or objective's name are about the same thing: all of a short
    name's words (one or two), or two of a longer one's, by their stems ("fixed the gate" is "Fix the gate"); numbers
    don't count ("Walk the dog 10 times")."""
    words = {_stem(w) for w in _words(what)}
    wanted = {_stem(w) for w in _words(name) if len(w) >= 3 and not w.isdigit() and w not in _COUNTING}
    shared = words & wanted
    return bool(wanted) and (shared == wanted if len(wanted) <= 2 else len(shared) >= 2)


def evaluate(context, what: str, today: Optional[date] = None, habit: bool = False) -> Optional[dict]:
    """How MIA could count an activity that no routine counts: {kind (the action), params, line (the question)}, or
    None. In order: an open task with that name, an objective of an active mission it matches (a tally not yet
    reached), then something done again and nothing tracks, as a new routine."""
    tasks = getattr(context, "tasks", None)
    for t in (tasks.all_tasks() if tasks is not None else []):
        if not t.done and _close(what, t.title):
            return {"kind": "task.done", "params": {"task_id": t.task_id},
                    "line": f"Is that your task “{t.title}”? Want me to mark it done?"}
    missions = getattr(context, "missions", None)
    for m in (missions.all_missions() if missions is not None else []):
        if m.status != "active" or m.recurring_template_id:
            continue
        for i, o in enumerate(m.objectives):
            if o.metric_type == "tally" and o.progress < o.target and _close(what, o.description):
                return {"kind": "objective.tick", "params": {"mission_id": m.mission_id, "index": i, "amount": 1},
                        "line": f"That counts toward “{o.description}” on your mission {m.name}. Want me to count it?"}
    name = _routine_name(what)
    if habit:
        return {"kind": "routine.add", "params": {"name": name, "times": 1, "every": "day"},
                "line": f"Want me to track {name.lower()} as a routine, with a streak?"}
    days = _days_done(context, key(what), today or date.today())
    if days:
        return {"kind": "routine.add", "params": {"name": name, "times": 1, "every": "day" if len(days) >= 2 else "week"},
                "line": f"You did that on {len(days) + 1} days lately. Want me to make {name.lower()} a routine, "
                        "with a streak?"}
    return None


def _routine_name(what: str) -> str:
    """Pure logic. A routine's name from an activity: its words without the articles and "been", the first
    capitalised ("put away the dishes" -> "Put away dishes"; "been running every morning" -> "Running every
    morning")."""
    words = [w for w in re.findall(r"[a-z']+", what.lower()) if w not in _NAME_STOP]
    text = " ".join(words) or what
    return text[:1].upper() + text[1:60]


def _days_done(context, wanted: str, today: date) -> set:
    """The other days in the last REPEAT_DAYS the person said they did this (by its key), today left out."""
    from core.life_events import events_for

    since = (today - timedelta(days=REPEAT_DAYS)).isoformat()
    try:
        found = events_for(context, since=since, types=[EVENT])
    except Exception:
        log.exception("Couldn't read the history for repeats")
        return set()
    return {e.at[:10] for e in found if (e.payload or {}).get("key") == wanted and e.at[:10] != today.isoformat()}


# "did I feed the chickens today?" read back from what he said he did (a whole-turn sweep, 2026-12-03: it went to the
# model)
DID_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:did|have) (?:i|we) (?:already |remember to |get to )?(?P<what>[a-z][a-z' -]{2,40}?)"
                     r"(?: (?P<when>today|yesterday|this morning|tonight|this week))?\s*[?.!]*\s*$", re.I)
_PAST = {"feed": "fed", "do": "did", "take": "took", "make": "made", "run": "ran", "buy": "bought", "pay": "paid",
         "sweep": "swept", "hang": "hung", "put": "put", "split": "split", "get": "got", "set": "set", "give": "gave",
         "shut": "shut", "lock": "locked", "close": "closed", "check": "checked", "collect": "collected",
         "gather": "gathered", "water": "watered", "clean": "cleaned", "mow": "mowed", "fix": "fixed",
         "change": "changed", "empty": "emptied", "call": "called", "order": "ordered", "plant": "planted"}


# "when did I last feed the fish?" (a whole-turn sweep, 2026-12-03: the upkeep tool had answered "which task on which
# thing?"): the last time he said he did it
LAST_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:when did (?:i|we) last|when was the last time (?:i|we)) (?P<what>[a-z][a-z' -]{2,40}?)"
                      r"\s*\??\s*$", re.I)
LAST_DAYS = 365
# "what did I plant this year?", "what have I fixed this month?" (sweep 232: the model's): the things of that kind
# he said he did in the span; money's verbs ("make", "buy", "spend") stay with the money routes
WHAT_ASK = re.compile(r"^\s*(?:hey mia,? )?what (?:did|have) (?:i|we) (?P<verb>plant|harvest|fix|repair|build|paint|sow|"
                      r"plant(?:ed)?|harvest(?:ed)?|fix(?:ed)?|repair(?:ed)?|buil[dt]|paint(?:ed)?|sow(?:n|ed)?)"
                      r"(?: so far)? (?P<span>this (?:year|month|week|season|spring|summer|fall)|last (?:year|month|week))"
                      r"\s*[?.!]*\s*$", re.I)
_VERB_PAST = {"plant": "planted", "harvest": "harvested", "fix": "fixed", "repair": "repaired", "build": "built",
              "built": "built", "paint": "painted", "sow": "sowed", "sown": "sowed", "sowed": "sowed"}


def what_did(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """For "what did I plant this year?" (sweep 232): each thing he said he planted (harvested, fixed, built...) in
    that span, the newest first with its day, each said once; None when his words don't ask it or nothing he said
    matches, so the model and the other records keep it."""
    from core.life_events import events_for

    found = WHAT_ASK.match(str(words or ""))
    if not found:
        return None
    raw = found.group("verb").lower()
    verb = _VERB_PAST.get(raw) or _VERB_PAST.get(re.sub(r"(?:ed|n)$", "", raw), raw)
    today = today or date.today()
    span = found.group("span").lower()
    if span.endswith("week"):
        first = today - timedelta(days=today.weekday()) - (timedelta(days=7) if span.startswith("last") else timedelta())
    elif span.endswith("month"):
        first = today.replace(day=1)
        if span.startswith("last"):
            first = (first - timedelta(days=1)).replace(day=1)
    else:  # a year or a season: since the year began (last year's whole year)
        first = today.replace(month=1, day=1) if not span.startswith("last") else today.replace(year=today.year - 1,
                                                                                               month=1, day=1)
    end = today if span.startswith("this") else {"week": first + timedelta(days=6),
                                                  "month": today.replace(day=1) - timedelta(days=1),
                                                  "year": today.replace(month=1, day=1) - timedelta(days=1)}[span.split()[1]]
    try:
        events = events_for(context, since=first.isoformat(), until=end.isoformat(), types=[EVENT])
    except Exception:  # noqa: BLE001  no history to read: the model's
        log.exception("Couldn't read what he did")
        return None
    seen, lines = set(), []
    for e in sorted(events, key=lambda e: e.at, reverse=True):
        what = re.sub(r"^Did:\s*", "", str(e.summary or ""))
        rest = re.sub(rf"^{verb}\s+", "", what, flags=re.I)
        if rest == what:
            continue
        rest = re.sub(r"\s+(?:today|yesterday|this morning|this afternoon|tonight)$", "", rest, flags=re.I)
        if rest.lower() in seen:
            continue
        seen.add(rest.lower())
        lines.append(f"{rest} ({_day_said(e.at[:10], today)})")
    if not lines:
        return None
    return f"You told me you {verb}: " + "; ".join(lines[:12]) + "."


def last_did(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """For "when did I last feed the fish?": the last day he said he did it (his `did` history, by the activity's
    words, the verb in its past form; a verb alone, "when did I last mow?", finds what he mowed: sweep 238) within
    LAST_DAYS; None when his words don't ask it or nothing matches (an upkeep
    task's last time is core/maintenance_said's, a bill's the budget's)."""
    from core.life_events import events_for

    found = LAST_ASK.match(str(words or ""))
    if not found:
        return None
    asked = found.group("what").lower().split()
    verb = _PAST.get(asked[0]) or next((asked[0] + end for end in ("ed", "d") if asked[0] + end in _VERBS), asked[0])
    wanted = set(key(" ".join([verb] + asked[1:])).split())
    if not wanted or (len(wanted) < 2 and verb == asked[0]):  # one word only when it's a verb ("mow", sweep 238)
        return None
    today = today or date.today()
    try:
        events = events_for(context, since=(today - timedelta(days=LAST_DAYS)).isoformat(), types=[EVENT])
    except Exception:  # noqa: BLE001  no history to read: the model's
        log.exception("Couldn't read what he did")
        return None
    hits = sorted(((e.at, e) for e in events if wanted <= set(str((e.payload or {}).get("key", "")).split())),
                  key=lambda h: h[0], reverse=True)
    if not hits:
        return None
    what = " ".join([verb] + asked[1:])
    if len(asked) == 1:  # "when did I last mow?": what he said he mowed ("mowed the lawn"), never "you mowed was"
        said = re.sub(r"^Did:\s*", "", str(getattr(hits[0][1], "summary", "") or getattr(hits[0][1], "title", "") or ""))
        said = re.sub(r"\s+(?:today|yesterday|this morning|this afternoon|tonight)$", "", said.strip())
        what = said or what
    return f"The last time you told me you {what} was {_day_said(hits[0][0][:10], today)}."


def did_ask(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """For "did I feed the chickens today?": whether he said he did it that day (his `did` history, by the activity's
    words, the verb in its past form), else when he last did, within REPEAT_DAYS; None when his words don't ask this,
    name nothing he could have said he did (a feeling, a thought) or a dose (his health record's), or when nothing he's
    said he did matches (pay, mail, eggs and the stove are other records' or the model's: the fourteenth review).
    "This week" says how many times and the last one ("the last today", never "on today": `_on`, sweep 288); a day's
    yes gives the time on a 12-hour clock ("at 3:06 PM", `_clock`, sweep 290)."""
    from core.life_events import events_for

    found = DID_ASK.match(str(words or ""))
    if not found:
        return None
    asked = found.group("what").lower().split()
    if not asked or asked[0] in ("i", "you", "we", "it", "that", "this", "ever", "really", "just", "not", "say",
                                 "tell", "mention", "forget", "miss", "lose", "win", "like", "love", "think", "know"):
        return None
    if re.search(r"\b(?:meds?|medications?|medicines?|pills?|vitamins?|insulin|dose|shot)\b", " ".join(asked)):
        return None  # a dose is his health record's (doses taken), never this history's
    verb = _PAST.get(asked[0], asked[0])
    wanted = set(key(" ".join([verb] + asked[1:])).split())
    if len(wanted) < 2:
        return None  # a verb alone ("did I eat?") is the model's
    today = today or date.today()
    when = (found.group("when") or "today").lower()
    day = today - timedelta(days=1) if when == "yesterday" else today
    since = (today - timedelta(days=REPEAT_DAYS)).isoformat()
    try:
        events = events_for(context, since=since, types=[EVENT])
    except Exception:  # noqa: BLE001  no history to read: the model's
        log.exception("Couldn't read what he did")
        return None
    hits = sorted((e.at for e in events if wanted <= set(str((e.payload or {}).get("key", "")).split())), reverse=True)
    if not hits:
        return None  # nothing he's said he did matches: another record's (pay, mail, eggs) or the model's, never a guess
    what = " ".join([verb] + asked[1:])
    if when == "this week":
        start = (today - timedelta(days=today.weekday())).isoformat()
        week = [at for at in hits if at[:10] >= start]
        return (f"Yes: you said you {what} {len(week)} time{'s' if len(week) != 1 else ''} this week, the last "
                f"{_on(_day_said(week[0][:10], today))}." if week else
                f"Not that you've told me this week. The last time you said you {what} was {_day_said(hits[0][:10], today)}.")
    on_day = [at for at in hits if at[:10] == day.isoformat()]
    if on_day:
        clock = _clock(on_day[0][11:16])
        return f"Yes: you said you {what} {when}" + (f", at {clock}." if clock else ".")
    return (f"Not that you've told me {when}. The last time you said you {what} was "
            f"{_day_said(hits[0][:10], today)}.")


def _clock(hhmm: str) -> str:
    """Pure logic. "15:06" as "3:06 PM", "09:00" as "9 AM" (sweep 290: "at 15:06"; calendar_move.clock_said's words);
    "" when it isn't a time."""
    from core.calendar_move import clock_said

    return clock_said(hhmm) if re.fullmatch(r"\d{1,2}:\d{2}", hhmm or "") else ""


def _on(day: str) -> str:
    """Pure logic. A said day with "on" before it, but "today" and "yesterday" bare (sweep 288: "the last on today")."""
    return day if day in ("today", "yesterday") else "on " + day


def _day_said(iso: str, today: date) -> str:
    """Pure logic. A day as said: today, yesterday, a weekday this week, else the date."""
    day = date.fromisoformat(iso)
    gap = (today - day).days
    if gap == 0:
        return "today"
    if gap == 1:
        return "yesterday"
    return f"{day:%A}" if gap < 7 else f"{day:%b} {day.day}"


# "how many books have I read this year?" (a whole-turn sweep, 2026-12-04: it went to the model): the books he said
# he finished, from his `did` history
BOOKS_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:how many books (?:have|did) (?:i|we) (?:read|finish(?:ed)?)|what books "
                       r"(?:have|did) (?:i|we) (?:read|finish(?:ed)?))(?: (?P<when>this year|this month|so far(?: this "
                       r"year)?|lately|in \d{4}))?\s*[?.!]*\s*$", re.I)
_BOOK_DONE = re.compile(r"^(?:finished reading|finished the book|read the book|done reading) (?P<title>.{2,80})$", re.I)
_BOOK_STARTED = re.compile(r"^(?:started|began|am|i'm) (?:reading|on) (?P<title>(?!(?:the|a|my|this|that) book$|it$).{2,80})$",
                           re.I)
# a finished book said without its title ("I finished reading the book", "done reading it")
_NO_TITLE = re.compile(r"(?:the|a|my|this|that|his|her) (?:book|novel|audiobook)|it|that|this", re.I)


_SMALL = {"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to", "with"}


def _title(said: str) -> str:
    """Pure logic. A book's title as he said it, capitalized as titles are ("the encyclopedia of country living" is
    "The Encyclopedia of Country Living"); a word he capitalized himself is left as he wrote it."""
    words = said.split()
    return " ".join(w if w[:1].isupper() else w if (i and w.lower() in _SMALL) else w[:1].upper() + w[1:]
                    for i, w in enumerate(words))


def books_said(context, text: str, today: Optional[date] = None) -> Optional[str]:
    """For "how many books have I read this year?": the books he said he finished ("I finished reading ...", kept as
    his `did` history) in the period asked (this year by default, this month, a year named), each once, newest
    first. A book finished without its title ("I finished reading the book") is the one he last said he started
    ("I started reading Dune"), else left out (sweep 224: it had been kept as "The Book"). None when the words aren't
    this; with none, how to tell her."""
    from core.life_events import events_for

    found = BOOKS_ASK.match((text or "").replace("\u2019", "'"))
    if not found:
        return None
    today = today or date.today()
    when = (found.group("when") or "this year").lower()
    year = re.search(r"\d{4}", when)
    if year:
        start, end, span = date(int(year.group(0)), 1, 1), date(int(year.group(0)), 12, 31), f"in {year.group(0)}"
    elif when == "this month":
        start, end, span = today.replace(day=1), today, "this month"
    elif when == "lately":
        start, end, span = today - timedelta(days=90), today, "in the last three months"
    else:
        start, end, span = today.replace(month=1, day=1), today, "this year"
    try:
        events = events_for(context, since=start.isoformat(), until=end.isoformat(), types=[EVENT])
    except Exception:  # noqa: BLE001 - a history that can't be read says nothing, never a wrong count
        log.exception("Couldn't read the books finished")
        return None
    titles: dict = {}
    reading = ""  # the book he last said he started ("I started reading Dune"), for "I finished the book"
    for e in sorted(events, key=lambda e: e.at):
        what = str(e.summary or "").removeprefix("Did: ").strip().rstrip(".")
        started = _BOOK_STARTED.match(what)
        if started:
            reading = started.group("title").strip()
            continue
        book = _BOOK_DONE.match(what)
        if book:
            title = book.group("title").strip()
            if _NO_TITLE.fullmatch(title):  # "the book", "it": the one he started, else no title to keep (sweep 224:
                if not reading:  # "I finished reading the book" was kept as "The Book")
                    continue
                title, reading = reading, ""
            titles.pop(title.lower(), None)
            titles[title.lower()] = (title, e.at[:10])  # the newest finish last, read newest first below
    titles = dict(reversed(list(titles.items())))
    if not titles:
        return (f"No books finished {span} that you've told me about. When you finish one, say \"I finished reading "
                "The Encyclopedia of Country Living\" and I'll keep it.")
    rows = list(titles.values())
    named = "; ".join(f"{_title(t)} ({date.fromisoformat(on):%b} {date.fromisoformat(on).day})"
                      for t, on in rows[:10])
    return (f"{len(rows)} book{'s' if len(rows) != 1 else ''} finished {span}: {named}"
            + (f", and {len(rows) - 10} more" if len(rows) > 10 else "") + ".")


def _keep(context, what: str) -> None:
    """One activity as a line in the person's own history (their personal log, else the household's), with the
    source "assistant", one the Life State schema knows (it was "said" before, which broke the export)."""
    from core import life_events

    where = getattr(context, "personal_life_events", None) or getattr(context, "life_events", None)
    life_events.record(where, EVENT, f"Did: {what}", payload={"key": key(what)}, source="assistant")


def _private(conversation) -> bool:
    """Whether this conversation is one MIA never takes from (core/life_notes.py's rule: off the record, the journal,
    a private turn, a personal mode)."""
    from core.life_notes import _private as private

    return private(conversation)


def _run(context, kind: str, params: dict) -> str:
    """Does an action as the person (proposed and approved in one step, as their own words asked), and says what
    happened; ActionError's words when it's refused."""
    from core.actions import ActionError

    actions = getattr(context, "actions", None)
    if actions is None:
        return "I can't do that here."
    try:
        done = actions.approve(context, actions.propose(context, kind, params, proposed_by="person").proposal_id)
    except ActionError as problem:
        return str(problem)
    return done.result if done.status == "executed" else str(done.result or "That didn't go through.")


def _offer_for(context, conversation, found: list, habit: bool) -> Optional[str]:
    """The one question for the first activity a routine doesn't name (a routine's is counted, by this code or the
    model), kept on the conversation for its answer."""
    for what in found:
        if routine_for(context, what) is not None:
            continue
        offer = evaluate(context, what, habit=habit)
        if offer is not None:
            conversation.pending_track = {**offer, "what": what, "at": datetime.now().isoformat(timespec="seconds")}
            return offer["line"]
    return None


def _passing(context, prompt: str) -> bool:
    """Whether a passing mention (core/passing_mentions.py) is about a record MIA keeps ("paid the electric bill",
    "changed the mower's oil"): that offer is the better one, so this steps aside."""
    from core.passing_mentions import detect_offer

    try:
        return detect_offer(prompt, context) is not None
    except Exception:
        log.exception("Couldn't check for a passing mention")
        return False


_DONE_LEAD = re.compile(r"^(?:just |finally )?(?:finished|done with|completed|did|got done)\s+", re.I)
_JOB_FILLER = {"the", "a", "an", "my", "our", "his", "her", "their", "up", "off", "out"}


def _stem(word: str) -> str:
    """Pure logic. A word without its -ing or -ed ("mowing" and "mowed" are mow, "cutting" is cut, "cleaned" is
    clean), so a thing done matches the job as it was named."""
    for end in ("ing", "ed"):
        if word.endswith(end) and len(word) > len(end) + 2:
            base = word[: -len(end)]
            if len(base) > 2 and base[-1] == base[-2] and base[-1] not in "lsz":
                base = base[:-1]  # "cutting" is cut, never "cutt"; "falling" stays fall
            return base
    return word


def _job_words(text: str) -> set:
    """Pure logic. The words that name a job ("finished mowing the lawn" and "Mow the lawn" are both {mow, lawn})."""
    said = _DONE_LEAD.sub("", str(text or "").lower().strip())
    return {_stem(w) for w in re.findall(r"[a-z]+", said) if w not in _JOB_FILLER}


def mission_for(context, what: str):
    """The one active mission of his this activity is ("finished mowing the lawn" is the mission "Mow the lawn": the
    same job words), or None (none, or more than one)."""
    missions = getattr(context, "missions", None)
    if missions is None:
        return None
    try:
        active = [m for m in missions.all_missions() if getattr(m, "status", "active") == "active"]
    except Exception:  # noqa: BLE001  no missions then
        return None
    words = _job_words(what)
    if not words:
        return None
    matched = [m for m in active if _job_words(m.name) == words]
    return matched[0] if len(matched) == 1 else None


def reply(context, conversation, prompt: str) -> Optional[str]:
    """A message that's only what they did: each activity kept, routines counted, an active mission it is completed
    (`mission_for`, sweep 192), one offer for the rest, and the reply in words (in his own capitals, sweep 235); None when
    it isn't one or it's private. When the one thing said is about a kept record's page ("I fertilized the tomato bed"
    with a Tomato Bed page: a note offer), that offer is the one made, asked after "Noted: ..." and marked shown so a yes carries it out
    (sweep 270: it had stepped aside, sending the whole message to the model); any other passing offer (a bill paid,
    a cost) or more than one thing said still steps aside for the model."""
    if conversation is None or _private(conversation):
        return None
    found, whole = activities(prompt)
    if not found or not whole:
        return None
    passing = getattr(conversation, "pending_offer", None)
    if passing is not None and (getattr(passing, "kind", "") != "note" or len(found) != 1):
        return None  # a bill paid, a cost, two things: the model's, which can run each (as before sweep 270)
    if passing is None and _passing(context, prompt):
        return None  # an offer this turn didn't set up (no pre-turn ran): the model's, with it, as before
    habit = found[0].startswith("been ")
    counted, noted = [], []
    for what in found:
        _keep(context, what)
        template = None if habit else routine_for(context, what)
        mission = None if habit or template is not None else mission_for(context, what)
        if template is not None:
            counted.append(_run(context, "routine.log", {"template_id": template.template_id}))
        elif mission is not None and getattr(context, "assistant_actions", None) is not None:
            # "I finished mowing the lawn" with the mission "Mow the lawn" open (sweep 192: only noted, still open)
            counted.append(context.assistant_actions.execute(context, "complete_mission", {"name": mission.name}))
        else:
            noted.append(what)
    # his own words' capitals said back ("fed Rex", never "fed rex": sweep 235); what was kept stays as kept
    shown = [(re.search(re.escape(w), prompt.replace("’", "'"), re.I) or [w])[0] for w in noted]
    lines = counted + ([f"Noted: {', '.join(shown)}."] if noted and not habit else [])
    if habit:
        lines.append(f"Good to know you've {found[0]}.")
    if counted:
        lines.append("(Say “undo that” to take it back.)")
    from core import momentum

    following = None if momentum.in_flow(context) else momentum.next_in_chain(context, key(found[-1]))
    if passing is not None and not getattr(passing, "shown", False) and getattr(passing, "question", ""):
        passing.shown = True  # the record's own offer (a page note, a bill paid), read on his yes (core/talk_it_out)
        lines.append(passing.question)
        conversation.did_handled = prompt
        return " ".join(lines)
    offer = _offer_for(context, conversation, found, habit)
    if offer:
        lines.append(offer)
    elif following:
        lines.append(f"Often after that you {following}.")
    conversation.did_handled = prompt
    return " ".join(lines)


def offer_after(context, conversation, prompt: str) -> Optional[str]:
    """After MIA's reply to a message that also said what they did: the activities kept, and one offer for one a
    routine doesn't name. None when the turn was handled here already, it's private, or there's nothing to offer."""
    if conversation is None or _private(conversation) or getattr(conversation, "did_handled", None) == prompt:
        return None
    if getattr(conversation, "pending_note", None) or getattr(getattr(conversation, "pending_offer", None), "shown",
                                                              False):
        return None  # she already asked something this turn (life notes, a passing mention): one question at a time
    found, _whole = activities(prompt)
    if not found:
        return None
    for what in found:
        _keep(context, what)
    return _offer_for(context, conversation, found, found[0].startswith("been "))


def answer_offer(context, conversation, prompt: str) -> Optional[str]:
    """Before a turn: a yes to MIA's offer does it (as the person, undoable); anything else lets it go."""
    pending = getattr(conversation, "pending_track", None) if conversation is not None else None
    if not pending:
        return None
    conversation.pending_track = None
    if not _YES.match(prompt or ""):
        return None
    params = dict(pending["params"])
    if pending["kind"] == "routine.add":
        params["times"] = str(params.get("times", 1))
    said = _run(context, pending["kind"], params)
    return f"{said} (Say “undo that” to take it back.)"
