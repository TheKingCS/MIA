"""
core.build_sequence
=====================

A house build in the order it has to happen, and the weather each phase needs (Zac, 2026-11-29: "she should
understand when laying the foundation, doing the plumbing, walls, roof, insulation, etc should be done and even be
able to take into consideration the weather and how the structure will sit until the next amount of work gets
done"). Worked out in code, never by the model:

- **The phases** (`PHASES`): from permits and 811 to the final inspection, each with the phases it needs done first,
  the inspection that has to pass before it's covered, the weather it needs (`RULES`), and how the building sits
  until the next phase (`sits`: what weather it can take, how long it can stay open, what to cover).
- **The weather** (`check`): each phase's rules read against his forecast (core/weather.card: each day's high, low,
  chance of rain and strongest gust): concrete needs 40 F or warmer that day and the two after, under 90 F, and no
  likely rain; walls and roofs aren't raised or sheathed in gusts over 25 mph; shingles need about 40 F to seal; paint
  50 F; the inside work goes by the inside (drywall mud 50 F or warmer, insulation only in dry framing).
- **Where he is** (`progress`): his house-build mission ("make the house build a mission": a mission whose steps are
  the phases), each step ticked as he finishes it; with no mission, the start.
- **The words** (`reply`): "what's next on the house?" (the next phase or phases he can do, the days this week that
  suit it and the ones that don't with why, and how the building sits until then), "can I pour the footings
  Thursday?", "is it a good week to shingle?", "how long can the frame sit open?", "what order do I build a house
  in?", "make the house build a mission".

Written from: the International Residential Code 2021 (R105 permits, R109 inspections: footing and foundation,
under-slab plumbing, frame and rough-in, insulation where required, final); ACI 306 (cold-weather concrete: below
40 F, protect it) and ACI 305 (hot weather: 90 F and over, take precautions); the APA's "Exposure 1" rating
(sheathing built to take weather during construction, not to be left exposed); the Gypsum Association's GA-216
(joint compound at 50 F or warmer, 48 hours before, during and after); asphalt shingle makers' instructions (the
sealant strips need warmth: hand-seal in cold weather); the usual order of the trades (HVAC's large runs first, then
plumbing, then electrical). Rules of thumb said as such: his inspector, his plans and the product labels decide.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Callable, Optional

from core.logger import get_logger

log = get_logger(__name__)

MISSION_PREFIX = "Build the house"
WINDY_MPH = 25
RAINY_PERCENT = 40


@dataclass(frozen=True)
class Phase:
    """One phase of the build: its id and name, the phases it needs done first, the inspection before it's covered,
    the weather rules it goes by (`RULES` keys), and how the building sits until the next phase."""
    id: str
    name: str
    needs: tuple = ()
    inspection: str = ""
    rules: tuple = ()
    sits: str = ""
    inside: bool = False


PHASES: tuple = (
    Phase("site", "Permits, 811 and the site: clear, stake and dig", (), "the permit issued before any work",
          ("dig",), "Nothing to protect yet; keep the dug footings from filling with water (a pump, a tarp over them)."),
    Phase("footings", "Footings: forms, rebar, then the pour", ("site",), "the footing inspection, before the pour",
          ("concrete",), "Concrete gains strength for days: keep it from freezing the first two days (blankets), and "
          "don't load it for about a week."),
    Phase("foundation", "Foundation walls or the slab (with any under-slab plumbing in first)", ("footings",),
          "the foundation inspection, and the under-slab plumbing's before it's buried", ("concrete",),
          "A slab cures moist about a week; foundation walls are backfilled only once the floor framing braces them."),
    Phase("floor", "Sill plates and the floor framing and subfloor (on a crawlspace or basement)", ("foundation",), "",
          ("framing",), "A subfloor rated Exposure 1 can take rain for a few weeks: sweep water off so it never ponds, "
          "and let it dry before anything goes over it."),
    Phase("walls", "Frame, raise and sheathe the walls", ("floor",), "",
          ("framing", "wind"), "An open frame can take rain and dries out; brace every wall until the roof ties it "
          "together, and tarp the top plates if a long rain is coming."),
    Phase("roof", "Set the trusses or rafters and sheathe the roof", ("walls",), "",
          ("framing", "wind"), "Roof sheathing shouldn't sit wet: get underlayment on it the same day or the next, or "
          "its edges swell."),
    Phase("dry_in", "Dry it in: underlayment, windows, exterior doors, house wrap", ("roof",),
          "the framing inspection (often with the rough-ins)", ("dry",), "Dried in, the inside is protected: the "
          "trades can work inside whatever the weather."),
    Phase("roofing", "Shingles", ("dry_in",), "", ("shingles", "wind", "dry"),
          "A finished roof: nothing to protect."),
    Phase("rough_ins", "Rough-ins: HVAC first (the biggest runs), then plumbing, then electrical", ("dry_in",),
          "the rough-in inspections (plumbing, electrical, mechanical, framing) before anything is covered", (),
          "Leave every wall open until the rough-in inspections pass.", True),
    Phase("insulation", "Insulation, once the framing is dry", ("rough_ins",),
          "the insulation inspection, where it's required", ("dry_framing",),
          "Insulate only dry framing (under about 19% moisture: a meter tells you); wet framing sealed in grows mold.",
          True),
    Phase("drywall", "Hang, tape and finish the drywall", ("insulation",), "", ("warm_inside",),
          "Joint compound needs 50 F or warmer inside for 48 hours before, during and after: heat the house in "
          "cold weather.", True),
    Phase("exterior", "Siding, trim and exterior paint", ("dry_in",), "", ("paint",),
          "Siding and paint protect the wrap: wrap left bare in the sun breaks down (most makers allow a few months)."),
    Phase("finishes", "Flooring, cabinets, trim and fixtures; the final electrical, plumbing and HVAC", ("drywall",),
          "", (), "Inside work: no weather to wait for.", True),
    Phase("final", "Final inspections and the certificate of occupancy", ("finishes", "exterior", "roofing"),
          "the final inspection", (), "Moved in."),
)
BY_ID = {p.id: p for p in PHASES}


def _f(value: float, unit: str) -> float:
    """A temperature in Fahrenheit, from the forecast's own unit."""
    return value * 9 / 5 + 32 if unit == "°C" else value


