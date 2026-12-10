"""
core.self_reliance
====================

The self-reliance map (Zac, 2026-11-29: "organize Woodworking skills, Crafting skills, building skills, homesteading
skills, gardening skills, greenhouse skills ... structure them as missions and orient the user on how to efficiently
progress and develop ... keep track and be able to display your progress in cool ways by understanding how you have
developed your environment and life"). One picture of the whole homestead life, read from the records that already
hold it, never kept twice:

- **The areas** (`AREAS`): grow food, greenhouse, animals, preserve, build, woodworking, water and power, make and
  sell, wild skills. Each has its courses (core/paths.py programs), the structures that show it on the land
  (core/life_milestones.STRUCTURES, built when a Workshop project that builds one is Complete), and, where there is
  one, a record that measures it (pounds harvested, eggs, jars, sales).
- **Its tier** (`area_state`), 0 to 5, Untouched, Seed, Sprout, Rooted, Producing, Abundant: from the courses (started,
  and the share of their checks passed: the best course in the area counts), the share of its structures built, and
  the marks its record has crossed, scaled to what the area has. Anything real done gives at least Seed; the work
  alone (built and logged, no course) reaches Producing.
- **What to work on next** (`next_steps`): worked out in code, never by the model. An area waits on what it needs
  (animals need a coop built first, so building; preserving needs a garden; a greenhouse the garden's basics); among
  the rest, the least developed first, the ones in season (by month, flipped south of the equator from his town's
  latitude) and the ones that open others raised. Each step is concrete: the next open check of a course he's on
  (core/paths.next_step's own words), a course to start (offered as the `path.start` card his press starts, so its
  weekly homework becomes his missions), a structure to build, or the record's next mark.
- **A mission toward the next tier** (`mission_plan`, `make_mission`; the action `homestead.mission`, the page's
  Make It A Mission and the tool `homestead_mission`): the record's next mark as an objective counted from the
  records (it finishes itself as he logs), the open checks of the course he's on (or starting it), and the next
  structure to build, each his own.
- **Guilds, ranks, titles and a class** (docs/MISSION_SYSTEM.md sections 3 and 5): each area is a guild (`GUILDS`),
  its rank following the area's real tier (`rank_of`: Seed and Sprout Apprentice, Rooted and Producing Journeyman,
  Abundant Master); the area's mission is its rank-up trial when its next tier crosses a rank. Titles are earned from
  real feats across the areas (`TITLES`: Provider, Keeper of the Larder, Builder of the Homestead...), never picked;
  the class emerges from where his tiers are (`life_class`: Homesteader, Maker, Wildcrafter, Engineer, or two).
- **This month** (`month`, `make_month_mission`; the action `homestead.month`): the areas in season now with their
  next steps, his own records' items for the month (the garden's dates, his upkeep: core/homestead_year) and the
  season's usual work, together; made one mission ("December on the homestead") on his press.
- **What to build next** (`build_next`, `say_build_next`): the structures on the land, one under way first, then one
  planned, then the next to come in the areas his next steps put first; and **getting started** (`getting_started`):
  skills, water, food, money in, power last, each with what MIA does for it.
- **The next step off grid** (`offgrid_next`): the Water and power area's own next step, and the cheapest first moves
  (his loads, a battery, solar, rain).
- **The screen** (`screen`): the areas with their tiers (a radar of the nine), the land (every structure: built,
  being built, or still to come), the next steps, and the timeline of what he's done (courses started, stages
  finished, unlocks, dated, from the history).

Asked: "how self-sufficient am I?", "show my homestead progress" (`say`), "what's next for my homestead?" (`say_next`;
a bare "what should I work on next?" is the progress plan's, which reads this too).
Read-only: nothing here changes a record.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Callable, Optional

from core.logger import get_logger

log = get_logger(__name__)

TIERS = ("Untouched", "Seed", "Sprout", "Rooted", "Producing", "Abundant")
NO_COURSE_MOST = 0.8  # the work alone (structures, the record) reaches Producing; Abundant takes the course too
MOST_OPEN = 3  # courses on the go at once before she offers another
PATH_START, PATH_CHECKS, STRUCTURES_SHARE, RECORD_SHARE = 0.5, 2.0, 1.5, 1.5


def _produce(context) -> float:
    """Pounds of harvest weighed (core/life_milestones)."""
    from core.life_milestones import produce_pounds

    return produce_pounds(context)


def _eggs(context) -> float:
    """Eggs in the flock book (core/life_milestones)."""
    from core.life_milestones import eggs_collected

    return eggs_collected(context)


def _jars(context) -> float:
    """Jars put up on the canning shelf (core/life_milestones)."""
    from core.life_milestones import jars_canned

    return jars_canned(context)


def _sales(context) -> float:
    """Sales in the workshop's ledger (core/life_milestones)."""
    from core.life_milestones import sales_made

    return sales_made(context)


@dataclass(frozen=True)
class Record:
    """What measures an area: its words after the unit ("150 eggs collected"), how it's read (context -> a number),
    its unit, the marks it crosses, and the lifetime stat a mission's objective counts it by
    (core/mission_trophies.STATS)."""
    what: str
    read: Callable
    unit: str
    marks: tuple
    stat: str = ""


@dataclass(frozen=True)
class Area:
    """One area of a self-reliant life: its id, name, icon and what it is; its courses (program ids), its structures
    (life_milestones reward ids), its record (or None), what it needs first ((area id, why)), and the months it's in
    season in the northern hemisphere, with why, and whether that season is the calendar's (the holiday markets)
    rather than the weather's."""
    id: str
    name: str
    icon: str
    about: str
    programs: tuple
    structures: tuple = ()
    record: Optional[Record] = None
    needs: tuple = ()
    months: tuple = ()
    season: str = ""
    by_calendar: bool = False  # its season is the calendar's, not the weather's: it never turns round in the south


