"""
core.adventures
=================

Adventures (docs/MISSION_SYSTEM.md section 1; roadmap item 4 in docs/future/FULL_VISION_ROADMAP.md): "anything outside
the norm, built from that day's project". Three things become one: **a project started**, **a calendar event that
isn't routine** (one that doesn't repeat), or **his words**, "today I'm building a bench". It becomes a mission named
for its guild and his rank there ("Woodworkers' Guild, Apprentice Quest: build the entry bench"), its objectives the
thing's real steps, worked out in code, never by the model:

- **A project's open tasks**, each a `project_task` objective that ticks itself when the task is done on the project
  (core/mission_manager.py); the mission is part of the project (core/mission_projects.py), so the project's page
  shows it.
- Else **a furniture plan** the words name (core/wood_plans.py, by its own name: "bench", "spice rack"), its steps at
  the plan's own size, each a tick.
- Else **a trade job** the words name (core/trades.py's jobs, by their own words with whole-word matching: "a chicken
  coop", "a raised bed"). **His rank decides the size of the quest** (section 3): an Apprentice gets every step, a
  Journeyman or Master one objective per phase.
- Else, for a calendar event, getting ready for it, the event itself and telling its story in his journal.
- Otherwise it can't be made, and what to do is said: give the project its tasks.

**Said in passing, strictly** (the Fable review): "I'm <doing> X today" takes a plan's or job's steps only for a verb
that makes something new (`BUILDS`: never "I'm fixing the deck"), names a plan or job by a one-word name only when
that word is the whole thing ("a bench", never "a bench grinder" or "the windows on the truck"), a project only when
his words are in its name (never "a bench for the chicken coop" as the coop), and "it" only in "make it an
adventure". Naming nothing it raises `Unnamed`, and the voice tool lets the turn answer his words instead ("I'm making
dinner today"). Two projects that match are asked about ("Which one: ...?"), never guessed.

**The guild and rank** come from My Homestead's areas (core/self_reliance.py): a furniture plan is the Woodworkers'
Guild, else the area the thing's words name, else the job's trade; his rank is that area's (an untouched area's
first quest is an Apprentice's). Nothing matched: a plain "Adventure: ...".

**One at a time per thing**: an adventure is marked by its `occurrence_key` ("adventure:project:<id>",
"adventure:event:<id>:<day>", "adventure:plan:<id>:<day>", "adventure:job:<id>:<day>"), and one still open is said,
never a second. **Proposed, never made by itself** (section 2.1): `in_view` finds today's (a project started today
or yesterday with no mission yet, else a one-off event today that names something to build) for the morning quest log
(core/morning_briefing.quest_line); it's made on his press, the action `mission.adventure` (the project page's Make It
An Adventure, or by voice, the make_adventure tool).
"""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

PREFIX = "adventure:"
STARTED_DAYS = 1  # a project made today or yesterday counts as just started (offered at most two mornings)
DONE = ("completed", "abandoned")

# A furniture plan by its own names (core/wood_plans.PLANS), the longest said first: "a toy box" is never the planter.
PLAN_WORDS = {"nightstand": ("nightstand", "night stand", "bedside table"),
              "entry-bench": ("entry bench", "bench"),
              "shoe-rack": ("shoe rack",),
              "over-toilet-shelf": ("over the toilet shelf", "over-the-toilet shelf", "toilet shelf"),
              "coffee-table": ("coffee table",),
              "planter-box": ("planter box", "planter"),
              "toy-box": ("toy box", "toy chest"),
              "closet-tower": ("closet tower", "closet shelf tower", "closet shelves"),
              "step-stool": ("step stool", "stool"),
              "spice-rack": ("spice rack",)}
TRADE_AREAS = {"carpentry": "build", "exterior": "build", "concrete": "build", "site": "build", "finishing": "build",
               "electrical": "power", "plumbing": "build", "hvac": "build", "appliances": "build",
               "aquaponics": "greenhouse"}
# A job whose name doesn't say its area: the homestead's water (a rain barrel, the well, the septic), the garden's
# compost and cold frame, the harvest's cold storage, the shop's own bench.
JOB_AREAS = {"rain_barrel": "power", "well_shock": "power", "septic_care": "power", "compost_bin": "grow",
             "cold_frame": "grow", "cold_room": "preserve", "root_cellar": "preserve", "workbench": "woodwork"}