def _gust_mph(value: float, unit: str) -> float:
    """A gust in mph (the forecast gives km/h with Celsius)."""
    return value / 1.609 if unit == "°C" else value


def _concrete(days: list, i: int, unit: str) -> list:
    """Pure logic. Why a day won't do for a pour: below 40 F that day or the two after (ACI 306: protect it),
    90 F or over (ACI 305), or rain likely."""
    out = []
    window = days[i:i + 3]
    cold = [d for d in window if _f(d["low"], unit) < 40]
    if cold:
        out.append("below 40 F within three days of the pour: protect it with blankets or heat, or wait")
    if _f(days[i]["high"], unit) >= 90:
        out.append("90 F or hotter: hot-weather precautions (cool water, early pour, keep it wet)")
    if days[i].get("rain", 0) >= RAINY_PERCENT:
        out.append(f"{days[i]['rain']}% chance of rain on the pour")
    return out


RULES: dict = {
    "concrete": _concrete,
    "dig": lambda days, i, unit: ([f"{days[i]['rain']}% chance of rain: wet ground and a flooded hole"]
                                  if days[i].get("rain", 0) >= 60 else []),
    "framing": lambda days, i, unit: [],  # rain doesn't stop framing: the lumber dries (said in `sits`)
    "wind": lambda days, i, unit: ([f"gusts to {round(_gust_mph(days[i]['gust'], unit))} mph: no raising walls or "
                                    "flying sheets of sheathing"]
                                   if _gust_mph(days[i].get("gust", 0) or 0, unit) > WINDY_MPH else []),
    "dry": lambda days, i, unit: ([f"{days[i]['rain']}% chance of rain: underlayment and wrap go on a dry deck"]
                                  if days[i].get("rain", 0) >= RAINY_PERCENT else []),
    "shingles": lambda days, i, unit: (["under 40 F: the shingles' sealant strips won't seal (hand-seal them, per the "
                                        "bundle)"] if _f(days[i]["high"], unit) < 40 else []),
    "paint": lambda days, i, unit: ([reason for reason in (
        "under 50 F overnight: most exterior paint wants 50 F (check the can)" if _f(days[i]["low"], unit) < 50 else "",
        f"{days[i]['rain']}% chance of rain: paint needs hours dry" if days[i].get("rain", 0) >= RAINY_PERCENT else "")
        if reason]),
    "dry_framing": lambda days, i, unit: [],  # inside: the framing's own moisture, said in `sits`
    "warm_inside": lambda days, i, unit: [],  # inside: heated to 50 F, said in `sits`
}


