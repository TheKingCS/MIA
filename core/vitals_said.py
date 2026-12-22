"""
core.vitals_said
================

What it is: his health said in passing, answered in code (a hundred-and-eighty-eighth mixed day, 2026-12-18: each of
these went to the model). What it does:

- **A blood pressure reading** ("my blood pressure is 128 over 82", "BP was 135/88 this morning") is kept as a health
  record (add_health_record, "Blood pressure", today, "128/82 mmHg") and read by the American Heart Association's
  adult bands (`band`); "is 128 over 82 good?" is only read, nothing kept. A reading of 180 or more, or 120 or more
  below, never reaches here: core/first_aid_floor answers it first.
- **A dose taken** ("I took my vitamins") through took_medication for a medication or supplement of his by its name;
  one he hasn't listed is said, with how to add it, never a dose kept against nothing.
- **Whether he took it** ("did I take my vitamins today?") from today's doses (`HealthManager.taken_today`).
- **Weight lost** ("how much weight have I lost this month?") is his trend (core/weight_said.trend_said), and **a
  goal said as "set a goal to lose 15 pounds"** is core/weight_said.set_goal.

How: `answer(context, words)` tries each in that order and returns None for anything else, so the turn goes on.
Medical figures are the AHA's published bands; a reading is never a diagnosis, and the reply says when it's a
doctor's.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_LEAD = r"^\s*(?:hey mia,? )?"
_PAIR = r"(?P<s>\d{2,3}) ?(?:over|/) ?(?P<d>\d{2,3})"
_READING = re.compile(_LEAD + r"(?:(?:log|record|save|add) (?:my |a |the )?(?:blood pressure|bp)(?: reading)?(?: of| as| at)?|"
                      r"(?:my |the )?(?:blood pressure|bp)(?: reading)? (?:is|was|came out(?: at)?|read|"
                      r"reads|'s|of)) " + _PAIR + r"(?: (?:this|today|tonight|at)\b[a-z0-9: ]*)?\s*[.!]*\s*$", re.I)
_ASK = re.compile(_LEAD + r"is (?:a )?(?:(?:blood pressure|bp) (?:of )?)?" + _PAIR + r"(?: blood pressure| bp)? "
                  r"(?:good|ok|okay|normal|high|too high|low|bad|healthy|fine)\s*[?.!]*\s*$", re.I)
_TOOK = re.compile(_LEAD + r"i (?:just |already )?(?:took|have taken|'ve taken) my (?P<what>[a-z][a-z0-9 -]{1,30}?)"
                   r"(?: (?:this morning|tonight|today|already|just now|now))?\s*[.!]*\s*$", re.I)
# "what medications do I take?", "when do I take my next pill?": his list with its times and today's doses (sweep 209:
# the model's)
_MEDS_ASK = re.compile(_LEAD + r"(?:what (?:medications?|meds|medicines?|pills|prescriptions|supplements|vitamins) "
                       r"(?:do i take|am i (?:on|taking)|do i have)|what am i taking|when (?:do|should) i take my next "
                       r"(?:pill|dose|med(?:ication|icine)?s?)|(?:list|read me|show me) my (?:medications|meds|pills|"
                       r"supplements))\s*[?.!]*\s*$", re.I)
# "add my blood pressure pill, taken at 8 am": the sentence her own reply tells him to say (sweep 208: it went to the
# model); one or two times, each with am or pm or an hour of the clock
_TIME = r"\d{1,2}(?::\d{2})?\s*(?:am|pm|a\.m\.|p\.m\.)?"
_ADD = re.compile(_LEAD + r"(?:please )?add my (?P<what>[a-z][a-z0-9 -]{1,30}?),? (?:taken |take it |i take it )?(?:at|every "
                  r"day at|each day at|daily at) (?P<t1>" + _TIME + r")(?: and (?:at )?(?P<t2>" + _TIME + r"))?"
                  r"\s*[.!]*\s*$", re.I)
# "add my blood pressure pill 10 mg every morning", "add my vitamin d at night" (sweep 301: the model's): a part of
# the day for its time (morning 8 AM, afternoon 2 PM, evening 6 PM, night or bedtime 9 PM), a dose kept when said
_PARTS_OF_DAY = {"morning": "08:00", "afternoon": "14:00", "evening": "18:00", "night": "21:00", "bedtime": "21:00"}
_ADD_PART = re.compile(_LEAD + r"(?:please )?add my (?P<what>[a-z][a-z0-9 -]{1,30}?),?(?: (?P<dose>\d+(?:\.\d+)? ?(?:mg|mcg|"
                       r"g|ml|iu|units?|tablets?|pills?|capsules?)))?,? (?:taken |take it |i take it )?(?:(?:every|each) "
                       r"(?P<p1>morning|afternoon|evening|night)|in the (?P<p2>morning|afternoon|evening)|at (?P<p3>night|"
                       r"bedtime)|(?:at|every day at|each day at|daily at) (?P<t1>" + _TIME + r"))(?: and (?:every |each |"
                       r"in the |at )?(?P<q>morning|afternoon|evening|night|bedtime))?\s*[.!]*\s*$", re.I)
# "when do I take my blood pressure pill?" (sweep 301: the model's): its times, from his list
_WHEN_TAKE = re.compile(_LEAD + r"(?:when|what time) (?:do|should) i take (?:my |the )?(?P<what>[a-z][a-z0-9 -]{1,30}?)"
                        r"\s*[?.!]*\s*$", re.I)
# "what was my blood pressure last time", "what's my blood pressure been" (sweep 249: the model's)
_BP_ASK = re.compile(_LEAD + r"(?:what(?: was| were| is|'s) my (?:last |latest |most recent )?(?:blood pressure|bp)(?: "
                     r"(?:reading|readings|number|numbers))?(?: last time| been(?: lately)?| lately| this week| last "
                     r"week)?|when did i (?:last )?(?:check|take|log) my (?:blood pressure|bp))\s*[?.!]*\s*$", re.I)


def _bp_last(context) -> str:
    """His blood pressure readings kept as records ("Blood pressure", the way "my blood pressure is 128 over 82"
    keeps them): the latest with its day, and up to the two before it (the one kept later first on the same day, sweep
    283); none said, with how to log one (sweep 249)."""
    rows = [r for r in _store(context).records if str(r.get("name", "")).lower() == "blood pressure" and r.get("value")]
    if not rows:
        return "No blood pressure readings logged yet. Say \"my blood pressure is 128 over 82\" when you take one."
    rows = [r for _i, r in sorted(enumerate(rows), key=lambda t: (t[1].get("when") or "", t[0]), reverse=True)]
    # the later one kept first on the same day (sweep 283: two readings today had said the earlier as the last)

    def said(row) -> str:
        """One reading with its day."""
        when = row.get("when") or ""
        if when:
            day = date.fromisoformat(when)
            return f"{row['value']} on {day:%B} {day.day}"
        return row["value"]
    reply = f"Your last blood pressure: {said(rows[0])}."
    if len(rows) > 1:
        reply += " Before that: " + "; ".join(said(r) for r in rows[1:3]) + "."
    return reply


# "add ibuprofen 400mg as needed", "add my allergy pill, as needed" (sweep 249): kept with no reminder times
_ADD_AS_NEEDED = re.compile(_LEAD + r"(?:please )?add (?:my )?(?P<what>[a-z][a-z -]{1,30}?)(?: (?P<dose>\d+(?:\.\d+)? ?"
                            r"(?:mg|mcg|g|ml|iu|units?)))?,? (?:taken |to take )?(?:as needed|when needed|as necessary|"
                            r"prn)\s*[.!]*\s*$", re.I)
_SUPPLEMENT = re.compile(r"\b(?:vitamins?|supplements?|fish oil|magnesium|zinc|iron|calcium|probiotics?|multivitamins?|"
                         r"melatonin|creatine|protein)\b", re.I)


def _clock(said: str) -> Optional[str]:
    """Pure logic. "8 am" is 08:00, "8:30 pm" 20:30, "20:00" itself; an hour alone (1 to 12, no am or pm) is the
    morning's; None when it isn't a time of day."""
    found = re.fullmatch(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.)?", said.strip(), re.I)
    if not found:
        return None
    hour, minute, half = int(found.group(1)), int(found.group(2) or 0), (found.group(3) or "").lower()[:1]
    if half == "p" and hour < 12:
        hour += 12
    elif half == "a" and hour == 12:
        hour = 0
    return f"{hour:02d}:{minute:02d}" if hour < 24 and minute < 60 else None


_DID = re.compile(_LEAD + r"did i (?:take|already take|remember to take) my (?P<what>[a-z][a-z0-9 -]{1,30}?)"
                  r"(?: (?:today|this morning|tonight|yet))?\s*[?.!]*\s*$", re.I)
_LOST = re.compile(_LEAD + r"how (?:much|many pounds|many kilos|many lbs?)(?: weight)? (?:have i|did i) (?:lost|lose|"
                   r"gained|gain)(?: so far| this (?:week|month|year)| since i started)?\s*[?.!]*\s*$", re.I)
_GOAL = re.compile(_LEAD + r"(?:set|make) (?:a |my )?(?:weight |new )?goal (?:to|of) (?:lose|losing|drop|dropping|"
                   r"gain|gaining|get(?:ting)? down to|weigh|reach) [^?]{1,40}$", re.I)
# sweep 273 (each went to the model, or to an upkeep answer): the last dose of one, today's doses of one, and one run out
# the common over-the-counter medicines by name (sweep 331: "I took 2 ibuprofen" went to the model, and "when did I
# last take ibuprofen" with none kept said "that isn't one of your upkeep tasks")
_OTC = re.compile(r"^(?:ibuprofen|advil|motrin|tylenol|acetaminophen|aleve|naproxen|aspirin|excedrin|benadryl|zyrtec|"
                  r"claritin|allegra|tums|pepto(?:-bismol)?|dayquil|nyquil|melatonin|sudafed|mucinex|imodium)s?$", re.I)
# "I took 2 ibuprofen", "I took an advil", "took two tylenol" (sweep 331)
_TOOK_SOME = re.compile(_LEAD + r"(?:i )?(?:just )?took (?P<n>\d|a|an|one|two|three|four) (?:pills? of |tablets? of |"
                        r"doses? of )?(?P<what>[a-z][a-z-]{2,20}?)(?: (?:pills?|tablets?|caplets?|gel ?caps?))?"
                        r"(?: (?:this morning|tonight|today|just now|now|for (?:my|a) [a-z ]{3,20}))?\s*[.!]*\s*$", re.I)
_LAST_DOSE = re.compile(_LEAD + r"(?:when (?:did i (?:last )?take|was the last time i took|was my last dose of|did i have) "
                        r"(?:my |the )?(?P<what>[a-z][a-z0-9 -]{1,30}?)(?: last)?)\s*[?.!]*\s*$", re.I)
_DOSES_TODAY = re.compile(_LEAD + r"how (?:much|many)(?: doses of| pills of)? (?:my |the )?(?P<what>[a-z][a-z0-9 -]{1,30}?) "
                          r"(?:have i|did i) (?:taken|take|had|have)(?: today| so far(?: today)?)?\s*[?.!]*\s*$", re.I)
_MED_OUT = re.compile(_LEAD + r"(?:i'?m|i am|we'?re|we are|i'?ve|we'?ve|i|we) (?:all |just )?(?:out of|run out of|ran out of|"
                      r"almost out of|running low on|low on) (?:my |our |the )?(?P<what>[a-z][a-z0-9 -]{1,30}?)\s*[.!]*\s*$",
                      re.I)
# words that mean every one of his medications, never one called that
_ALL_OF_THEM = {"meds", "medicine", "medicines", "medication", "medications", "pills"}
_ONE_OF_THEM = {"pill", "med", "tablet", "prescription"}  # one, unnamed (sweep 235)


def band(systolic: int, diastolic: int) -> str:
    """The American Heart Association's adult band for a reading: normal (under 120 and under 80), elevated (120 to
    129 and under 80), stage 1 high (130 to 139 or 80 to 89), stage 2 high (140 or more, or 90 or more), and a
    crisis at 180 or more, or 120 or more below."""
    if systolic >= 180 or diastolic >= 120:
        return "crisis"
    if systolic >= 140 or diastolic >= 90:
        return "stage 2"
    if systolic >= 130 or diastolic >= 80:
        return "stage 1"
    if systolic >= 120:
        return "elevated"
    return "normal"


_SAID = {
    "normal": "normal by the American Heart Association's bands (under 120 over 80).",
    "elevated": "elevated by the American Heart Association's bands (120 to 129 on top, under 80 below): not high "
                "blood pressure yet, and less salt, more walking and less alcohol help keep it from becoming it.",
    "stage 1": "in the American Heart Association's stage 1 high range (130 to 139 on top, or 80 to 89 below). One "
               "reading isn't a diagnosis: take it a few days running, seated and rested, and bring them to your "
               "doctor if it stays there.",
    "stage 2": "in the American Heart Association's stage 2 high range (140 or more on top, or 90 or more below). "
               "Take it again after 5 minutes' rest; if it stays there, see your doctor soon about it.",
    "crisis": "a hypertensive crisis by the American Heart Association's bands. Take it again after 5 minutes' rest; "
              "still that high, call your doctor now, and with chest pain, shortness of breath, a bad headache, "
              "numbness or trouble speaking, call your emergency number.",
}


def _reading(found) -> Optional[tuple[int, int]]:
    """(systolic, diastolic) from a match, or None when it can't be a blood pressure (the top under the bottom, or
    outside 60 to 260 over 30 to 160)."""
    top, bottom = int(found.group("s")), int(found.group("d"))
    if not (60 <= top <= 260 and 30 <= bottom <= 160) or top <= bottom:
        return None
    return top, bottom


def _store(context):
    """His health store, or None."""
    return getattr(context, "health", None)


def _meds_named(context, what: str) -> list[dict]:
    """His active medications and supplements the words name: all of them for "meds" or "pills", else each whose
    name holds the word (or its singular, "vitamins" for "Vitamin D"); "my pill" is his one medication
    when he keeps only one (sweep 235: it was "none is called pill"), and none named when he keeps several."""
    store = _store(context)
    if store is None:
        return []
    active = [m for m in store.meds if m.get("active", True) not in (False, "no")]
    word = what.lower().strip()
    if word in _ALL_OF_THEM:
        return active
    if word in _ONE_OF_THEM:  # "my pill": his only one, never a guess among several
        return active if len(active) == 1 else []
    stem = word[:-1] if word.endswith("s") and len(word) > 3 else word
    return [m for m in active if word in m["name"].lower() or stem in m["name"].lower()]


def _dose_time(at: str, today: date) -> str:
    """Pure logic. A dose's time in words: "today at 2:14 AM", "yesterday at 9 PM", "Dec 19 at 8 AM"."""
    from core.calendar_move import clock_said

    day = date.fromisoformat(at[:10])
    gap = (today - day).days
    when = "today" if gap == 0 else "yesterday" if gap == 1 else f"{day:%b} {day.day}"
    return f"{when} at {clock_said(at[11:16])}" if len(at) >= 16 else when