_ARTICLE = re.compile(r"^(?:a|an|the|my|our|some)\s+", re.I)


def _norm(words: str) -> str:
    """Pure logic. Lowercase, one space, curly apostrophes straightened."""
    return " ".join(str(words or "").replace("’", "'").lower().split())


def _said(phrase: str, words: str) -> bool:
    """Pure logic. Whether a name is said: a name of two words or more as whole words in them ("a toy box for my
    nephew"); a one-word name only as the whole thing ("a bench", "the deck", "two benches"), never beside another
    noun ("a bench grinder", "a deck of cards", "the windows on the truck", "a bar stool"). A plural is allowed."""
    several = " " in phrase.strip()
    phrase = re.escape(phrase) + r"(?:e?s)?"
    if several:
        return re.search(rf"\b{phrase}\b", words) is not None
    return re.fullmatch(rf"(?:(?:a|an|the|my|our|some|two|three|a new|new|another|a few)\s+)?{phrase}", words) is not None


def named(words: str):
    """The furniture plan or trade job the words name, plans and jobs together and the longest name winning ("a work
    bench" is the workbench job, never the entry bench; "a toy box" never the planter): ("plan", plan id), ("job",
    the job) or None."""
    from core import trades

    trades._loaded()
    said = _norm(words).strip(" ?.!")
    best, length = None, 0
    for plan_id, names in PLAN_WORDS.items():
        for name in names:
            if len(name) > length and _said(name, said):
                best, length = ("plan", plan_id), len(name)
    for job in trades.JOBS.values():
        for word in job.words:
            if len(word) > length and _said(word.lower(), said):
                best, length = ("job", job), len(word)
    return best


def plan_named(words: str) -> Optional[str]:
    """Pure logic. The furniture plan the words name (`named`), or None."""
    got = named(words)
    return got[1] if got and got[0] == "plan" else None


def job_named(words: str):
    """The trade job the words name (`named`), or None ("painting a picture" is never the paint job)."""
    got = named(words)
    return got[1] if got and got[0] == "job" else None


# What he says he's doing, as a quest's verb ("today I'm building a bench" is "build a bench"); a fixed list, never a
# guessed conjugation.
VERBS = {"building": "build", "making": "make", "fixing": "fix", "framing": "frame", "painting": "paint",
         "putting up": "put up", "repairing": "repair", "starting": "start", "planting": "plant", "canning": "can",
         "sewing": "sew", "pouring": "pour", "wiring": "wire", "installing": "install", "hanging": "hang",
         "digging": "dig", "cutting": "cut", "finishing": "finish", "working on": "work on", "doing": "do",
         "setting up": "set up", "laying": "lay", "raising": "raise", "clearing": "clear", "cleaning": "clean",
         "tiling": "tile", "roofing": "roof", "replacing": "replace", "insulating": "insulate", "fencing in": "fence in"}
# The verbs that make something new: only these take a plan's or job's steps ("I'm fixing the deck" is never the
# deck's build-from-scratch walkthrough).
BUILDS = {"build", "make", "frame", "put up", "start", "raise", "pour", "install", "wire", "set up", "dig", "lay",
          "tile", "roof", "insulate", "plant", "hang", "fence in"}
_VERB = "|".join(sorted((re.escape(v) for v in VERBS), key=len, reverse=True))
_INFINITIVE = "|".join(sorted((re.escape(v) for v in set(VERBS.values())), key=len, reverse=True))
# "make the chicken coop an adventure", "turn the shed into an adventure"
ASK_MAKE = re.compile(r"^\s*(?:hey mia,?\s+)?(?:make|turn)\s+.+?\s+(?:into\s+)?an\s+adventure\s*[?.!]*\s*$", re.I)
_DOING = re.compile(rf"^(?:hey mia,?\s+)?(?:today,?\s+)?i(?:'?m| am)\s+(?:going to be\s+|gonna be\s+)?"
                    rf"(?P<v>{_VERB})\s+(?P<t>.+?)(?:\s+today)?$")
_GOING = re.compile(rf"^(?:hey mia,?\s+)?(?:today,?\s+)?i(?:'?m| am)\s+(?:going to|gonna)\s+"
                    rf"(?P<v>{_INFINITIVE})\s+(?P<t>.+?)(?:\s+today)?$")