def check(phase: Phase, days: list, unit: str = "°F") -> list:
    """Pure logic. Each forecast day for a phase: [{date, ok, why: [reasons]}] (an inside phase: every day ok)."""
    out = []
    for i, day in enumerate(days):
        reasons = []
        for rule in phase.rules:
            try:
                reasons += RULES[rule](days, i, unit)
            except (KeyError, TypeError, ValueError):
                continue
        out.append({"date": day["date"], "ok": not reasons, "why": reasons})
    return out


def ready(done: set) -> list:
    """Pure logic. The phases he can start now: not done, and every phase each needs done."""
    return [p for p in PHASES if p.id not in done and all(n in done for n in p.needs)]


# ------------------------------------------------------------------ where he is: his house-build mission


def _mission(context):
    """His open house-build mission, or None."""
    missions = getattr(context, "missions", None)
    if missions is None:
        return None
    try:
        return next((m for m in missions.all_missions() if str(m.name).startswith(MISSION_PREFIX)
                     and getattr(m, "status", "") not in ("completed", "abandoned")), None)
    except Exception:
        return None


def progress(context) -> tuple[set, bool]:
    """The phases done ({ids}) from his house-build mission's ticked steps, and whether he has one."""
    mission = _mission(context)
    if mission is None:
        return set(), False
    done = set()
    for objective in getattr(mission, "objectives", []) or []:
        phase = next((p for p in PHASES if str(objective.description).startswith(p.name)), None)
        if phase and float(getattr(objective, "progress", 0) or 0) >= float(getattr(objective, "target", 1) or 1):
            done.add(phase.id)
    return done, True


def make_mission(context, what: str = "") -> str:
    """"Make the house build a mission": a mission "Build the house" with a step for each phase, its inspection in
    the step; once (an open one is said, not doubled); "undo that" takes it back."""
    from core import undo_log
    from core.person_settings import person_id

    missions = getattr(context, "missions", None)
    if missions is None:
        return "Missions aren't on this MIA."
    if _mission(context) is not None:
        return f"Your house build is already in Missions as \"{_mission(context).name}\"."
    name = MISSION_PREFIX + (f": {what}" if what else "")
    with undo_log.recording("house_build_mission", person_id(context)) as change:
        mission = missions.add_mission(name, icon="\U0001F3E0", profile_id=person_id(context),
                                       summary=("The house in the order it has to happen; tick each phase as it's "
                                                "done and ask \"what's next on the house?\" for the next one and the "
                                                "days that suit it."))
        for phase in PHASES:
            missions.add_objective(mission.mission_id, phase.name + (f" (before it's covered: {phase.inspection})"
                                                                     if phase.inspection else ""), "tally", 1)
    undo = getattr(context, "undo", None)
    if undo is not None:
        undo.add(change)
    return (f"Made the mission \"{name}\" with {len(PHASES)} phases in order, each with its inspection. Tick each as "
            "it's done, and ask \"what's next on the house?\".")


# ------------------------------------------------------------------ the words


def _forecast(context) -> tuple[list, str]:
    """The forecast's days and unit, or ([], "") without one (no town set, or not fetched yet)."""
    try:
        from core.weather import card

        got = card(context)
    except Exception:
        return [], ""
    if not got or got.get("set") or got.get("loading") or not got.get("days"):
        return [], ""
    return list(got["days"]), str(got.get("unit") or "°F")