def _doses_said(context, said: str, today: date) -> Optional[str]:
    """Sweep 273, one of his medications by name (`_meds_named`; None for a name he doesn't keep, so the words go on):
    "when did I last take ibuprofen?" is its last dose logged, in words (a common one he doesn't keep, `_OTC`, said
    so: sweep 331); "how much ibuprofen have I taken today?" is
    today's doses and the last one's time; "I'm out of ibuprofen" puts it on the grocery list (add_grocery_item,
    undoable)."""
    store = _store(context)
    found = _LAST_DOSE.match(said) or _DOSES_TODAY.match(said) or _MED_OUT.match(said)
    if not found or store is None:
        return None
    what = found.group("what").strip()
    meds = _meds_named(context, what) if what.lower() not in _ALL_OF_THEM | _ONE_OF_THEM else []
    if not meds and found.re is not _MED_OUT and _OTC.match(what):  # sweep 331: one he doesn't keep, said so
        return (f"{what[:1].upper() + what[1:]} isn't one of your medications, so I have no doses of it. Say \"add "
                f"{what.lower()} as needed\" and I'll keep each dose you tell me.")
    if len(meds) != 1:
        return None
    med = meds[0]
    if found.re is _MED_OUT:
        actions = getattr(context, "assistant_actions", None)
        if actions is None:
            return None
        return actions.execute(context, "add_grocery_item", {"items": [med["name"]], "question": said})
    doses = sorted(d["at"] for d in store.doses if d.get("med_id") == med["id"])
    if found.re is _LAST_DOSE:
        if not doses:
            return f"No dose of {med['name']} logged yet. Say \"I took my {med['name'].lower()}\" when you do."
        return f"Your last {med['name']}: {_dose_time(doses[-1], today)}."
    n = store.taken_today(med["id"], today)
    if not n:
        return f"No {med['name']} logged today."
    last = _dose_time(doses[-1], today).replace("today at ", "at ", 1)  # "the last at 4:08 AM"
    return f"{med['name']}: {n} dose{'s' if n != 1 else ''} logged today, the last {last}."