AREAS: tuple[Area, ...] = (
    Area("grow", "Grow food", "🌱", "Soil, seeds and a garden that feeds you.", ("gardening",),
         ("built_raised_beds", "built_orchard"), Record("harvested and weighed", _produce, "lb", (10, 100, 500, 1000), "produce_pounds"),
         (), (2, 3, 4, 5, 6, 7, 8, 9), "the growing season"),
    Area("greenhouse", "Greenhouse", "🏡", "Growing under cover, all year.", ("greenhouse",),
         ("built_greenhouse", "built_aquaponics"), None, (("grow", "a garden's basics come first"),),
         (9, 10, 11, 12, 1, 2, 3), "under cover is how the cold months grow"),
    Area("animals", "Animals", "🐔", "A flock kept well, and its eggs.", ("chickens",),
         ("built_chicken_coop", "built_barn", "built_fence"), Record("collected", _eggs, "eggs",
                                                                     (12, 120, 600, 1200), "eggs_collected"),
         (("build", "a safe coop has to be built first"),), (3, 4, 5), "chicks are started in spring"),
    Area("preserve", "Preserve", "🫙", "The harvest put by for the winter.", ("preserving",), ("built_cold_room",),
         Record("put up", _jars, "jars", (6, 50, 200, 500), "jars_canned"), (("grow", "it needs a harvest to put by"),),
         (7, 8, 9, 10), "harvest is when food is put by"),
    Area("build", "Build", "🔨", "Framing, sheds and the buildings a homestead runs on.", ("carpentry",),
         ("built_shed", "built_workshop", "built_garage"), None, (), (4, 5, 6, 7, 8, 9, 10),
         "the dry, warm months are for building"),
    Area("woodwork", "Woodworking", "🪚", "Furniture, tools and the things you make at the bench.", ("woodworking",),
         (), None, (), (11, 12, 1, 2), "the cold months are for shop work"),
    Area("power", "Water and power", "☀️", "Water caught or pumped, and power of your own.",
         ("offgrid", "salvage_water", "salvage_filter", "salvage_rocket", "salvage_solar_heat",
          "salvage_pedal", "salvage_wind", "salvage_hydro", "salvage_ram", "salvage_spring", "salvage_rain", "salvage_dryer", "salvage_cellar",
          "soldering"),
         ("built_water_system", "built_well_pump", "built_power_station"), None,
         (("build", "building comes before the install"),), (4, 5, 6, 7, 8, 9, 10),
         "installs go in through the dry, warm months"),
    Area("sell", "Make and sell", "🧵", "Crafts made well, and sold.", ("crafts", "business"), (),
         Record("made", _sales, "sales", (1, 10, 50, 200), "sales_made"), (("woodwork", "something to sell first"),),
         (10, 11, 12), "the holiday markets", by_calendar=True),
    Area("wild", "Wild skills", "🏕️", "Fire, water, shelter and fishing: at home in the woods.",
         ("bushcraft", "fishing"), (), None, (), (4, 5, 6, 7, 8, 9, 10), "the woods are kinder in the warm months"),
)
BY_ID = {a.id: a for a in AREAS}


def _structures() -> dict:
    """The structures by reward id (core/life_milestones.STRUCTURES)."""
    from core.life_milestones import STRUCTURES

    return {s.reward_id: s for s in STRUCTURES}


def _projects(context) -> list:
    """The Workshop's projects, or [] without them."""
    projects = getattr(context, "projects", None)
    try:
        return list(projects.all_projects()) if projects is not None else []
    except Exception:  # noqa: BLE001 - a store that can't be read shows nothing built
        log.exception("Self-reliance: the projects couldn't be read")
        return []


def structure_states(context) -> dict:
    """Every structure's state: "built" (a Complete project built it), "building" (an Active one names it), "planned"
    (one in Planning or On Hold: core/project_manager.PROJECT_STATUSES) or "" (not yet), by reward id."""
    from core.life_milestones import structure_of

    out = {rid: "" for rid in _structures()}
    for project in _projects(context):
        found = structure_of(getattr(project, "name", ""))
        if found is None:
            continue
        status = getattr(project, "status", "")
        if status == "Complete":
            out[found.reward_id] = "built"
        elif status == "Active" and out[found.reward_id] != "built":
            out[found.reward_id] = "building"
        elif not out[found.reward_id]:  # Planning or On Hold
            out[found.reward_id] = "planned"
    return out


def _course(context, program_id: str) -> Optional[dict]:
    """A course's state: {id, name, icon, started, stage, stages, passed, checks, open (the next check's words)}; None
    for a program that isn't there."""
    from core import paths

    program = paths.program_of(context, program_id)
    if program is None:
        return None
    book = getattr(context, "paths", None)
    record = book.path(program_id) if book is not None else None
    every = [c for s in program.stages for c in s.checks]
    passed = sum(1 for c in every if book is not None and book.passed(program_id, c.id)) if record else 0
    left = paths.open_checks(book, program) if record else []
    return {"id": program.id, "name": program.name, "icon": program.icon, "started": record is not None,
            "stage": paths.stage_of(book, program).number if record else 0, "stages": len(program.stages),
            "passed": passed, "checks": len(every), "open": left[0].what if left else ""}