def _day_name(iso: str, today: date) -> str:
    """A forecast day as "today", "tomorrow" or its weekday."""
    day = date.fromisoformat(iso)
    if day == today:
        return "today"
    if day == today + timedelta(days=1):
        return "tomorrow"
    return f"{day:%A}"


def week_for(phase: Phase, days: list, unit: str, today: Optional[date] = None) -> str:
    """A phase's week in words: the days that suit it, and the ones that don't with why."""
    today = today or datetime.now().date()
    if phase.inside or not phase.rules:
        return "It's inside work: the weather doesn't hold it up."
    judged = check(phase, days, unit)
    good = [_day_name(d["date"], today) for d in judged if d["ok"]]
    bad = [f"{_day_name(d['date'], today)} ({'; '.join(d['why'])})" for d in judged if not d["ok"]]
    said = ("Good days for it: " + ", ".join(good) + "." if good else "No day this week suits it.")
    if bad:
        said += " Not: " + "; ".join(bad[:4]) + "."
    return said


def say_next(context, today: Optional[date] = None) -> str:
    """"What's next on the house?": the phase or phases he can do now (from his mission), the week's days that suit
    each, and how the building sits until then."""
    done, has = progress(context)
    can = ready(done)
    if not can:
        return "Every phase is done: the house is finished. Congratulations."
    days, unit = _forecast(context)
    first = can[0]
    said = ("" if has else "From the start (say \"make the house build a mission\" and I'll track each phase): ")
    said += f"Next: {first.name}."
    if first.inspection:
        said += f" Before it's covered: {first.inspection}."
    if days:
        said += " " + week_for(first, days, unit, today)
    else:
        said += " Tell me your town (\"my town is ...\") and I'll fit it to the forecast."
    if first.sits:
        said += f" Until the next phase: {first.sits}"
    others = [p.name for p in can[1:3]]
    if others:
        said += " Also ready now: " + "; ".join(others) + "."
    return said