def answer(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """His blood pressure kept or read, a medication's last dose and today's doses asked or one run out
    (`_doses_said`, sweep 273), his medications asked (`_MEDS_ASK`, sweep 209), a medication added with its times ("add my blood pressure pill, taken at 8
    am", `_ADD`, sweep 208; "I took 2 ibuprofen", `_TOOK_SOME`, a dose of the one he keeps by that name, sweep 331; or "as needed", `_ADD_AS_NEEDED`, sweep 249; or with a dose and a part of the day, "10 mg every
    morning", `_ADD_PART`, sweep 301), when one is taken ("when do I take my pill?", `_WHEN_TAKE`, sweep 301), a dose taken or asked about ("my pill" with several kept is asked which, sweep 235;
    "my meds" with none listed says so, sweep 249), the last blood pressure readings (`_bp_last`, sweep 249), the
    weight lost, or a weight goal set (see the module), or None for anything else."""
    said = str(words or "").replace("’", "'")
    today = today or date.today()
    found = _READING.match(said) or _ASK.match(said)
    if found:
        pair = _reading(found)
        if pair is None:
            return None
        top, bottom = pair
        read = f"{top}/{bottom} is {_SAID[band(top, bottom)]}"
        if found.re is _ASK:
            return read[:1].upper() + read[1:]
        try:
            kept = context.assistant_actions.execute(context, "add_health_record", {
                "kind": "Test result", "name": "Blood pressure", "when": today.isoformat(),
                "value": f"{top}/{bottom} mmHg"})
        except Exception:
            log.exception("Couldn't keep the blood pressure reading")
            kept = ""
        lead = "Logged your blood pressure. " if kept and "couldn't" not in kept.lower() else ""
        return lead + read[:1].upper() + read[1:]
    if _BP_ASK.match(said) and _store(context) is not None:  # sweep 249: the model's
        return _bp_last(context)
    if _MEDS_ASK.match(said) and _store(context) is not None:  # his medications and their times (sweep 209)
        return context.assistant_actions.execute(context, "get_health", {"what": "meds"})
    as_needed = _ADD_AS_NEEDED.match(said)
    if as_needed and _store(context) is not None:  # "add ibuprofen 400mg as needed" (sweep 249: the model's)
        what = as_needed.group("what").strip()
        return context.assistant_actions.execute(context, "add_medication", {
            "name": what[:1].upper() + what[1:], "dose": (as_needed.group("dose") or "").strip(), "times": "",
            "notes": "As needed", "kind": "Supplement" if _SUPPLEMENT.search(what) else "Medication"})
    parted = None if _ADD.match(said) else _ADD_PART.match(said)
    if parted and _store(context) is not None:  # "add my blood pressure pill 10 mg every morning" (sweep 301)
        first = parted.group("p1") or parted.group("p2") or parted.group("p3")
        times = [t for t in (_PARTS_OF_DAY.get((first or "").lower()) or _clock(parted.group("t1") or ""),
                             _PARTS_OF_DAY.get((parted.group("q") or "").lower())) if t]
        if times:
            what = parted.group("what").strip()
            return context.assistant_actions.execute(context, "add_medication", {
                "name": what, "dose": (parted.group("dose") or "").strip(), "times": ", ".join(dict.fromkeys(times)),
                "kind": "Supplement" if _SUPPLEMENT.search(what) else "Medication"})
    when = _WHEN_TAKE.match(said)
    if when and _store(context) is not None:  # "when do I take my blood pressure pill?" (sweep 301)
        meds = _meds_named(context, when.group("what").strip())
        if not meds:
            return None
        from core.calendar_move import clock_said

        lines = []
        for med in meds:
            times = [t for t in (med.get("times") or []) if t]
            lines.append(f"{med['name'][:1].upper()}{med['name'][1:]}: " + (" and ".join(clock_said(t) for t in times)
                                                if times else "as needed, no set time"))
        return "; ".join(lines) + "."
    added = _ADD.match(said)
    if added and _store(context) is not None:  # "add my blood pressure pill, taken at 8 am" (sweep 208)
        times = [t for t in (_clock(added.group("t1")), _clock(added.group("t2") or "")) if t]
        if times:
            what = added.group("what").strip()
            return context.assistant_actions.execute(context, "add_medication", {
                "name": what, "times": ", ".join(times),
                "kind": "Supplement" if _SUPPLEMENT.search(what) else "Medication"})
    dosed = _doses_said(context, said, today)  # "when did I last take ibuprofen?", "how much ... today?" (sweep 273)
    if dosed is not None:
        return dosed
    some = _TOOK_SOME.match(said)
    if some and _store(context) is not None:  # "I took 2 ibuprofen" (sweep 331)
        what = some.group("what").strip()
        meds = _meds_named(context, what)
        if len(meds) == 1:
            return context.assistant_actions.execute(context, "took_medication", {"name": meds[0]["name"]})
        if not meds and _OTC.match(what):
            return (f"{what[:1].upper() + what[1:]} isn't one of your medications yet. Say \"add {what.lower()} as "
                    "needed\", then \"I took my " + what.lower() + "\" each time, and I'll keep the doses and when.")
    found = _TOOK.match(said) or _DID.match(said)
    if found and _store(context) is not None and found.group("what").strip().lower() in _ONE_OF_THEM:
        active = [m["name"] for m in _store(context).meds if m.get("active", True) not in (False, "no")]
        if len(active) > 1:  # "I took my pill" with several kept: which one, never all of them logged
            return "Which one: " + ", ".join(active[:-1]) + f" or {active[-1]}?"
    found = _TOOK.match(said)
    if found and _store(context) is not None:
        what = found.group("what").strip()
        meds = _meds_named(context, what)
        if not meds and what.lower() in _ALL_OF_THEM:  # "I took my meds" with none listed (sweep 249)
            return ("You don't have any medications or supplements listed yet. Say \"add my blood pressure pill, "
                    "taken at 8 am\" for each and I'll keep them and remind you.")
        if not meds:
            return (f"None of your medications or supplements is called {what}. Say \"add my {what}, taken at 8 am\" "
                    "and I'll keep it and remind you.")
        replies = [context.assistant_actions.execute(context, "took_medication", {"name": m["name"]}) for m in meds]
        return " ".join(r for r in replies if r)
    found = _DID.match(said)
    if found and _store(context) is not None:
        what = found.group("what").strip()
        meds = _meds_named(context, what)
        if not meds and what.lower() in _ALL_OF_THEM:  # "did I take my meds" with none listed (sweep 249)
            return ("You don't have any medications or supplements listed yet, so there are no doses to check. Say "
                    "\"add my blood pressure pill, taken at 8 am\" for each and I'll keep them.")
        if not meds:
            return f"None of your medications or supplements is called {what}, so I have no doses of it."
        lines = []
        for med in meds:
            n = _store(context).taken_today(med["id"], today)
            lines.append(f"{med['name']}: " + (f"yes, {n} dose{'s' if n != 1 else ''} logged today." if n
                                               else "no dose logged today."))
        return " ".join(lines)
    if _LOST.match(said):
        from core import weight_said

        return weight_said.trend_said(context, today)
    if _GOAL.match(said):
        from core import weight_said

        return weight_said.set_goal(context, said, today)
    return None