def _said(description: str) -> dict:
    """Pure logic. A structure's milestone words ("Built the greenhouse.", "Planted the orchard.", "Put in the well
    pump.") as {name: "the greenhouse", verb: "Build"}: what it is, and the word for making it."""
    words = description.rstrip(".")
    for done, verb in (("Built ", "Build"), ("Planted ", "Plant"), ("Put in ", "Put in")):
        if words.startswith(done):
            return {"name": words[len(done):], "verb": verb}
    return {"name": words, "verb": "Build"}


def area_state(context, area: Area, built: Optional[dict] = None) -> dict:
    """An area worked out: {id, name, icon, about, tier, tier_name, score (0 to 1), courses, structures: [{id, name,
    verb, icon, state}], record: {what, value, unit, crossed, next} or None, guild, rank (its tier's), trial (the
    rank its next tier earns, or "")}. The score is the course, structures and
    record together, or the work alone (structures and record, up to `NO_COURSE_MOST`), whichever is more."""
    built = structure_states(context) if built is None else built
    known = _structures()
    courses = [c for c in (_course(context, p) for p in area.programs) if c is not None]
    course_part = max(((PATH_START + PATH_CHECKS * c["passed"] / max(1, c["checks"])) if c["started"] else 0.0
                       for c in courses), default=0.0)
    structures = [{"id": rid, **_said(known[rid].description), "icon": known[rid].icon, "state": built.get(rid, "")}
                  for rid in area.structures if rid in known]
    structure_part = (STRUCTURES_SHARE * sum(1 for s in structures if s["state"] == "built") / len(structures)
                      if structures else 0.0)
    record, record_part = None, 0.0
    if area.record is not None:
        try:
            value = float(area.record.read(context) or 0)
        except Exception:  # noqa: BLE001 - a record that can't be read counts nothing
            log.exception("Self-reliance: %s couldn't be read", area.record.what)
            value = 0.0
        crossed = sum(1 for m in area.record.marks if value >= m)
        record_part = RECORD_SHARE * crossed / len(area.record.marks)
        record = {"what": area.record.what, "value": round(value, 1), "unit": area.record.unit, "crossed": crossed,
                  "next": next((m for m in area.record.marks if value < m), None)}
    most = PATH_START + PATH_CHECKS + (STRUCTURES_SHARE if structures else 0) + (RECORD_SHARE if record else 0)
    score = (course_part + structure_part + record_part) / most
    doing = (STRUCTURES_SHARE if structures else 0) + (RECORD_SHARE if record else 0)
    if doing:  # the work itself, with no course, reaches Producing (5,000 eggs and a coop, barn and fence built)
        score = max(score, NO_COURSE_MOST * (structure_part + record_part) / doing)
    tier = 0 if score <= 0 else max(1, min(5, int(score * 5 + 1e-9)))
    return {"id": area.id, "name": area.name, "icon": area.icon, "about": area.about, "tier": tier,
            "tier_name": TIERS[tier], "score": round(score, 3), "courses": courses, "structures": structures,
            "record": record, "guild": GUILDS.get(area.id, ""), "rank": RANKS[tier], "trial": trial_for(tier)}


def areas(context) -> list[dict]:
    """Every area worked out, in `AREAS` order."""
    built = structure_states(context)
    return [area_state(context, a, built) for a in AREAS]


def _southern(context) -> bool:
    """Whether his town is south of the equator (core/weather.place), so the seasons turn round."""
    try:
        from core import weather

        got = weather.place(context)
    except Exception:  # noqa: BLE001 - no town: the northern months
        return False
    return bool(got) and got["lat"] < 0


def in_season(area: Area, month: int, southern: bool = False) -> bool:
    """Pure logic. Whether a month is in an area's season (its months, six on from them south of the equator, unless
    its season is the calendar's)."""
    months = {((m + 5) % 12) + 1 for m in area.months} if southern and not area.by_calendar else set(area.months)
    return month in months


def _step(area: Area, state: dict) -> Optional[dict]:
    """Pure logic. An area's next concrete step: the next open check of a course he's on, else a course to start (the
    `path.start` card), else a structure to build, else the record's next mark; None when it's all done."""
    on = [c for c in state["courses"] if c["started"] and c["open"]]
    if on:
        c = on[0]
        return {"title": f"{c['name']}: {c['open']}", "kind": "check", "course": c["id"], "action": None}
    fresh = [c for c in state["courses"] if not c["started"]]
    if fresh:
        c = fresh[0]
        return {"title": f"Start {c['name']}", "kind": "course", "course": c["id"],
                "action": {"kind": "path.start", "params": {"path": c["id"]}}}
    building = [s for s in state["structures"] if s["state"] == "building"]
    if building:
        name = building[0]["name"]
        return {"title": "Finish " + ("the " + name[2:] if name.startswith("a ") else name), "kind": "structure",
                "course": "", "action": None}
    planned = [s for s in state["structures"] if s["state"] == "planned"]
    if planned:
        return {"title": f"{planned[0]['verb']} {planned[0]['name']} (it's planned in the Workshop)",
                "kind": "structure", "course": "", "action": None}
    todo = [s for s in state["structures"] if not s["state"]]
    if todo:
        return {"title": f"{todo[0]['verb']} {todo[0]['name']}", "kind": "structure", "course": "", "action": None}
    record = state["record"]
    if record and record["next"] is not None:
        return {"title": f"Reach {record['next']:g} {record['unit']} {record['what']} ({record['value']:g} so far)",
                "kind": "record", "course": "", "action": None}
    return None