_GERUND = re.compile(rf"^(?P<v>{_VERB})\s+(?P<t>.+)$")
# The route's words (core/assistant_turn.py builds its pattern from these, so the two never disagree).
ROUTE_DOING = (rf"(?:today,? )?i(?:'?m| am) (?:going to be |gonna be )?(?:{_VERB}) .+? today|today,? i(?:'?m| am) "
               rf"(?:going to be |gonna be )?(?:{_VERB}) .+?|(?:today,? )?i(?:'?m| am) (?:going to|gonna) "
               rf"(?:{_INFINITIVE}) .+? today|today,? i(?:'?m| am) (?:going to|gonna) (?:{_INFINITIVE}) .+?")


def doing(words: str) -> Optional[tuple]:
    """Pure logic. His words as (verb, thing) when they say what he's doing: "today I'm building a bench" is ("build",
    "a bench"), "I'm putting up a fence today" ("put up", "a fence"), "I'm going to build a shed today" ("build", "a
    shed"), and a bare "building a bench" (the model's own words for it); None otherwise."""
    said = _norm(words).strip(" ?.!")
    found = _DOING.match(said) or _GERUND.match(said)
    if found:
        return VERBS[found.group("v")], found.group("t").strip()
    found = _GOING.match(said)
    return (found.group("v"), found.group("t").strip()) if found else None


def thing_of(words: str) -> str:
    """Pure logic. The thing an adventure is about, from his words: "today I'm building a bench" is "a bench", "make
    the coop project an adventure" is "the coop"; the words themselves otherwise."""
    said = re.sub(r"^(?:hey mia,?\s+)", "", _norm(words).strip(" ?.!"))
    got = doing(said)
    if got:
        return got[1]
    for pattern in (r"^(?:make|turn)\s+(?P<t>.+?)\s+(?:project\s+)?(?:into\s+)?an\s+adventure$",
                    r"^(?:an?\s+)?adventure\s+(?:for|from|out of)\s+(?P<t>.+)$"):
        found = re.match(pattern, said)
        if found:
            return found.group("t").strip()
    return said


def _core(thing: str) -> set:
    """Pure logic. The words that name a thing (no articles, "project", or words under three letters)."""
    skip = {"the", "and", "for", "project", "build", "building", "with", "new", "our", "my"}
    return {w for w in re.findall(r"[a-z0-9']+", _norm(thing)) if len(w) > 2 and w not in skip}


def _match(thing: str, name: str, both: bool = True) -> bool:
    """Pure logic. Whether a thing said and a record's name are the same: every word he said is in the name (a "coop"
    is the "Chicken coop" project), never a fragment; with `both`, the other way too ("make the shed roof project
    an adventure"). Said in passing ("a bench for the chicken coop"), the name inside his words is never enough."""
    said, named = _core(thing), _core(name)
    singular = lambda ws: {w[:-1] if w.endswith("s") and len(w) > 3 else w for w in ws}  # noqa: E731
    said, named = singular(said), singular(named)
    return bool(said and named) and (said <= named or (both and named <= said))


def projects_named(context, thing: str, both: bool = True) -> list:
    """The open projects (not Complete) the thing names: the one named exactly when there is one, else every match."""
    projects = getattr(context, "projects", None)
    if projects is None or not _core(thing):
        return []
    found = [p for p in projects.all_projects() if p.status != "Complete" and _match(thing, p.name, both)]
    exact = [p for p in found if _norm(p.name) == _norm(_ARTICLE.sub("", thing))]
    return exact or found


def project_named(context, thing: str, both: bool = True):
    """The one open project the thing names, or None (two that both match: None, never a guess)."""
    found = projects_named(context, thing, both)
    return found[0] if len(found) == 1 else None


def event_named(context, thing: str, today: date, both: bool = True):
    """Today's one-off calendar event the thing names, or None."""
    return next((e for e in todays_events(context, today) if _match(thing, e.title, both)), None)


class Unnamed(ValueError):
    """His words name nothing an adventure can be made of (the voice tool lets the turn answer them instead)."""


def todays_events(context, today: date) -> list:
    """Today's calendar events that don't repeat (a repeating one is the loop, never an adventure)."""
    calendar = getattr(context, "calendar", None)
    if calendar is None:
        return []
    return [e for e in calendar.events_for_date(today.isoformat()) if not e.recurrence]


# ------------------------------------------------------------------ the guild and rank