ACTIVITIES = (  # (words, the phase whose weather rules they go by)
    (r"pour|concrete|slab|footings?|foundation", "footings"),
    (r"dig|excavat\w*", "site"),
    (r"frame|framing|raise (?:the )?walls?|walls?", "walls"),
    (r"sheathe (?:the )?roof|trusses|rafters|roof framing", "roof"),
    (r"shingles?|shingling|roofing|roof", "roofing"),
    (r"dry (?:it )?in|house ?wrap|underlayment", "dry_in"),
    (r"paint\w*|siding", "exterior"),
    (r"drywall|mud|tape|taping", "drywall"),
    (r"insulat\w*", "insulation"),
)
_DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def say_can(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """"Can I pour the footings Thursday?", "is this a good week to shingle?": the activity's phase judged on the
    day he names (or the week), with why; None when no activity is named."""
    text = (words or "").lower()
    phase = next((BY_ID[pid] for pattern, pid in ACTIVITIES if re.search(rf"\b(?:{pattern})\b", text)), None)
    if phase is None:
        return None
    today = today or datetime.now().date()
    days, unit = _forecast(context)
    if phase.inside:
        return f"{phase.name.split(':')[0]} is inside work: {phase.sits}"
    if not days:
        return "Tell me your town (\"my town is ...\") and I'll check the forecast for it."
    judged = check(phase, days, unit)
    named = next((d for d in _DAYS if re.search(rf"\b{d}\b", text)), None)
    when = None
    if "tomorrow" in text:
        when = (today + timedelta(days=1)).isoformat()
    elif "today" in text:
        when = today.isoformat()
    elif named:
        ahead = (_DAYS.index(named) - today.weekday()) % 7
        when = (today + timedelta(days=ahead)).isoformat()
    if when:
        day = next((d for d in judged if d["date"] == when), None)
        if day is None:
            return "That's past the week's forecast; ask me closer to the day."
        name = _day_name(when, today)
        if day["ok"]:
            return f"Yes, {name} suits it by the forecast. {phase.sits}"
        return f"Not {name}: {'; '.join(day['why'])}. " + week_for(phase, days, unit, today)
    return week_for(phase, days, unit, today) + f" {phase.sits}"


def say_order() -> str:
    """The build's phases in order, with the inspections between them."""
    return "In order: " + " ".join(f"{i}. {p.name}" + (f" (inspection: {p.inspection})" if p.inspection else "") + "."
                                   for i, p in enumerate(PHASES, 1))


def say_sits(words: str) -> Optional[str]:
    """"How long can the frame sit open?", "can the sheathing get wet?": how the phase his words name sits."""
    text = (words or "").lower()
    for pattern, pid in (("subfloor|floor", "floor"), ("frame|walls?|framing|studs", "walls"),
                         ("roof sheathing|roof deck|osb on the roof|sheathing", "roof"), ("concrete|slab|footings?", "footings"),
                         ("house ?wrap|wrap", "exterior"), ("drywall|mud", "drywall"), ("insulation", "insulation")):
        if re.search(rf"\b(?:{pattern})\b", text):
            return BY_ID[pid].sits
    return None


_NEXT = re.compile(r"^(?:what(?:'s| is) (?:the )?next (?:step |phase )?(?:on|for|with) (?:the |my )?(?:house|home|cabin)"
                   r"(?: build)?|what (?:do|should) i do next on (?:the |my )?(?:house|home|cabin)(?: build)?|where am i "
                   r"on (?:the |my )?(?:house|home) build)$", re.I)
_WHEN = r"\b(?:today|tomorrow|tonight|this (?:week|weekend)|next week|monday|tuesday|wednesday|thursday|friday|" \
        r"saturday|sunday)\b"
_CAN = re.compile(r"^(?:can|could|should) (?:i|we) (?:pour|dig|frame|raise|shingle|roof|paint|sheathe|insulate|mud|"
                  r"tape|drywall|set)\b(?=.*" + _WHEN + r").+|^is (?:it )?(?:a )?good (?:day|week|time) to (?:pour|dig|frame|raise|shingle|"
                  r"roof|paint|sheathe)\b.+|^is (?:\w+ )?(?:ok|okay|good) (?:for|to) (?:pour|pouring|concrete|"
                  r"shingling|roofing|framing|painting)\b.*$", re.I)
_SITS = re.compile(r"^(?:how long can (?:the |my )?(?:\w+ ?){1,3} (?:sit|stay|be left) (?:open|out|uncovered|exposed|in "
                   r"the rain)|can (?:the |my )?(?:\w+ ?){1,3} get wet|what (?:if|happens if) it rains on (?:the |my )?"
                   r"(?:\w+ ?){1,3})$", re.I)
_ORDER = re.compile(r"^(?:what(?:'s| is) the order (?:to|of|for) build(?:ing)? a (?:house|home)|what order do (?:i|you) "
                    r"build a (?:house|home)(?: in)?|in what order (?:do|does) a (?:house|home) get built|what are the "
                    r"(?:steps|phases) (?:to|of|for) build(?:ing)? a (?:house|home))$", re.I)
_MISSION = re.compile(r"^(?:make|start|set up|create) (?:the |my |a )?house build (?:a |into a )?missions?|make (?:a )?"
                      r"mission (?:for|of) (?:the |my )?house build|plan (?:the |my )?house build$", re.I)


def reply(context, words: str) -> Optional[str]:
    """The code route (see the module's opening): a "can I ...?" only with a day ("can I pour Thursday?"; "should I
    paint the shed?" is advice, not the weather's); None for other words."""
    text = re.sub(r"\s*[?.!]+$", "", " ".join(str(words or "").replace("’", "'").split()))
    text = re.sub(r"^(?:hey mia,? |mia,? )", "", text, flags=re.I)
    if _MISSION.match(text):
        return make_mission(context)
    if _NEXT.match(text):
        return say_next(context)
    if _ORDER.match(text):
        return say_order()
    if _SITS.match(text):
        return say_sits(text)
    if _CAN.match(text):
        return say_can(context, text)
    return None