def next_steps(context, today: Optional[date] = None, many: int = 3, states: Optional[list] = None) -> list[dict]:
    """What to work on next, best first: [{area, icon, title, why: [...], kind, course, action}]. A course on the go
    comes first (the next check), and no new course is offered once `MOST_OPEN` are on the go, so following her
    advice finishes things rather than starting course after course (the Fable review). An untouched area whose need
    is untouched too waits (chickens before any building) and raises the area it waits on; one begun never waits
    (hens kept mean a coop). Then the least developed first, raised in season."""
    today = today or date.today()
    states = states if states is not None else areas(context)
    by_id = {s["id"]: s for s in states}
    southern = _southern(context)
    waiting_on: dict = {}
    blocked = {a.id for a in AREAS if by_id[a.id]["tier"] < 1 and any(by_id[n]["tier"] < 1 for n, _ in a.needs)}
    for area in AREAS:
        for need, why in area.needs:
            if area.id in blocked and by_id[need]["tier"] < 1:
                waiting_on.setdefault(need, []).append((area, why))
    on_the_go = sum(1 for s in states for c in s["courses"] if c["started"] and c["open"])
    out = []
    for order, area in enumerate(AREAS):
        state = by_id[area.id]
        if area.id in blocked:  # waits on what it needs (begun already, it never waits: he has hens, so a coop)
            continue
        step = _step(area, state)
        if step is None or (step["kind"] == "course" and on_the_go >= MOST_OPEN):
            continue  # finish what's on the go before another course
        why, rank = [], (5 - state["tier"]) * 2.0
        if step["kind"] == "check":
            rank += 8  # a course on the go comes before starting another
            why.append("you're on it")
        if state["tier"] == 0:
            why.append("you haven't started on it yet")
        elif step["kind"] != "check":
            why.append(f"it's at {state['tier_name']}")
        if in_season(area, today.month, southern):
            rank += 3
            why.append(f"in season: {area.season}")
        if area.id in waiting_on:
            rank += 2 * len(waiting_on[area.id])
            names = [a.name for a, _ in waiting_on[area.id]]
            why.append("it opens " + (" and ".join(names) if len(names) < 3 else ", ".join(names[:-1]) + " and "
                                      + names[-1]))
        out.append((-rank, order, {"area": area.id, "name": area.name, "icon": area.icon, **step, "why": why}))
    out.sort(key=lambda r: (r[0], r[1]))
    return [r[2] for r in out[:many]]


def timeline(context, many: int = 40) -> list[dict]:
    """What he's done, newest first, dated: courses started and stages finished (the paths' history) and every unlock
    (core/achievement_cards.log: structures built, chains crossed). [{when, icon, text}]."""
    from core import life_events

    rows = []
    try:
        for e in life_events.events_for(context, types=("path_started", "path_stage_done")):
            rows.append({"when": e.at, "icon": "📘" if e.type == "path_started" else "🎓", "text": e.summary})
    except Exception:  # noqa: BLE001 - a history that can't be read leaves it out
        log.exception("Self-reliance: the paths' history couldn't be read")
    try:
        from core.achievement_cards import log as unlocks

        for card in unlocks(context):
            if card.get("when"):
                rows.append({"when": card["when"], "icon": card.get("icon", "🏆"),
                             "text": f"{card.get('name', '')}: {card.get('description', '')}".strip(": ")})
    except Exception:  # noqa: BLE001
        log.exception("Self-reliance: the unlocks couldn't be read")
    rows.sort(key=lambda r: r["when"], reverse=True)
    return rows[:many]


def screen(context, today: Optional[date] = None) -> dict:
    """The page (web/growth.html): {areas, level: {sum, most, share}, land: [every structure with its area and state],
    next, timeline, titles (earned first), class, month (`month`), production (what was made this month, its worth
    and money, `_production`), food_plan (a year's vegetables for his household, `_food_plan`), rotation (next year's beds,
    `_rotation`)}."""
    states = areas(context)
    land = [{**s, "area": a["id"]} for a in states for s in a["structures"]]
    total = sum(a["tier"] for a in states)
    return {"areas": states, "level": {"sum": total, "most": 5 * len(states), "share": round(total / (5 * len(states)),
                                                                                         3)},
            "land": land, "next": next_steps(context, today, 3, states), "timeline": timeline(context),
            "titles": titles(states), "class": life_class(states), "month": month(context, today, states),
            "production": _production(context, today), "food_plan": _food_plan(context),
            "rotation": _rotation(context)}


def _rotation(context) -> Optional[dict]:
    """Next year's beds (core/crop_rotation): {beds, repeats}; None when it can't be worked out."""
    try:
        from core import crop_rotation

        return {"beds": crop_rotation.rotation(context), "repeats": crop_rotation.repeats(context)}
    except Exception:  # noqa: BLE001 - the page shows without it
        log.exception("My Homestead: the rotation couldn't be worked out")
        return None


def _food_plan(context) -> Optional[dict]:
    """A year's vegetables for his household (core/food_plan.plan), for the page, with the draft garden plan Make It
    My Garden Plan sends (`garden`); None when it can't be worked out."""
    try:
        from core import food_plan

        got = food_plan.plan(food_plan._people(context, None))
        return {**got, "garden": food_plan.garden_params(got)}  # what Make It My Garden Plan drafts
    except Exception:  # noqa: BLE001 - the page shows without it
        log.exception("My Homestead: the food plan couldn't be worked out")
        return None


def _production(context, today: Optional[date] = None) -> Optional[dict]:
    """What the homestead made this month (core/production.month) for the page, with it said in words; None when it
    can't be read."""
    try:
        from core import production

        got = production.month(context, today)
        return {**got, "said": production.say(context, today), "prices": production.prices(context)}
    except Exception:  # noqa: BLE001 - the page shows without it
        log.exception("My Homestead: what was made couldn't be read")
        return None