def guild_of(text: str, plan_id: Optional[str] = None, job=None) -> Optional[str]:
    """Pure-ish. The homestead area (its guild) a thing belongs to: a furniture plan's is woodworking; a trade job's is
    its own (JOB_AREAS), else the area its name names (a coop is the flock's, a hoop house the greenhouse's), else its
    trade's (a "garden shed" is a shed: the builders'); else the area the thing's words name; None."""
    from core import self_reliance

    if plan_id:
        return "woodwork"
    if job is not None:  # its own name (its search words are too broad: "garden shed" is a shed's)
        return JOB_AREAS.get(job.id) or self_reliance.area_named(_core_text(job.name)) or TRADE_AREAS.get(job.trade)
    return self_reliance.area_named(_core_text(text))


def _core_text(text: str) -> str:
    """Pure logic. A thing's words in their order with "build", "project" and "a" left out, so "build a coop" is the
    coop's, never the builders', and "water and power" and "the well" stay whole."""
    skip = {"a", "an", "my", "our", "project", "build", "building", "new"}
    return " ".join(w for w in _norm(text).split() if w not in skip)


def rank_in(context, area_id: Optional[str]) -> str:
    """His rank in an area's guild (core/self_reliance.rank_of): an untouched area's first quest is an Apprentice's;
    "" without an area."""
    if not area_id:
        return ""
    from core import self_reliance

    try:
        tier = next(s["tier"] for s in self_reliance.areas(context) if s["id"] == area_id)
    except Exception:  # noqa: BLE001 - a rank that can't be read is an Apprentice's
        log.exception("Adventures: the %s area couldn't be read", area_id)
        tier = 0
    return self_reliance.rank_of(tier) or "Apprentice"


def title_for(context, quest: str, area_id: Optional[str]) -> str:
    """The adventure's name: "Woodworkers' Guild, Apprentice Quest: build the bench", or "Adventure: ..." with no
    guild."""
    from core import self_reliance

    if not area_id:
        return f"Adventure: {quest}"
    guild = self_reliance.GUILDS[area_id]
    guild = re.sub(r"^the ", "", guild)
    guild = guild[:1].upper() + guild[1:]
    return f"{guild}, {rank_in(context, area_id)} Quest: {quest}"


# ------------------------------------------------------------------ the steps


def _plan_steps(plan_id: str) -> list:
    """A furniture plan's steps at its own size, each a tick."""
    from core import wood_plans

    return [(step, "tally", 1, "") for step in wood_plans.worked(plan_id)["steps"]]


def _job_steps(job, rank: str) -> list:
    """A trade job's steps by his rank: an Apprentice's every step, a Journeyman's or Master's one per phase."""
    if rank in ("Journeyman", "Master"):
        return [(f"{phase.name}: {len(phase.steps)} steps", "tally", 1, "") for phase in job.phases]
    return [(f"{phase.name}: {step.do}", "tally", 1, "") for phase in job.phases for step in phase.steps]


def _task_steps(context, project) -> list:
    """A project's open tasks, each ticking itself when it's done (project_task)."""
    tasks = getattr(context, "tasks", None)
    if tasks is None:
        return []
    open_tasks = sorted((t for t in tasks.tasks_for_project(project.project_id) if not t.done),
                        key=lambda t: (t.due_date or "9999", t.title.lower()))
    return [(t.title, "project_task", 1, t.task_id) for t in open_tasks]


def _quest(verb_thing: str, name: str) -> str:
    """Pure logic. The quest's words: what he said he's doing ("build the bench"), else the record's name."""
    return verb_thing or name


