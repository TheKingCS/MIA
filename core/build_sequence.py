"""
core.build_sequence
=====================

A house build in the order it has to happen, and the weather each phase needs (Zac, 2026-11-29: "she should
understand when laying the foundation, doing the plumbing, walls, roof, insulation, etc should be done and even be
able to take into consideration the weather and how the structure will sit until the next amount of work gets
done"). Worked out in code, never by the model:

- **The phases** (`PHASES`): from permits, 811, the perc test, well and temporary power to the final inspection and
  grading, each with the phases it needs done first, the inspection that has to pass before it's covered, the
  weather it needs (`RULES`), and how the building sits until the next phase (`sits`). A slab house skips the floor
  framing (walls need the foundation, and the floor only on a crawlspace or basement).
- **The weather** (`check`): each phase's rules read against his forecast (core/weather.card: each day's high, low,
  chance of rain and strongest gust), each reason a **no** (that day won't do) or a **care** (it can be done, with
  care): concrete never on frozen ground (two hard-freeze nights just before), never below 40 F that day or the two
  nights after (ACI 306: protect it or wait), the nights after the forecast's end said unknown, hot-weather care at 90
  F, no likely rain; no roof work in rain or ice; no raising walls or flying sheets in gusts over 25 mph; shingles
  need about 40 F to seal; exterior paint 50 F; a day whose figures are missing is never a yes. Figures said in his
  own unit (F and mph, or C and km/h).
- **Where he is** (`progress`): his house-build mission ("make the house build a mission": a mission named "Build
  the house" whose steps are the phases), each step ticked as he finishes it; a finished mission says the house is
  done.
- **The words** (`reply`): "what's next on the house?", "can I pour the footings Thursday?", "is it too cold to pour
  concrete?", "when can I set the trusses?", "can the OSB get wet?", "what comes after framing?", "what order do I
  build a house in?", "make the house build a mission". A "can I ...?" is a construction question only with a
  building part named (never "can I frame a picture" or "paint my nails").

Written from: the International Residential Code 2021 (R105 permits, R109 inspections: footing and foundation,
under-slab plumbing, the frame and rough-ins together, insulation where required, final; R302.11 fireblocking;
R318 termite protection; R403.1.4 no footing on frozen soil; R406 dampproofing and foundation drainage; R801.3 roof
drainage); ACI 306 (cold-weather concrete: below 40 F protect it, never on frozen ground) and ACI 305 (hot weather);
the APA's "Exposure 1" rating (sheathing made to take weather during construction, not to be left exposed); SBCA's
BCSI (temporary bracing for trusses); the Gypsum Association's GA-216 (joint compound 50 F or warmer, 48 hours
before, during and after); asphalt shingle makers' instructions (sealant strips need warmth; cold shingles crack);
IECC R402.4 (the blower-door test); and the usual order of the trades (HVAC's large runs first, then plumbing, then
electrical; cabinets before the finish floor in most kitchens, per the flooring's maker). Rules of thumb said as
such: his inspector, his plans and the product labels decide.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

MISSION_PREFIX = "Build the house"
WINDY_MPH = 25
RAINY_PERCENT = 40


@dataclass(frozen=True)
class Phase:
    """One phase of the build: its id and name, the phases it needs done first, the inspection before it's covered,
    the weather rules it goes by (`RULES` keys), how the building sits until the next phase, and whether it's inside
    work (the weather doesn't hold it up)."""
    id: str
    name: str
    needs: tuple = ()
    inspection: str = ""
    rules: tuple = ()
    sits: str = ""
    inside: bool = False


PHASES: tuple = (
    Phase("site", "Permits, 811, the perc test, and clearing and staking the site", (), "the permit, before any work",
          ("dig",), "Nothing to protect yet."),
    Phase("utilities", "Temporary power, and the well and septic (or the water and sewer taps)", ("site",),
          "the septic inspection, before it's buried", ("dig",), "A trench left open fills with water: backfill it "
          "once it's inspected."),
    Phase("footings", "Dig the footings, set forms and rebar, then pour", ("site",),
          "the footing inspection, before the pour", ("concrete",),
          "Keep the footings from freezing until the walls and floor bear on them (frost can heave the soil under "
          "them); fresh concrete needs protecting from freezing its first two days."),
    Phase("foundation", "Foundation walls or the slab: anchor bolts, under-slab plumbing, termite treatment, gravel "
          "and vapor retarder first", ("footings",), "the foundation inspection, and the under-slab plumbing's "
          "before it's buried", ("concrete",),
          "A slab cures moist about a week; cover fresh concrete with plastic if rain comes in the first hours, and "
          "never trowel rainwater into it. Foundation walls aren't backfilled until the floor framing braces them."),
    Phase("floor", "Sill plates and the floor framing and subfloor (a crawlspace or basement; on a slab, skip it)",
          ("foundation",), "", ("framing",), "A subfloor rated Exposure 1 takes rain for a few weeks: sweep water "
          "off so it never ponds, and let it dry before anything goes over it."),
    Phase("backfill", "Dampproof the foundation, lay its drain, then backfill (once the floor braces the walls)",
          ("floor",), "the dampproofing and drain, before they're buried", ("dig",),
          "Backfill in lifts, compacted, sloped away from the house."),
    Phase("walls", "Frame, raise and sheathe the walls", ("foundation",), "",
          ("framing", "wind", "ice"), "An open frame takes rain and dries out; brace every wall until the roof ties "
          "it together, and tarp the top plates if a long rain is coming. Wall sheathing rated Exposure 1 takes "
          "weather for a few weeks, not months."),
    Phase("roof", "Set the trusses or rafters, brace them, and sheathe the roof", ("walls",), "",
          ("roof_work", "wind", "ice"), "Brace trusses as they go up (BCSI: temporary bracing until the sheathing "
          "holds them). Roof sheathing shouldn't sit wet: underlayment on it the same day or the next, or its edges "
          "swell."),
    Phase("dry_in", "Dry it in: underlayment, house wrap, then windows and exterior doors flashed into the wrap",
          ("roof",), "the sheathing's nailing, where it's inspected, before the wrap covers it", ("dry", "wind"),
          "Dried in, the inside is protected: the trades can work inside whatever the weather."),
    Phase("roofing", "Shingles, drip edge and flashing", ("dry_in",), "", ("shingles", "wind", "dry"),
          "A finished roof: add the gutters with the siding."),
    Phase("rough_ins", "Rough-ins: HVAC first (the biggest runs), then plumbing, then electrical; fireblocking",
          ("dry_in",), "the framing and rough-in inspections (plumbing, electrical, mechanical) before anything is "
          "covered", (), "Leave every wall open until the rough-in inspections pass.", True),
    Phase("insulation", "Insulation, once the framing is dry and the roof is on", ("rough_ins", "roofing"),
          "the insulation inspection, where it's required", (),
          "Insulate only dry framing (under about 19% moisture: a meter tells you); wet framing sealed in grows mold.",
          True),
    Phase("drywall", "Hang, tape and finish the drywall", ("insulation",), "", ("warm_inside",),
          "Joint compound needs 50 F or warmer inside for 48 hours before, during and after: heat the house in "
          "cold weather. Drywall must never get wet: it molds and sags.", True),
    Phase("siding", "Siding, trim and gutters", ("dry_in",), "", ("wind",),
          "Siding protects the wrap: wrap left bare in the sun breaks down (most makers allow a few months)."),
    Phase("paint_out", "Exterior paint", ("siding",), "", ("paint",), "Paint needs dry hours after it's on."),
    Phase("finishes", "Interior paint, cabinets, then the finish floor (most makers), trim and fixtures; the final "
          "electrical, plumbing and HVAC", ("drywall",), "", (), "Inside work: no weather to wait for.", True),
    Phase("final", "The blower-door test, final inspections, grading away from the house, the driveway, and the "
          "certificate of occupancy", ("finishes", "paint_out", "roofing", "utilities"), "the final inspection",
          ("dig",), "Moved in."),
)
BY_ID = {p.id: p for p in PHASES}


# ------------------------------------------------------------------ the weather


def _f(value, unit: str) -> float:
    """A temperature in Fahrenheit, from the forecast's own unit; TypeError when it's missing."""
    value = float(value)
    return value * 9 / 5 + 32 if unit == "°C" else value


def _mph(value, unit: str) -> float:
    """A gust in mph (the forecast gives km/h with Celsius)."""
    return float(value or 0) / 1.609 if unit == "°C" else float(value or 0)


def temp_words(fahrenheit: float, unit: str) -> str:
    """Pure logic. A threshold in his own unit: "40 F" or "4 C"."""
    return f"{round((fahrenheit - 32) * 5 / 9)} C" if unit == "°C" else f"{round(fahrenheit)} F"


def gust_words(value, unit: str) -> str:
    """Pure logic. A gust in his own unit, as the forecast gave it: "35 mph" or "41 km/h"."""
    return f"{round(float(value))} km/h" if unit == "°C" else f"{round(float(value))} mph"


NO, CARE = "no", "care"


def _concrete(days: list, i: int, unit: str) -> list:
    """Pure logic. A pour's day: never on frozen ground (two hard-freeze nights just before it), never below 40 F that
    day or the two nights after (protect it or wait), the nights past the forecast unknown, care at 90 F, no likely
    rain, care with rain the day after or strong wind."""
    out = []
    before = days[max(0, i - 2):i]
    if len(before) == 2 and all(_f(d["low"], unit) <= 25 for d in before):
        out.append((NO, f"two hard-freeze nights just before ({temp_words(25, unit)} or colder): the ground may be "
                        "frozen, and concrete never goes on frozen ground; thaw it first"))
    window = days[i:i + 3]
    if any(_f(d["low"], unit) < 40 for d in window):
        out.append((NO, f"below {temp_words(40, unit)} within three days of the pour: protect it (blankets or heat) "
                        "or wait"))
    elif len(window) < 3:
        out.append((NO, "the nights after it aren't in the forecast yet: ask again closer to the day"))
    if _f(days[i]["high"], unit) >= 90:
        out.append((CARE, f"{temp_words(90, unit)} or hotter: hot-weather care (cool water, an early pour, keep it "
                          "wet)"))
    if (days[i].get("rain") or 0) >= RAINY_PERCENT:
        out.append((NO, f"{days[i]['rain']}% chance of rain on the pour"))
    elif i + 1 < len(days) and (days[i + 1].get("rain") or 0) >= 60:
        out.append((CARE, "rain likely the day after: have plastic ready to cover it"))
    if _mph(days[i].get("gust"), unit) > WINDY_MPH:
        out.append((CARE, f"gusts to {gust_words(days[i]['gust'], unit)} dry it too fast: windbreaks and curing "
                          "compound"))
    return out


def _wind(days: list, i: int, unit: str) -> list:
    """No raising walls, setting trusses or flying sheets in gusts over 25 mph."""
    gust = days[i].get("gust")
    if _mph(gust, unit) > WINDY_MPH:
        return [(NO, f"gusts to {gust_words(gust, unit)}: no raising walls, setting trusses or carrying sheets up")]
    return []


def _ice(days: list, i: int, unit: str) -> list:
    """Rain or snow at freezing: ice on lumber and sheathing, no climbing on it."""
    if (days[i].get("rain") or 0) >= RAINY_PERCENT and _f(days[i]["low"], unit) <= 32:
        return [(NO, "rain or snow at freezing: ice on the framing, nobody climbs on it")]
    return []


def _roof_work(days: list, i: int, unit: str) -> list:
    """Roof framing and sheathing: not on wet, slick trusses."""
    rain = days[i].get("rain") or 0
    if rain >= 60:
        return [(NO, f"{rain}% chance of rain: wet trusses and sheathing are slick, and wet sheathing shouldn't be "
                     "covered")]
    return []


def _shingles(days: list, i: int, unit: str) -> list:
    """Shingles: about 40 F to seal; cold ones crack; hot ones scuff."""
    out = []
    if _f(days[i]["high"], unit) < 40:
        out.append((NO, f"under {temp_words(40, unit)}: the sealant strips won't seal (hand-seal them, per the "
                        "bundle)"))
    elif _f(days[i]["low"], unit) < 20:
        out.append((CARE, "a hard freeze overnight: cold shingles crack, keep the bundles warm"))
    if _f(days[i]["high"], unit) >= 90:
        out.append((CARE, f"{temp_words(90, unit)} or hotter: soft shingles scuff, work early"))
    return out


def _paint(days: list, i: int, unit: str) -> list:
    """Exterior paint: 50 F overnight (most paints), no likely rain, care in heat or wind."""
    out = []
    if _f(days[i]["low"], unit) < 50:
        out.append((NO, f"under {temp_words(50, unit)} overnight: most exterior paint wants that (check the can)"))
    if (days[i].get("rain") or 0) >= RAINY_PERCENT:
        out.append((NO, f"{days[i]['rain']}% chance of rain: paint needs hours dry"))
    if _f(days[i]["high"], unit) >= 90:
        out.append((CARE, "90 F or hotter: it dries too fast, paint in the shade"))
    if _mph(days[i].get("gust"), unit) > WINDY_MPH:
        out.append((CARE, "strong wind: dust in it, and it dries too fast"))
    return out


RULES: dict = {
    "concrete": _concrete,
    "dig": lambda days, i, unit: ([(NO, f"{days[i]['rain']}% chance of rain: wet ground and a flooded hole")]
                                  if (days[i].get("rain") or 0) >= 60 else []),
    "framing": lambda days, i, unit: [],  # rain doesn't stop framing: the lumber dries (said in `sits`)
    "wind": _wind,
    "ice": _ice,
    "roof_work": _roof_work,
    "dry": lambda days, i, unit: ([(NO, f"{days[i]['rain']}% chance of rain: underlayment, wrap and flashing go on dry")]
                                  if (days[i].get("rain") or 0) >= RAINY_PERCENT else []),
    "shingles": _shingles,
    "paint": _paint,
    "warm_inside": lambda days, i, unit: [],  # inside: heated to 50 F, said in `sits`
}


def check(phase: Phase, days: list, unit: str = "°F") -> list:
    """Pure logic. Each forecast day for a phase: [{date, ok, why: [no reasons], care: [care reasons]}]; a day whose
    figures are missing is never ok."""
    out = []
    for i, day in enumerate(days):
        nos, cares = [], []
        try:
            for rule in phase.rules:
                for level, text in RULES[rule](days, i, unit):
                    (nos if level == NO else cares).append(text)
        except (KeyError, TypeError, ValueError):
            nos = ["the forecast is missing that day's figures"]
        out.append({"date": day.get("date", ""), "ok": not nos, "why": nos, "care": cares})
    return out


def ready(done: set) -> list:
    """Pure logic. The phases he can start now: not done, and every phase each needs done."""
    return [p for p in PHASES if p.id not in done and all(n in done for n in p.needs)]


# ------------------------------------------------------------------ where he is: his house-build mission


def _is_build(name: str) -> bool:
    """Whether a mission's name is his house build's: "Build the house" or "Build the house: ..." exactly."""
    return bool(re.fullmatch(rf"{re.escape(MISSION_PREFIX)}(?::.*)?", str(name or "")))


def _missions(context) -> list:
    """His house-build missions, open or finished."""
    missions = getattr(context, "missions", None)
    try:
        return [m for m in (missions.all_missions() if missions is not None else []) if _is_build(m.name)]
    except Exception:
        return []


def _mission(context):
    """His open house-build mission, or None."""
    return next((m for m in _missions(context) if getattr(m, "status", "") not in ("completed", "abandoned")), None)


def _phase_of(description: str) -> Optional[Phase]:
    """The phase a mission step is, by its name, or by its first three words when he's renamed the rest."""
    text = str(description or "")
    found = next((p for p in PHASES if text.startswith(p.name)), None)
    if found is None:
        head = " ".join(text.lower().split()[:3])
        found = next((p for p in PHASES if " ".join(p.name.lower().split()[:3]) == head), None)
    return found


def progress(context) -> tuple[set, str]:
    """The phases done ({ids}) from his open house-build mission's ticked steps, and where it stands: "open",
    "finished" (a completed one and no open one) or "none"."""
    mission = _mission(context)
    if mission is None:
        return set(), ("finished" if any(getattr(m, "status", "") == "completed" for m in _missions(context))
                       else "none")
    done = set()
    for objective in getattr(mission, "objectives", []) or []:
        phase = _phase_of(objective.description)
        if phase and float(getattr(objective, "progress", 0) or 0) >= float(getattr(objective, "target", 1) or 1):
            done.add(phase.id)
    if {"walls", "roof"} & done:
        done.add("floor")  # walls up without the floor ticked: a slab house
    return done, "open"


def make_mission(context, what: str = "") -> str:
    """"Make the house build a mission": a mission "Build the house" with a step for each phase, its inspection in
    the step; once (an open one is said, not doubled); "undo that" takes it back."""
    from core import undo_log
    from core.person_settings import person_id

    missions = getattr(context, "missions", None)
    if missions is None:
        return "Missions aren't on this MIA."
    open_one = _mission(context)
    if open_one is not None:
        return f"Your house build is already in Missions as \"{open_one.name}\"."
    name = MISSION_PREFIX + (f": {what}" if what else "")
    with undo_log.recording("house_build_mission", person_id(context)) as change:
        mission = missions.add_mission(name, icon="\U0001F3E0", profile_id=person_id(context),
                                       summary=("The house in the order it has to happen; tick each phase as it's "
                                                "done and ask \"what's next on the house?\" for the next one and the "
                                                "days that suit it. On a slab, tick the floor framing as done."))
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
    """The forecast's days (only those with a readable date) and unit, or ([], "") without one."""
    try:
        from core.weather import card

        got = card(context)
    except Exception:
        return [], ""
    if not got or got.get("set") or got.get("loading") or not got.get("days"):
        return [], ""
    days = []
    for day in got["days"]:
        try:
            date.fromisoformat(str(day.get("date")))
            days.append(day)
        except (TypeError, ValueError, AttributeError):
            continue
    return days, str(got.get("unit") or "°F")


def _day_name(iso: str, today: date) -> str:
    """A forecast day as "today", "tomorrow" or its weekday."""
    try:
        day = date.fromisoformat(iso)
    except (TypeError, ValueError):
        return "a day"
    if day == today:
        return "today"
    if day == today + timedelta(days=1):
        return "tomorrow"
    return f"{day:%A}"


def week_for(phase: Phase, days: list, unit: str, today: Optional[date] = None, only: Optional[set] = None) -> str:
    """A phase's days in words (all of the forecast, or `only` those dates): the ones that suit it (with any care),
    and the ones that don't, with why."""
    today = today or datetime.now().date()
    if phase.inside or not phase.rules:
        return "It's inside work: the weather doesn't hold it up."
    judged = [d for d in check(phase, days, unit) if only is None or d["date"] in only]
    good = [_day_name(d["date"], today) + (f" (with care: {'; '.join(d['care'])})" if d["care"] else "")
            for d in judged if d["ok"]]
    bad = [f"{_day_name(d['date'], today)} ({'; '.join(d['why'])})" for d in judged if not d["ok"]]
    said = ("Good days for it: " + ", ".join(good) + "." if good else "No day in the forecast suits it.")
    if bad:
        said += " Not: " + "; ".join(bad[:4]) + "."
    return said


def say_next(context, today: Optional[date] = None) -> str:
    """"What's next on the house?": the phase or phases he can do now (from his mission), the forecast's days that
    suit the first, and how the building sits until then."""
    done, state = progress(context)
    if state == "finished":
        return "Your house build mission is finished: every phase is done."
    can = ready(done)
    if not can:
        return "Every phase is done: the house is finished."
    days, unit = _forecast(context)
    first = can[0]
    said = ("" if state == "open" else "From the start (say \"make the house build a mission\" and I'll track each "
            "phase): ")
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


_PART = (r"house|home|cabin|footings?|slab|concrete|foundation|walls?|roof|trusses|rafters|siding|shingles|drywall|"
         r"sheetrock|insulation|windows?|doors?|sheathing|subfloor|floor(?: framing)?|garage|addition|trim|backfill|"
         r"basement|septic|house ?wrap|underlayment|exterior|outside|gutters|osb|plywood|frame|framing|studs")
ACTIVITIES = (  # (words, the phase whose weather rules they go by), the first that fits
    (r"backfill\w*", "backfill"),
    (r"dig\w*|excavat\w*|trench\w*", "site"),
    (r"pour\w*|concrete|slab|footings?", "footings"),
    (r"trusses|rafters|sheathe (?:the )?roof|roof framing|frame (?:the )?roof", "roof"),
    (r"shingl\w*|roof\w*", "roofing"),
    (r"dry (?:it )?in|house ?wrap|underlayment|windows?|doors?", "dry_in"),
    (r"hang (?:the )?drywall|drywall|sheetrock|mud|tape|taping", "drywall"),
    (r"insulat\w*", "insulation"),
    (r"paint\w*(?= (?:the )?(?:walls?|rooms?|inside|ceilings?|interior))", "finishes"),
    (r"paint\w*", "paint_out"),
    (r"siding|gutters|trim", "siding"),
    (r"frame|framing|raise (?:the )?walls?|walls?|sheathe", "walls"),
)
_DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def days_meant(text: str, today: date) -> Optional[set]:
    """Pure logic. The dates his words ask about (ISO), or None for the whole forecast: "today", "tonight",
    "tomorrow", "the day after tomorrow", "this weekend", a weekday ("next Tuesday" on a Tuesday is a week on),
    several at once ("today or tomorrow")."""
    found = set()
    if re.search(r"\bday after tomorrow\b", text):
        found.add(today + timedelta(days=2))
        text = text.replace("day after tomorrow", "")
    if re.search(r"\btoday\b|\btonight\b|\bthis (?:morning|afternoon|evening)\b", text):
        found.add(today)
    if re.search(r"\btomorrow\b", text):
        found.add(today + timedelta(days=1))
    if re.search(r"\b(?:this )?weekend\b", text):
        sat = today + timedelta(days=(5 - today.weekday()) % 7)
        found |= {sat, sat + timedelta(days=1)}
    for name in _DAYS:
        hit = re.search(rf"\b(next )?{name}\b", text)
        if hit:
            ahead = (_DAYS.index(name) - today.weekday()) % 7
            if hit.group(1) and ahead == 0:
                ahead = 7
            found.add(today + timedelta(days=ahead))
    return {d.isoformat() for d in found} if found else None


def say_can(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """"Can I pour the footings Thursday?", "is it too cold to pour concrete?", "when can I set the trusses?": the
    activity's phase judged on the days he names (or the forecast), with why; None when no activity is named."""
    text = (words or "").lower()
    phase = next((BY_ID[pid] for pattern, pid in ACTIVITIES if re.search(rf"\b(?:{pattern})\b", text)), None)
    if phase is None:
        return None
    today = today or datetime.now().date()
    if phase.inside:
        return f"{phase.name} is inside work: {phase.sits}"
    days, unit = _forecast(context)
    if not days:
        return "Tell me your town (\"my town is ...\") and I'll check the forecast for it."
    asked = days_meant(text, today)
    if asked is None and re.search(r"\btoo (?:cold|hot|wet|windy)\b|\bright now\b", text):
        asked = {today.isoformat()}
    if asked is None:
        return week_for(phase, days, unit, today) + f" {phase.sits}"
    judged = [d for d in check(phase, days, unit) if d["date"] in asked]
    if not judged:
        return "That's past the forecast; ask me closer to the day."
    if len(judged) == 1:
        day = judged[0]
        name = _day_name(day["date"], today)
        if day["ok"]:
            care = f" Take care: {'; '.join(day['care'])}." if day["care"] else ""
            return f"Yes, {name} suits it by the forecast.{care} {phase.sits}"
        return f"Not {name}: {'; '.join(day['why'])}. " + week_for(phase, days, unit, today)
    return week_for(phase, days, unit, today, only=asked) + f" {phase.sits}"


def say_order() -> str:
    """The build's phases in order, with the inspections between them."""
    return "In order: " + " ".join(f"{i}. {p.name}" + (f" (inspection: {p.inspection})" if p.inspection else "") + "."
                                   for i, p in enumerate(PHASES, 1))


def say_after(words: str) -> Optional[str]:
    """"What comes after framing?": the phases that follow the one his words name."""
    text = (words or "").lower()
    phase = next((BY_ID[pid] for pattern, pid in ACTIVITIES if re.search(rf"\b(?:{pattern})\b", text)), None)
    if phase is None:
        return None
    after = [p for p in PHASES if phase.id in p.needs]
    if not after:
        return f"After {phase.name.lower()}: the final inspections and moving in."
    return f"After {phase.name.split(':')[0].lower()}: " + "; ".join(p.name for p in after) + "."


_SITS = (  # (words, the phase whose `sits` answers it, or the answer itself)
    (r"drywall|sheetrock", "Drywall must never get wet: wet drywall molds and sags, and it's replaced, not dried."),
    (r"slab|concrete|footings?", "foundation"),
    (r"foundation", "Footings and foundation walls left open in winter can be heaved by frost under them: keep the "
                    "soil from freezing (blankets, backfill once braced) until the house's weight and heat are on "
                    "them."),
    (r"subfloor|floor", "floor"),
    (r"trusses|rafters", "roof"),
    (r"roof sheathing|roof deck|osb|plywood|sheathing", "Sheathing rated Exposure 1 (most OSB and plywood) is made to "
                                                       "take weather for a few weeks of construction, not months: dry "
                                                       "it in (underlayment, wrap) as soon as you can, and let wet "
                                                       "sheathing dry before you cover it."),
    (r"frame|framing|walls?|studs", "walls"),
    (r"house ?wrap|wrap", "siding"),
    (r"insulation", "insulation"),
)
_NEXT = re.compile(r"^(?:what(?:'s| is|s) (?:the )?next(?: step| phase| thing)? (?:on|for|with|of) (?:the |my )?"
                   r"(?:house|home|cabin)(?: build)?|what(?:'s| is|s) the next (?:step|phase) (?:of|on|for) (?:the |my )?"
                   r"(?:house|home|cabin)(?: build)?|what (?:do|should) (?:i|we) do next on (?:the |my )?(?:house|home|"
                   r"cabin)(?: build)?|where (?:am i|are we) (?:on|with) (?:the |my )?(?:house|home|cabin)(?: build)?)$",
                   re.I)
_ASK_WHEN = (r"\b(?:today|tonight|tomorrow|this (?:week|weekend|morning|afternoon)|weekend|next week|monday|tuesday|"
             r"wednesday|thursday|friday|saturday|sunday|day after tomorrow)\b")
_CAN = re.compile(r"^(?:can|could|should) (?:i|we) (?:pour|dig|frame|raise|shingle|roof|paint|sheathe|insulate|mud|tape|"
                  r"drywall|set|put up|hang|install|backfill|side|wrap)\b(?=.*\b(?:" + _PART + r")\b)(?=.*" + _ASK_WHEN
                  + r").+|^is (?:it )?(?:a )?good (?:day|week|time) to (?:pour|dig|frame|raise|shingle|roof|paint|"
                  r"sheathe|set|put up|hang|install|backfill)\b(?=.*\b(?:" + _PART + r")\b).+|^is (?:\w+ )?(?:ok|okay|good)"
                  r" (?:for|to) (?:pour|pouring|concrete|shingling|roofing|framing|painting)\b.*|^is it too (?:cold|hot|"
                  r"wet|windy) to (?:pour|shingle|roof|paint|frame|set)\b(?=.*\b(?:" + _PART + r")\b).*|^when (?:can|"
                  r"should|could) (?:i|we) (?:pour|dig|frame|raise|shingle|roof|paint|sheathe|set|put up|hang|install|"
                  r"backfill)\b(?=.*\b(?:" + _PART + r")\b).+$", re.I)
_EXCLUDE = re.compile(r"\b(?:picture|nails|drink|beer|coffee|game|into this|doghouse|birdhouse|dollhouse|playhouse|"
                      r"face|portrait|canvas|painting of|wall street|tv)\b", re.I)
_SITS_Q = re.compile(r"^(?:how long can (?:the |my )?(?:[\w-]+ ?){1,3} (?:sit|stay|be left)(?: out| open| uncovered| exposed"
                     r"| in the rain)?|can (?:the |my )?(?:[\w-]+ ?){1,3} get wet|what (?:if|happens if) it rains on (?:the"
                     r" |my )?(?:[\w-]+ ?){1,3})$", re.I)
_ORDER = re.compile(r"^(?:what(?:'s| is) the order (?:to|of|for) build(?:ing)? a (?:house|home)|what order do (?:i|you) "
                    r"build a (?:house|home)(?: in)?|in what order (?:do|does) a (?:house|home) get built|what are the "
                    r"(?:steps|phases) (?:to|of|for) build(?:ing)? a (?:house|home)|how do (?:i|you) build a (?:house|"
                    r"home))$", re.I)
_AFTER = re.compile(r"^what (?:comes|goes|happens) (?:after|next after) (?:the )?(?P<what>.+)$", re.I)
_MISSION = re.compile(r"^(?:(?:make|start|set up|create) (?:the |my |a )?house build (?:a |into a )?mission|make (?:a )?"
                      r"mission (?:for|of) (?:the |my )?house build|plan (?:the |my )?house build)$", re.I)


def reply(context, words: str) -> Optional[str]:
    """The code route (see the module's opening): a "can I ...?" only with a building part and a day named ("can I
    pour the footings Thursday?"; "should I paint the shed?" is advice, "can I frame a picture this weekend" isn't
    building); None for other words."""
    text = re.sub(r"\s*[?.!]+$", "", " ".join(str(words or "").replace("’", "'").split()))
    text = re.sub(r"^(?:hey mia,? |mia,? )", "", text, flags=re.I)
    if _MISSION.match(text):
        return make_mission(context)
    if _NEXT.match(text):
        return say_next(context)
    if _ORDER.match(text):
        return say_order()
    if _EXCLUDE.search(text):
        return None
    after = _AFTER.match(text)
    if after and re.search(rf"\b(?:{_PART}|plumbing|wiring|electrical|rough-?ins?)\b", after.group("what"), re.I):
        return say_after(after.group("what"))
    if _SITS_Q.match(text):
        low = text.lower()
        for pattern, answer in _SITS:
            if re.search(rf"\b(?:{pattern})\b", low):
                return BY_ID[answer].sits if answer in BY_ID else answer
        return None
    if _CAN.match(text):
        return say_can(context, text)
    return None