def say(context, today: Optional[date] = None) -> str:
    """For "how self-sufficient am I?": each area's tier and guild rank (the started ones first), the class and titles
    earned (said "Your class: Engineer", never "a Engineer"), what's built, and the next step;
    with nothing yet, a first step and how to ask for more ("what's next for my homestead?")."""
    states = areas(context)
    total = sum(a["tier"] for a in states)
    if total == 0:
        steps = next_steps(context, today, 1, states)
        first = f" A good first step: {steps[0]['title']} ({steps[0]['why'][-1]})." if steps else ""
        return ("Nothing on your homestead map yet: no course started, nothing built or logged." + first
                + " Say \"what's next for my homestead?\" any time.")
    going = sorted((a for a in states if a["tier"]), key=lambda a: -a["tier"])
    parts = [f"{a['name']} {a['tier_name']} ({a['rank']} of {GUILDS[a['id']]})" for a in going]
    built = [s["name"] for a in states for s in a["structures"] if s["state"] == "built"]
    said = (f"Your homestead: {total} of {5 * len(states)} across nine areas. " + "; ".join(parts) + ".")
    kind = life_class(states)
    if kind:
        earned = [t["name"] for t in titles(states) if t["earned"]]
        said += f" Your class: {kind}" + (f"; titles: {', '.join(earned)}" if earned else "") + "."
    if built:
        said += " Built: " + ", ".join(built) + "."
    steps = next_steps(context, today, 1, states)
    if steps:
        said += f" Next: {steps[0]['title']} ({'; '.join(steps[0]['why'])})."
    return said


def say_next(context, today: Optional[date] = None) -> str:
    """For "what's next for my homestead?": the best three steps, each with why; a course to start is said with how to
    start it (the page's Start This Course is its card)."""
    steps = next_steps(context, today)
    if not steps:
        return "Every area's courses, structures and marks are done. Keep going: your records keep counting."
    said = "Here's what I'd work on next: " + " ".join(
        f"{i}. {s['icon']} {s['title']} ({'; '.join(s['why'])})." for i, s in enumerate(steps, 1))
    first = next((s for s in steps if s["kind"] == "course"), None)
    if first:
        said += f" To begin a course, say \"start {first['title'].removeprefix('Start ')}\", or press Start This Course on My Homestead."
    return said


# ------------------------------------------------------------------ a mission toward the next tier

def mission_plan(context, area_id: str) -> dict:
    """A mission toward an area's next tier: {name, icon, summary, objectives: [(description, metric, target, stat)]}:
    the record's next mark counted from the records (core/mission_trophies.STATS: only what's logged after counts),
    the open checks of the course on the go (course_check: each ticks itself when it passes), else the first course's
    first-stage checks (its Apprentice trial), and the next structure to build (structure_built: done when its Workshop project is Complete). KeyError
    for no such area; ValueError when the area has nothing left to do."""
    area = BY_ID[area_id]
    state = area_state(context, area)
    objectives = []
    record = state["record"]
    if record and record["next"] is not None and area.record.stat:
        left = round(record["next"] - record["value"], 1)
        objectives.append((f"{left:g} more {record['unit']} {record['what']} (to {record['next']:g})", "records", left,
                           area.record.stat))
    on = next((c for c in state["courses"] if c["started"] and c["open"]), None)
    if on is not None:
        from core import paths

        program = paths.program_of(context, on["id"])
        for check in paths.open_checks(context.paths, program):  # each ticks itself when the check passes
            objectives.append((f"{on['name']}: {check.what}", "course_check", 1, f"{on['id']}:{check.id}"))
    else:
        fresh = next((c for c in state["courses"] if not c["started"]), None)
        if fresh is not None:  # its first stage's checks, each ticking itself (passed() works before it's started)
            from core import paths

            program = paths.program_of(context, fresh["id"])
            for check in program.stages[0].checks:
                objectives.append((f"{fresh['name']}: {check.what}", "course_check", 1, f"{fresh['id']}:{check.id}"))
    todo = next((s for s in state["structures"] if s["state"] != "built"), None)
    if todo is not None:
        objectives.append((f"{todo['verb']} {todo['name']} (its Workshop project marked Complete)", "structure_built",
                           1, todo["id"]))
    if not objectives:
        raise ValueError(f"{area.name} has nothing left to do: every course, structure and mark is done.")
    goal = TIERS[min(5, state["tier"] + 1)]
    trial = state.get("trial") or trial_for(state["tier"])
    toward = f"From {state['tier_name']} toward {goal}" if state["tier"] < 5 else "Abundant already: what's left"
    counts = " Each objective ticks itself: the records as you log, a check when it passes, a structure when its " \
             "project is Complete." if all(m != "tally" for _, m, _, _ in objectives) else ""
    return {"name": f"{area.name}: {trial} trial" if trial else
            (f"{area.name}: toward {goal}" if state["tier"] < 5 else f"{area.name}: the rest"), "icon": area.icon,
            "summary": f"{area.about} {toward}: what's next in your course, on your land and in your records.{counts}",
            "objectives": objectives}


def _open_mission(context, name: str) -> Optional[str]:
    """The open mission already there for this area (any of its tiers: the name before the colon), or None, so an area
    never has two at once (the Fable review)."""
    missions = getattr(context, "missions", None)
    if missions is None:
        return None
    area = name.split(": ")[0] + ": "
    return next((m.name for m in missions.all_missions()
                 if m.name.startswith(area) and getattr(m, "status", "") not in ("completed", "abandoned")), None)