def plan(context, *, project_id: str = "", words: str = "", event_id: str = "", today: Optional[date] = None) -> dict:
    """An adventure, worked out: {name, icon, summary, key, project_id, objectives: [(description, metric, target,
    stat)]}. From a project (by id), a calendar event today (by id), or his words (a project, then today's event, then
    a furniture plan, then a trade job they name; "it" is the one in view). ValueError when nothing names it or it has no steps to give, said
    in his words' terms."""
    from core import clock

    today = today or clock.today(context)
    thing = thing_of(words) if words else ""
    project = event = None
    if project_id:
        project = getattr(context, "projects", None) and context.projects.get_project(project_id)
        if not project:
            raise ValueError("I don't see that project.")
    elif event_id:
        event = next((e for e in todays_events(context, today) if e.event_id == event_id), None)
        if event is None:
            raise ValueError("That isn't a one-off event on your calendar today.")
    said = doing(words) if words and not (project_id or event_id) else None
    if project_id or event_id:
        pass
    elif said is None and thing in ("it", "that", "this", "this one", "that one"):  # "make it an adventure": in view
        got = in_view(context, today)
        if got is None:
            raise ValueError("Say what it is: \"today I'm building a bench\", or a project's name.")
        return plan(context, today=today, **got["params"])
    elif thing:
        both = said is None  # "make X an adventure" names it either way; in passing, his words must be the name
        found = projects_named(context, thing, both)
        if len(found) > 1:
            raise ValueError("Which one: " + " or ".join(p.name for p in found[:3]) + "?")
        project = found[0] if found else None
        if project is None:
            event = event_named(context, thing, today, both)
    else:
        raise ValueError("Say what it is: \"today I'm building a bench\", or a project's name.")
    name_of = project.name if project else event.title if event else thing
    building = said is None or said[0] in BUILDS  # a plan's or job's steps only for making something new
    plan_id = plan_named(name_of) if building else None
    job = job_named(name_of) if building and not plan_id else None
    if project is None and event is None and not plan_id and job is None:
        raise Unnamed(f"I don't have the steps for {thing}: start it as a project and give it its tasks, and it can "
                      f"be an adventure.")
    area = guild_of(name_of, plan_id, job) if (project is not None or plan_id or job) else None
    rank = rank_in(context, area) if area else ""
    if project is not None:
        objectives = _task_steps(context, project)
        if not objectives and plan_id:
            objectives = _plan_steps(plan_id)
        if not objectives and job is not None:
            objectives = _job_steps(job, rank)
        if not objectives:
            raise ValueError(f"{project.name} has no open tasks for its steps: add its tasks on the project (\"add a "
                             f"task to {project.name}\"), then make it an adventure.")
        tasks_given = objectives[0][1] == "project_task"
        source = "the project's open tasks, each ticking itself when it's done" if tasks_given else \
            f"the {job.name} walkthrough" if job is not None and not plan_id else "its plan on the Library's shelf"
        key = f"{PREFIX}project:{project.project_id}"
    elif event is not None:
        objectives = _plan_steps(plan_id) if plan_id else _job_steps(job, rank) if job else []
        when = f" at {event.time}" if event.time else ""
        if not objectives:
            objectives = [(f"Get ready for {event.title}", "tally", 1, ""), (f"{event.title}{when}", "tally", 1, ""),
                          ("Tell the story: a line in your journal", "tally", 1, "")]
        key, source = f"{PREFIX}event:{event.event_id}:{today.isoformat()}", "today's calendar"
    elif plan_id:
        objectives = _plan_steps(plan_id)
        key, source = f"{PREFIX}plan:{plan_id}:{today.isoformat()}", "the plan on the Library's shelf, at its own size"
    elif job is not None:
        objectives = _job_steps(job, rank)
        key, source = f"{PREFIX}job:{job.id}:{today.isoformat()}", f"the {job.name} walkthrough" + (
            ", a phase each at your rank" if rank in ("Journeyman", "Master") else ", every step")
    quest = _quest(_verb_thing(words), name_of) if not project_id and not event_id else name_of
    from core import self_reliance

    icon = self_reliance.BY_ID[area].icon if area in self_reliance.BY_ID else "\U0001F5FA️"
    return {"name": title_for(context, quest, area), "icon": icon, "key": key,
            "project_id": project.project_id if project is not None else None, "objectives": objectives,
            "summary": f"An adventure outside the usual week: {name_of}. Its steps come from {source}."}


def _verb_thing(words: str) -> str:
    """Pure logic. "today I'm building a bench" as "build a bench" (what he said he's doing, as a quest); "" when his
    words aren't that shape."""
    got = doing(words)
    return f"{got[0]} {got[1]}" if got else ""


def open_adventure(context, key: str) -> Optional[str]:
    """The open mission already made for this key (a project's, or this event's or plan's today), or None."""
    missions = getattr(context, "missions", None)
    if missions is None:
        return None
    return next((m.name for m in missions.all_missions()
                 if (m.occurrence_key or "") == key and m.status not in DONE), None)