def make_mission(context, area_id: str) -> str:
    """Makes `mission_plan`'s mission, his own; an area's mission still open (whatever its tier) is said, never a
    second. ValueError when it can't be made (no missions here, no such area, nothing left, one open)."""
    from core.person_settings import person_id

    missions = getattr(context, "missions", None)
    if missions is None:
        raise ValueError("Missions aren't on this MIA.")
    if area_id not in BY_ID:
        raise ValueError("That isn't one of the homestead's areas.")
    plan = mission_plan(context, area_id)
    open_one = _open_mission(context, plan["name"])
    if open_one:
        raise ValueError(f"\"{open_one}\" is still open in your Missions: claim or drop that one first.")
    mission = missions.add_mission(plan["name"], icon=plan["icon"], summary=plan["summary"],
                                   profile_id=person_id(context))
    for description, metric, target, stat in plan["objectives"]:
        missions.add_objective(mission.mission_id, description, metric, target, stat_id=stat)
    n = len(plan["objectives"])
    return f"Made the mission \"{plan['name']}\" with {n} objective{'s' if n != 1 else ''}, in Missions."


def area_named(words: str) -> Optional[str]:
    """Pure logic. The area his words name ("animals", "the chickens", "preserving", "the greenhouse"), the most
    particular first ("make crafts a mission as well" is Make and sell, never the well's), or None."""
    said = " ".join(str(words or "").lower().split())
    names = {"greenhouse": r"greenhouse|aquaponics", "animals": r"animals?|chickens?|hens|flock|livestock",
             "preserve": r"preserv\w*|canning|put(?:ting)? food by", "woodwork": r"wood ?work\w*|the bench",
             "sell": r"make and sell|sell\w*|crafts?|business|candles?|soap(?: making)?|leather\w*",
             "wild": r"wild skills|bushcraft|survival|fishing|hunting|the woods",
             "power": r"water and power|power|solar|electric\w*|the well|well pump|rain catchment",
             "grow": r"grow(?:ing)? food|garden\w*|growing", "build": r"build(?:ing)?|carpentry|construction"}
    import re

    for area_id, pattern in names.items():
        if re.search(rf"\b(?:{pattern})\b", said):
            return area_id
    return None


def _describe(context, params) -> str:
    """The approval sentence for `homestead.mission`; ActionError when it can't be made (one of the area's missions
    still open names it)."""
    from core.actions import ActionError

    area_id = str((params or {}).get("area") or "")
    if area_id not in BY_ID:
        raise ActionError("That isn't one of the homestead's areas.")
    if getattr(context, "missions", None) is None:
        raise ActionError("Missions aren't on this MIA.")
    try:
        plan = mission_plan(context, area_id)
    except ValueError as problem:
        raise ActionError(str(problem)) from None
    open_one = _open_mission(context, plan["name"])
    if open_one:
        raise ActionError(f"\"{open_one}\" is still open in your Missions: claim or drop that one first.")
    return (f"Make the mission \"{plan['name']}\": " + "; ".join(d for d, _, _, _ in plan["objectives"]))


def _do(context, params) -> str:
    """Does `homestead.mission` (the contract keeps its undo); ActionError when it can't be made."""
    from core.actions import ActionError

    try:
        return make_mission(context, str((params or {}).get("area") or ""))
    except ValueError as problem:
        raise ActionError(str(problem)) from None


def _register_actions() -> None:
    """Puts `homestead.mission` on the action contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES["homestead.mission"] = ActionType("homestead.mission", "Make It A Mission",
                                                   {"area": "the area's id (grow, greenhouse, animals...)"},
                                                   _describe, _do)


_register_actions()


# ------------------------------------------------------------------ guilds, ranks, titles and a class (MISSION_SYSTEM.md 3, 5)

GUILDS = {"grow": "the Growers' Guild", "greenhouse": "the Glasshouse Guild", "animals": "the Keepers of the Flock",
          "preserve": "the Preservers' Guild", "build": "the Builders' Guild", "woodwork": "the Woodworkers' Guild",
          "power": "the Water and Power Guild", "sell": "the Makers' Guild", "wild": "the Wildcrafters"}
RANKS = ("", "Apprentice", "Apprentice", "Journeyman", "Journeyman", "Master")  # by tier
CLASSES = (("Homesteader", ("grow", "greenhouse", "animals", "preserve")), ("Maker", ("build", "woodwork", "sell")),
           ("Wildcrafter", ("wild",)), ("Engineer", ("power",)))


def rank_of(tier: int) -> str:
    """Pure logic. A guild rank from an area's tier: "" untouched, Apprentice (Seed, Sprout), Journeyman (Rooted,
    Producing), Master (Abundant)."""
    return RANKS[max(0, min(5, tier))]


def trial_for(tier: int) -> str:
    """Pure logic. The rank the next tier earns when it crosses one ("Journeyman" from Sprout, "Master" from
    Producing; "Apprentice" from Untouched), else ""."""
    if tier >= 5:
        return ""
    return rank_of(tier + 1) if rank_of(tier + 1) != rank_of(tier) else ""


def _tier(states: list, area_id: str) -> int:
    """Pure logic. An area's tier in the worked-out states."""
    return next(s["tier"] for s in states if s["id"] == area_id)


def _built(states: list) -> int:
    """Pure logic. How many structures are built across the areas."""
    return sum(1 for s in states for x in s["structures"] if x["state"] == "built")


@dataclass(frozen=True)
class Title:
    """A title earned from real feats: its name, what it takes (said on the page until it's earned), and the test
    (states -> bool)."""
    name: str
    takes: str
    earned: Callable


TITLES: tuple[Title, ...] = (
    Title("Provider", "Grow food and Animals both Rooted", lambda st: _tier(st, "grow") >= 3 and _tier(st, "animals") >= 3),
    Title("Keeper of the Larder", "Grow food and Preserve both Rooted",
          lambda st: _tier(st, "grow") >= 3 and _tier(st, "preserve") >= 3),
    Title("Builder of the Homestead", "three structures built", lambda st: _built(st) >= 3),
    Title("Jack of All Trades", "six of the nine areas begun", lambda st: sum(1 for s in st if s["tier"]) >= 6),
    Title("Master of One", "any area Abundant", lambda st: any(s["tier"] >= 5 for s in st)),
    Title("Year-Round Grower", "the Greenhouse Producing", lambda st: _tier(st, "greenhouse") >= 4),
    Title("Self-Reliant", "all nine areas Rooted", lambda st: all(s["tier"] >= 3 for s in st)),
)


def titles(states: list) -> list[dict]:
    """Every title with whether it's earned: [{name, takes, earned}], earned first."""
    rows = [{"name": t.name, "takes": t.takes, "earned": bool(t.earned(states))} for t in TITLES]
    return sorted(rows, key=lambda r: not r["earned"])


def life_class(states: list) -> str:
    """Pure logic. The class that emerges from what he does (never picked): the group of areas whose best area is
    furthest along (Homesteader, Maker, Wildcrafter, Engineer; then by the group's mean tier, so four food areas never
    outweigh one wild one by count), two when the second is close behind (within one tier: "Homesteader and Maker");
    "" before anything's begun."""
    scored = sorted(((max(_tier(states, a) for a in areas), sum(_tier(states, a) for a in areas) / len(areas), -order,
                      name) for order, (name, areas) in enumerate(CLASSES)), reverse=True)  # a tie keeps the order
    (top, _, _, first), (second, _, _, runner) = scored[0], scored[1]
    if top == 0:
        return ""
    return f"{first} and {runner}" if second and top - second <= 1 else first


# ------------------------------------------------------------------ this month across the areas

_MONTH_NAMES = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
                "November", "December")


def month(context, today: Optional[date] = None, states: Optional[list] = None) -> dict:
    """This month on the homestead: {label, areas: [{area, name, icon, title, why}] (the areas in season now, each with
    its next step: `_step`, waiting areas left out), records: [what] (his garden's dates and upkeep this month), usual:
    [what] (the season's usual work), mission (an open month's mission, this month's or one left open from before:
    one at a time, or "")}. A course to start is offered only while fewer than `MOST_OPEN` are on the go."""
    from core import homestead_year

    today = today or date.today()
    states = states if states is not None else areas(context)
    by_id = {s["id"]: s for s in states}
    southern = _southern(context)
    rows = []
    starts_left = MOST_OPEN - sum(1 for s in states for c in s["courses"] if c["started"] and c["open"])
    for area in AREAS:
        state = by_id[area.id]
        if not in_season(area, today.month, southern):
            continue
        if state["tier"] < 1 and any(by_id[n]["tier"] < 1 for n, _ in area.needs):
            continue  # waits on what it needs
        step = _step(area, state)
        if step is not None and step["kind"] == "course":
            if starts_left <= 0:
                continue  # three courses on the go: no fourth offered this month either
            starts_left -= 1
        if step is not None:
            rows.append({"area": area.id, "name": area.name, "icon": area.icon, "title": step["title"],
                         "why": area.season, "kind": step["kind"], "course": step["course"]})
    try:
        mine, usual = homestead_year.month_items(context, today, today)
    except Exception:  # noqa: BLE001 - a record that can't be read leaves its part out
        log.exception("Self-reliance: the month's records couldn't be read")
        mine, usual = [], []
    label = f"{today:%B} on the homestead"
    missions = getattr(context, "missions", None)
    open_one = next((m.name for m in (missions.all_missions() if missions is not None else [])
                     if m.name.endswith(" on the homestead") and m.name.split(" ")[0] in _MONTH_NAMES
                     and getattr(m, "status", "") not in ("completed", "abandoned")), "")
    return {"label": label, "areas": rows, "records": [what for _day, what in mine][:8], "usual": usual,
            "mission": open_one}


def make_month_mission(context, today: Optional[date] = None) -> str:
    """This month as one mission ("December on the homestead"): each in-season area's next step (a course's check
    ticking itself where there is one, a course to start ticked by its first check passing), his records' items and the season's usual work, each a tick. ValueError when
    there's nothing for the month, no missions here, or the month's mission is already open."""
    from core import paths
    from core.person_settings import person_id

    missions = getattr(context, "missions", None)
    if missions is None:
        raise ValueError("Missions aren't on this MIA.")
    got = month(context, today)
    if got["mission"]:
        raise ValueError(f"\"{got['mission']}\" is already in your Missions.")
    objectives = []
    for row in got["areas"]:
        if row["kind"] == "check":
            program = paths.program_of(context, row["course"])
            check = paths.open_checks(context.paths, program)[0]
            objectives.append((f"{row['icon']} {row['title']}", "course_check", 1, f"{row['course']}:{check.id}"))
        elif row["kind"] == "course":  # starting it: its first check ticks this
            first = paths.program_of(context, row["course"]).stages[0].checks[0]
            objectives.append((f"{row['icon']} {row['title']} and {first.what[:1].lower() + first.what[1:]}",
                               "course_check", 1, f"{row['course']}:{first.id}"))
        else:
            objectives.append((f"{row['icon']} {row['title']}", "tally", 1, ""))
    objectives += [(what[:1].upper() + what[1:], "tally", 1, "") for what in got["records"] + got["usual"]]
    if not objectives:
        raise ValueError("Nothing falls this month: no area in season with a step, nothing in your records.")
    mission = missions.add_mission(got["label"], icon="\U0001F4C5", profile_id=person_id(context),
                                   summary="What this month is for across the homestead: the areas in season, your "
                                           "garden's dates and upkeep, and the season's usual work.")
    for description, metric, target, stat in objectives:
        missions.add_objective(mission.mission_id, description, metric, target, stat_id=stat)
    return f"Made the mission \"{got['label']}\" with {len(objectives)} objectives, in Missions."