def make(context, **source) -> str:
    """Makes `plan`'s adventure, his own, part of its project when there is one; one open for the same thing is said,
    never a second. ValueError when it can't be made."""
    from core.person_settings import person_id

    missions = getattr(context, "missions", None)
    if missions is None:
        raise ValueError("Missions aren't on this MIA.")
    got = plan(context, **source)
    already = open_adventure(context, got["key"])
    if already:
        raise ValueError(f"\"{already}\" is already in your Missions.")
    mission = missions.add_mission(got["name"], project_id=got["project_id"], icon=got["icon"], summary=got["summary"],
                                   mission_type="ADVENTURE", occurrence_key=got["key"], profile_id=person_id(context))
    for description, metric, target, stat in got["objectives"]:
        missions.add_objective(mission.mission_id, description, metric, target, stat_id=stat)
    n = len(got["objectives"])
    return f"Made the adventure \"{got['name']}\" with {n} objective{'s' if n != 1 else ''}, in Missions."


# ------------------------------------------------------------------ proposed in the morning


def in_view(context, today: Optional[date] = None) -> Optional[dict]:
    """Today's adventure to offer, or None: a project started today or yesterday (not Complete) with no mission yet
    and steps to give, else a one-off event today naming a plan or job ("Build the coop") with none made; {"what",
    "why", "params"}."""
    from core import clock

    today = today or clock.today(context)
    projects = getattr(context, "projects", None)
    missions = getattr(context, "missions", None)
    if missions is None:
        return None
    for project in (projects.all_projects() if projects is not None else []):
        try:
            made = datetime.fromisoformat(project.created_at).date()
        except (TypeError, ValueError):
            continue
        if project.status == "Complete" or not (today - timedelta(days=STARTED_DAYS) <= made <= today):
            continue
        if missions.missions_for_project(project.project_id):
            continue
        try:
            plan(context, project_id=project.project_id, today=today)
        except ValueError:
            continue  # nothing to give it yet
        return {"what": project.name, "why": "a project you just started",
                "params": {"project_id": project.project_id}}
    for event in todays_events(context, today):
        if any((m.occurrence_key or "").startswith(f"{PREFIX}event:{event.event_id}:") for m in missions.all_missions()):
            continue
        if named(event.title) is None:  # only an event that names something to build ("Build the coop"), never
            continue                    # "Dentist" or "Fence permit hearing"
        return {"what": event.title, "why": "on your calendar today", "params": {"event_id": event.event_id}}
    return None


def morning_line(context, today: Optional[date] = None) -> str:
    """The morning quest log's offer: "An adventure in view: the chicken coop (a project you just started). Say "make
    the chicken coop an adventure"."; "" with none."""
    try:
        got = in_view(context, today)
    except Exception:  # noqa: BLE001 - never stops the briefing
        log.exception("Adventures: today's couldn't be worked out")
        return ""
    if not got:
        return ""
    return f"An adventure in view: {got['what']} ({got['why']}). Say \"make {got['what']} an adventure\"."


# ------------------------------------------------------------------ the action


def _source(params) -> dict:
    """The action's params as `plan`'s source: a project, an event or his words."""
    params = params or {}
    return {"project_id": str(params.get("project_id") or ""), "event_id": str(params.get("event_id") or ""),
            "words": str(params.get("words") or "")}


def _describe(context, params) -> str:
    """The approval sentence for `mission.adventure`: its name and steps; ActionError when it can't be made."""
    from core.actions import ActionError

    if getattr(context, "missions", None) is None:
        raise ActionError("Missions aren't on this MIA.")
    try:
        got = plan(context, **_source(params))
    except ValueError as problem:
        raise ActionError(str(problem)) from None
    already = open_adventure(context, got["key"])
    if already:
        raise ActionError(f"\"{already}\" is already in your Missions.")
    steps = [d for d, _, _, _ in got["objectives"]]
    shown = "; ".join(steps[:4]) + (f"; and {len(steps) - 4} more" if len(steps) > 4 else "")
    return f"Make the adventure \"{got['name']}\": {shown}"


def _do(context, params) -> str:
    """Does `mission.adventure` (the contract keeps its undo); ActionError when it can't be made."""
    from core.actions import ActionError

    try:
        return make(context, **_source(params))
    except ValueError as problem:
        raise ActionError(str(problem)) from None


def _register() -> None:
    """Puts `mission.adventure` on the action contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES["mission.adventure"] = ActionType(
        "mission.adventure", "Make It An Adventure",
        {"project_id": "a project's id", "event_id": "a calendar event's id (today's)",
         "words": "what he said: \"today I'm building a bench\""}, _describe, _do)


_register()