def _describe_month(context, params) -> str:
    """The approval sentence for `homestead.month`, for his own clock's month; ActionError when it can't be made."""
    from core.actions import ActionError

    if getattr(context, "missions", None) is None:
        raise ActionError("Missions aren't on this MIA.")
    from core import clock

    got = month(context, clock.today(context))
    if got["mission"]:
        raise ActionError(f"\"{got['mission']}\" is already in your Missions.")
    n = len(got["areas"]) + len(got["records"]) + len(got["usual"])
    if not n:
        raise ActionError("Nothing falls this month.")
    return f"Make the mission \"{got['label']}\": {n} things for the month across the homestead"


def _do_month(context, params) -> str:
    """Does `homestead.month` for his own clock's month (the contract keeps its undo); ActionError when it can't be
    made."""
    from core.actions import ActionError

    from core import clock

    try:
        return make_month_mission(context, clock.today(context))
    except ValueError as problem:
        raise ActionError(str(problem)) from None


def _register_month() -> None:
    """Puts `homestead.month` on the action contract."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES["homestead.month"] = ActionType("homestead.month", "Make This Month A Mission", {}, _describe_month,
                                                 _do_month)


_register_month()


def build_next(context, today: Optional[date] = None, many: int = 3) -> list[dict]:
    """What to build next on the land, best first: one being built first (finish it), then one planned, then the next
    still to come in the areas his next steps put first: [{area, icon, name, verb, state}]."""
    from core.assistant_plan_actions import structure_for

    states = areas(context)
    order = [s["area"] for s in next_steps(context, today, 9, states)]  # the areas his next steps put first
    ranked = sorted(states, key=lambda a: order.index(a["id"]) if a["id"] in order else len(order))
    out = []
    for rank in ("building", "planned", ""):
        for a in ranked:
            for s in a["structures"]:
                if s["state"] == rank and len(out) < many:
                    out.append({"area": a["name"], "icon": a["icon"], "name": s["name"], "verb": s["verb"],
                                "state": rank, "priced": bool(structure_for(s["name"]))})
    return out


def say_build_next(context, today: Optional[date] = None) -> str:
    """For "what should I build next for the homestead?": the structures to build next, best first, never a course."""
    got = build_next(context, today)
    if not got:
        return "Everything on the homestead's list is built. Ask \"what's next for my homestead?\" for what to grow into."
    parts = []
    for n, s in enumerate(got, 1):
        doing = {"building": "finish it, it's under way", "planned": "it's planned in the Workshop"}.get(s["state"], "")
        parts.append(f"{n}. {s['verb']} {s['name']} for {s['area']}" + (f" ({doing})" if doing else ""))
    priced = next((s for s in got if s["priced"]), None)
    tail = (f" Ask \"what would {s['name']} cost to build?\" with its size and I'll price it." if priced else "")
    return "To build next: " + "; ".join(parts) + "." + tail


def getting_started(context, today: Optional[date] = None) -> str:
    """For "how do I start an off-grid homestead with no money?": the order that costs least and pays first (skills,
    then water, then food, power last), each with what MIA can do for it, then his own next steps; general guidance,
    said as that."""
    steps = [s["title"] for s in next_steps(context, today, 3)]
    return ("Start where it costs least and pays back first. 1. Skills, free: the courses (\"teach me about off grid "
            "solar\", gardening, carpentry) cost nothing but time. 2. Water: catch rain off a roof you already have "
            "into barrels (\"how much rain could I catch off a 400 square foot roof?\"). 3. Food: a garden from seed "
            "and a few hens, the cheapest calories there are (\"how much should I plant to feed my family?\"). "
            "4. Money in before money out: sell what you make (\"how do I make more money from the homestead?\"). "
            "5. Power last, it costs the most: size it to the essentials first (\"how much solar do I need?\"). "
            + ("Your own next steps: " + "; ".join(steps) + "." if steps else ""))


def offgrid_next(context) -> str:
    """For "what's the next step to get off grid?": the Water and power area's own next step (the course he's on, the
    off-grid course to start, or the next water or power build), what it's waiting on, and the cheapest first moves
    MIA can work out for him (his loads, a battery, the solar to fill it, rain off his roof)."""
    states = areas(context)
    state = next((s for s in states if s["id"] == "power"), None)
    area = next((a for a in AREAS if a.id == "power"), None)
    if state is None or area is None:
        return getting_started(context)
    step = _step(area, state)
    waits = [why for need, why in area.needs
             if next((s for s in states if s["id"] == need), {"tier": 1})["tier"] < 1 and state["tier"] < 1]
    said = "Next toward off grid: " + (step["title"] if step else "the water and power on your map are all done")
    if waits:
        said += f" (though {waits[0]}: a start on Build comes first)"
    said += (". Before buying anything: tell me what has to keep running (\"the well pump draws 1000 watts for an "
             "hour a day\"), then ask \"how big a battery do I need?\" and \"how much solar do I need?\"; and "
             "\"how much rainwater can I collect?\" for the water off your roof. Water first, power last: it costs "
             "the most.")
    return said

