"""
tests.test_self_reliance
==========================

The self-reliance map (core/self_reliance): nine areas, each at a tier from its courses, structures and record
(nothing done is Untouched, anything real at least Seed, everything Abundant); structures built, being built or to
come from the Workshop's projects; what to work on next worked out in code (an untouched area whose need is untouched
waits and raises what it needs, one begun never waits, the least developed first, raised in season and flipped south
of the equator); the words for it; the page's shape against its example; and his words reaching it, never a bare
"what should I work on next?". The Fable review's: the work alone reaches Producing, a Planning or On Hold project is
planned (a bookshelf or a workbench builds nothing), her advice finishes a course before starting more, and the
holiday markets stay December's south of the equator. An area's next tier made a mission (its record's next mark
counted from the records, the course's open checks, the next structure), named by area, never the house build's;
its course checks and structure tick themselves when the check passes or the project is Complete. Each area a guild
whose rank follows its tier and whose next rank is a trial; titles from real feats; the class from what he does
(by each group's best tier, never by how many areas it has). One open mission an area, whatever its tier; a passed
check says a mission it finishes is ready to claim; his words name the most particular area, never "as well".
This month across the areas (in season, not waiting) with his records' items, made one mission on his press.
"""

import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

from core import paths, self_reliance as sr

WINTER, SPRING = date(2026, 12, 2), date(2027, 4, 10)


def _projects(*rows):
    """A Workshop with these (name, status) projects."""
    return SimpleNamespace(all_projects=lambda: [SimpleNamespace(name=n, status=s) for n, s in rows])


@pytest.fixture
def home(tmp_path, monkeypatch):
    """A homestead with nothing in it yet: the paths book, no projects, no records, no town."""
    from core import weather

    monkeypatch.setattr(weather, "place", lambda context: None)
    context = SimpleNamespace()
    context.paths = paths.PathBook(context, data_dir=tmp_path)
    context.projects = _projects()
    return context


def test_nothing_done_is_untouched_and_the_first_steps_are_offered(home):
    states = sr.areas(home)
    assert [a["id"] for a in states] == [a.id for a in sr.AREAS] and all(a["tier"] == 0 for a in states)
    steps = sr.next_steps(home, WINTER)
    assert [s["area"] for s in steps] == ["woodwork", "grow", "build"]  # in season, then what opens the most
    every = [s["area"] for s in sr.next_steps(home, WINTER, 9)]
    assert every == ["woodwork", "grow", "build", "wild"]  # the rest wait on what they need
    assert steps[0]["action"] == {"kind": "path.start", "params": {"path": "woodworking"}}
    assert sr.say(home, WINTER).startswith("Nothing on your homestead map yet")


def test_an_area_waiting_on_another_raises_it_and_one_begun_never_waits(home):
    build = next(s for s in sr.next_steps(home, SPRING, 9) if s["area"] == "build")
    assert "it opens Animals and Water and power" in build["why"]
    home.projects = _projects(("Build the chicken coop", "Complete"))
    animals = sr.area_state(home, sr.BY_ID["animals"])
    assert animals["tier"] == 1 and animals["structures"][0]["state"] == "built"
    assert "animals" in [s["area"] for s in sr.next_steps(home, SPRING, 9)]  # a coop built: chickens never wait


def test_the_tier_comes_from_courses_structures_and_the_record(home, monkeypatch):
    from core import life_milestones

    garden = paths.program_of(home, "gardening")
    home.paths.start(garden, "feed us")
    started = sr.area_state(home, sr.BY_ID["grow"])
    assert started["tier"] == 1 and started["courses"][0]["started"] and started["courses"][0]["open"]
    for stage in garden.stages:
        for check in stage.checks:
            home.paths.attempt(garden, check.id, True, how="said")
    home.projects = _projects(("Raised beds", "Complete"), ("Plant the orchard", "Complete"))
    monkeypatch.setattr(life_milestones, "produce_pounds", lambda context, since="": 1200.0)
    full = sr.area_state(home, sr.BY_ID["grow"])
    assert full["tier"] == 5 and full["tier_name"] == "Abundant" and full["record"]["next"] is None
    assert full["structures"] == [
        {"id": "built_raised_beds", "name": "the raised beds", "verb": "Build", "icon": "🪴", "state": "built"},
        {"id": "built_orchard", "name": "the orchard", "verb": "Plant", "icon": "🍎", "state": "built"}]


def test_structures_are_built_being_built_or_to_come(home):
    home.projects = _projects(("Greenhouse", "Active"), ("Build a shed", "Complete"), ("Paint the barn", "Active"))
    states = sr.structure_states(home)
    assert states["built_greenhouse"] == "building" and states["built_shed"] == "built" and states["built_barn"] == ""
    step = sr._step(sr.BY_ID["greenhouse"], {**sr.area_state(home, sr.BY_ID["greenhouse"]),
                                             "courses": []})
    assert step["title"] == "Finish the greenhouse"


def test_the_seasons_follow_the_month_and_turn_round_south_of_the_equator():
    greenhouse = sr.BY_ID["greenhouse"]
    assert sr.in_season(greenhouse, 12) and not sr.in_season(greenhouse, 6)
    assert sr.in_season(greenhouse, 6, southern=True) and not sr.in_season(greenhouse, 12, southern=True)
    assert sr.in_season(sr.BY_ID["power"], 5) and not sr.in_season(sr.BY_ID["power"], 1)  # installs: the warm months


def test_the_words_say_each_area_and_whats_next(home):
    home.projects = _projects(("Build the chicken coop", "Complete"))
    said = sr.say(home, WINTER)
    assert said.startswith("Your homestead: 1 of 45 across nine areas. Animals Seed (Apprentice of the Keepers of the "
                           "Flock). Your class: Homesteader. Built: the chicken coop. Next: ")
    assert sr.say_next(home, WINTER).startswith("Here's what I'd work on next: 1. ")


def test_the_page_has_the_shape_of_its_example(home):
    page = sr.screen(home, WINTER)
    example = json.loads(Path("docs/schema/growth.example.json").read_text(encoding="utf-8"))
    assert set(page) == set(example) == {"areas", "level", "land", "next", "timeline", "titles", "class", "month",
                                         "production", "food_plan", "rotation"}
    assert set(page["areas"][0]) == set(example["areas"][0])
    assert len(page["land"]) == 14 and page["level"] == {"sum": 0, "most": 45, "share": 0.0}


def test_his_words_reach_it_and_a_bare_whats_next_does_not():
    from core import assistant_turn

    tools = {name: p for name, p, _ in assistant_turn._OWN_TOOLS}
    for words in ("how self-sufficient am I?", "how self sufficient am i", "show me my homestead progress",
                  "show my homestead progress", "how self-sufficient are we",
                  "how far along am I on the homestead"):
        assert tools["my_homestead"].search(words), words
    for words in ("what should I work on next on the homestead?", "what's next for my homestead",
                  "what is next for my homestead", "how can I become more self-sufficient?",
                  "how can I be more self-sufficient", "what homestead skill should I learn next"):
        assert tools["homestead_next"].search(words), words
    for words in ("what should I work on next?", "how's the homestead?", "what's next", "how self-sufficient is a cow",
                  "what skill should I learn next"):
        assert not any(p.search(words) for p in (tools["my_homestead"], tools["homestead_next"])), words


def test_the_work_alone_reaches_producing_and_the_course_makes_it_abundant(home, monkeypatch):
    from core import life_milestones

    home.projects = _projects(("Build the chicken coop", "Complete"), ("Pole barn", "Complete"), ("Fence", "Complete"))
    monkeypatch.setattr(life_milestones, "eggs_collected", lambda context, since="": 5000.0)
    animals = sr.area_state(home, sr.BY_ID["animals"])
    assert animals["tier_name"] == "Producing"


def test_a_planned_or_held_project_is_planned_and_an_active_one_building(home):
    home.projects = _projects(("Greenhouse", "Planning"), ("Build the chicken coop", "On Hold"),
                              ("Build a shed", "Active"), ("Build a well-made bookshelf", "Complete"),
                              ("Build workbench for the workshop", "Complete"))
    states = sr.structure_states(home)
    assert states["built_greenhouse"] == "planned" and states["built_chicken_coop"] == "planned"
    assert states["built_shed"] == "building"
    assert states["built_well_pump"] == "" and states["built_workshop"] == ""  # a bookshelf, a workbench
    step = sr._step(sr.BY_ID["greenhouse"], {**sr.area_state(home, sr.BY_ID["greenhouse"]), "courses": []})
    assert step["title"] == "Build the greenhouse (it's planned in the Workshop)"


def test_following_her_advice_finishes_courses_rather_than_starting_course_after_course(home):
    first = sr.next_steps(home, WINTER)[0]
    assert first["kind"] == "course"
    home.paths.start(paths.program_of(home, first["course"]))
    then = sr.next_steps(home, WINTER)[0]
    assert then["kind"] == "check" and then["course"] == first["course"] and "you're on it" in then["why"]
    for course in ("gardening", "carpentry"):
        home.paths.start(paths.program_of(home, course))
    assert len(home.paths.started()) == sr.MOST_OPEN
    assert all(s["kind"] != "course" for s in sr.next_steps(home, WINTER, 9))  # three on the go: no fourth offered


def test_south_of_the_equator_the_weather_turns_round_and_the_markets_stay_put(home, monkeypatch):
    from core import weather

    monkeypatch.setattr(weather, "place", lambda context: {"name": "", "lat": -33.9, "lon": 151.2})
    assert sr._southern(home)
    assert sr.in_season(sr.BY_ID["sell"], 12, southern=True) and not sr.in_season(sr.BY_ID["sell"], 6, southern=True)
    assert sr.in_season(sr.BY_ID["greenhouse"], 6, southern=True)


def test_an_areas_next_tier_becomes_a_mission_that_counts_itself_from_the_records(tmp_path, monkeypatch):
    from core import actions, life_milestones
    from tests.engine_world import build_world

    world = build_world(tmp_path, monkeypatch)
    world.paths = paths.PathBook(world, data_dir=tmp_path / "paths")
    world.projects = _projects(("Build the chicken coop", "Complete"))
    monkeypatch.setattr(life_milestones, "eggs_collected", lambda context, since="": 150.0)
    plan = sr.mission_plan(world, "animals")
    assert plan["name"] == "Animals: toward Sprout"
    assert plan["objectives"] == [("450 more eggs collected (to 600)", "records", 450, "eggs_collected"),
                                  ("Backyard chickens: Build or ready a coop and run to these sizes, hardware cloth "
                                   "on every opening", "course_check", 1, "chickens:coop_ready"),
                                  ("Backyard chickens: Walk the coop at dusk and check every opening and latch; tell "
                                   "MIA what you fixed", "course_check", 1, "chickens:predator_check"),
                                  ("Build the barn (its Workshop project marked Complete)", "structure_built", 1,
                                   "built_barn")]
    kind = actions.ACTION_TYPES["homestead.mission"]
    assert kind.describe(world, {"area": "animals"}).startswith('Make the mission "Animals: toward Sprout": 450 more')
    assert kind.execute(world, {"area": "animals"}) == 'Made the mission "Animals: toward Sprout" with 4 objectives, in Missions.'
    made = next(m for m in world.missions.all_missions() if m.name == "Animals: toward Sprout")
    assert made.objectives[0].stat_id == "eggs_collected" and made.objectives[0].metric_type == "records"
    with pytest.raises(actions.ActionError):
        kind.describe(world, {"area": "animals"})  # already in Missions
    with pytest.raises(actions.ActionError):
        kind.describe(world, {"area": "rockets"})


def test_a_course_on_the_go_puts_its_open_checks_in_the_mission(home):
    home.paths.start(paths.program_of(home, "greenhouse"))
    plan = sr.mission_plan(home, "greenhouse")
    assert [d for d, _, _, _ in plan["objectives"]][:2] == [
        "Greenhouse growing: Read the max/min thermometer for a week and tell MIA the highs and lows",
        "Greenhouse growing: Set your venting routine (when you open and close) and tell MIA what it is"]


def test_he_names_the_area_and_the_house_build_stays_its_own():
    from core import assistant_turn

    route = next(p for name, p, _ in assistant_turn._OWN_TOOLS if name == "homestead_mission")
    for words, area in (("make the animals a mission", "animals"), ("make my greenhouse a mission", "greenhouse"),
                        ("give me a mission for preserving", "preserve"), ("make woodworking a mission", "woodwork")):
        assert route.search(words) and sr.area_named(words) == area, words
    for words in ("make the house build a mission", "make it a mission", "make the shed a mission"):
        assert not route.search(words), words


def test_the_missions_course_checks_and_structure_tick_themselves(tmp_path, monkeypatch):
    from tests.engine_world import build_world

    world = build_world(tmp_path, monkeypatch)
    world.paths = paths.PathBook(world, data_dir=tmp_path / "paths")
    world.projects = _projects()
    greenhouse = paths.program_of(world, "greenhouse")
    world.paths.start(greenhouse)
    sr.make_mission(world, "greenhouse")
    mission = next(m for m in world.missions.all_missions() if m.name.startswith("Greenhouse: toward"))
    kinds = [o.metric_type for o in mission.objectives]
    assert kinds == ["course_check", "course_check", "structure_built"]
    assert world.missions.objective_progress(mission.mission_id, 0) == 0.0
    world.paths.attempt(greenhouse, "week_logged", True, how="said")
    assert world.missions.objective_progress(mission.mission_id, 0) == 1.0  # the check passed: it ticked itself
    world.projects = _projects(("Greenhouse", "Complete"))
    assert world.missions.objective_progress(mission.mission_id, 2) == 1.0  # built: done
    with pytest.raises(ValueError):
        world.missions.add_objective(mission.mission_id, "x", "course_check", 1, stat_id="no-colon")
    with pytest.raises(ValueError):
        world.missions.add_objective(mission.mission_id, "x", "structure_built", 1, stat_id="built_rocket")


def test_each_area_is_a_guild_whose_rank_follows_its_tier_and_whose_next_rank_is_a_trial(home):
    assert [sr.rank_of(t) for t in range(6)] == ["", "Apprentice", "Apprentice", "Journeyman", "Journeyman", "Master"]
    assert [sr.trial_for(t) for t in range(6)] == ["Apprentice", "", "Journeyman", "", "Master", ""]
    state = sr.area_state(home, sr.BY_ID["woodwork"])
    assert state["guild"] == "the Woodworkers' Guild" and state["rank"] == "" and state["trial"] == "Apprentice"
    assert sr.mission_plan(home, "woodwork")["name"] == "Woodworking: Apprentice trial"


def test_titles_are_earned_from_real_feats_and_the_class_emerges_from_what_he_does():
    def states(**tiers):
        return [{"id": a.id, "tier": tiers.get(a.id, 0), "structures": []} for a in sr.AREAS]

    assert sr.life_class(states()) == "" and not any(t["earned"] for t in sr.titles(states()))
    food = states(grow=3, animals=3, preserve=3)
    earned = [t["name"] for t in sr.titles(food) if t["earned"]]
    assert earned == ["Provider", "Keeper of the Larder"] and sr.life_class(food) == "Homesteader"
    assert sr.life_class(states(grow=2, woodwork=2)) == "Maker and Homesteader"  # close: both, the higher mean first
    assert sr.life_class(states(wild=5, grow=2, greenhouse=1, animals=1, preserve=1)) == "Wildcrafter"  # never by count
    assert sr.life_class(states(wild=4, grow=1)) == "Wildcrafter"
    every = states(**{a.id: 5 for a in sr.AREAS})
    assert all(t["earned"] for t in sr.titles(every) if t["name"] != "Builder of the Homestead")


def test_an_area_has_one_open_mission_whatever_its_tier(tmp_path, monkeypatch):
    from core import actions
    from tests.engine_world import build_world

    world = build_world(tmp_path, monkeypatch)
    world.paths = paths.PathBook(world, data_dir=tmp_path / "paths")
    world.projects = _projects()
    sr.make_mission(world, "woodwork")  # "Woodworking: Apprentice trial"
    world.paths.start(paths.program_of(world, "woodworking"))  # now Seed: a new name would be "toward Sprout"
    with pytest.raises(ValueError, match="Woodworking: Apprentice trial.* still open"):
        sr.make_mission(world, "woodwork")
    with pytest.raises(actions.ActionError):
        actions.ACTION_TYPES["homestead.mission"].describe(world, {"area": "woodwork"})


def test_a_mission_finished_by_a_passed_check_is_said_ready_to_claim(tmp_path, monkeypatch):
    from tests.engine_world import build_world

    world = build_world(tmp_path, monkeypatch)
    world.paths = paths.PathBook(world, data_dir=tmp_path / "paths")
    world.projects = _projects(("Raised beds", "Complete"), ("Plant the orchard", "Complete"))
    garden = paths.program_of(world, "gardening")
    world.paths.start(garden)
    sr.make_mission(world, "grow")
    mission = next(m for m in world.missions.all_missions() if m.name.startswith("Grow food: "))
    assert [o.metric_type for o in mission.objectives] == ["records", "course_check", "course_check"]
    mission.objectives = mission.objectives[1:]  # its checks only
    for check in garden.stages[0].checks:
        world.paths.attempt(garden, check.id, True, how="said")
    assert world.missions.get_mission(mission.mission_id).ready_said  # the pass published activity.logged


def test_his_words_name_the_most_particular_area_never_as_well():
    for words, area in (("make crafts a mission as well", "sell"), ("my business as well", "sell"),
                        ("make the wild skills a mission as well", "wild"), ("make candles", "sell"),
                        ("hunting", "wild"), ("wood working", "woodwork"), ("the well pump", "power"),
                        ("electricity", "power"), ("growing", "grow")):
        assert sr.area_named(words) == area, words
    assert sr.area_named("as well") is None


def test_this_month_across_the_areas_and_its_mission(tmp_path, monkeypatch):
    from core import actions, homestead_year
    from tests.engine_world import build_world

    world = build_world(tmp_path, monkeypatch)
    world.paths = paths.PathBook(world, data_dir=tmp_path / "paths")
    world.projects = _projects()
    monkeypatch.setattr(homestead_year, "month_items", lambda context, today, asked: (
        [(WINTER, "Change the furnace filter")], ["order seeds and plan the garden before spring's rush"]))
    got = sr.month(world, WINTER)
    assert got["label"] == "December on the homestead" and got["mission"] == ""
    assert [r["area"] for r in got["areas"]] == ["woodwork"]  # in season and not waiting (a greenhouse waits on a garden)
    assert "animals" not in [r["area"] for r in got["areas"]]  # chicks are spring's, and it waits on building
    assert got["records"] == ["Change the furnace filter"]
    world.paths.start(paths.program_of(world, "woodworking"))
    said = sr.make_month_mission(world, WINTER)
    assert said.startswith('Made the mission "December on the homestead" with ')
    mission = next(m for m in world.missions.all_missions() if m.name == "December on the homestead")
    assert "course_check" in [o.metric_type for o in mission.objectives]  # the woodworking course's check ticks itself
    assert sr.month(world, WINTER)["mission"] == "December on the homestead"
    with pytest.raises(ValueError):
        sr.make_month_mission(world, WINTER)


def test_make_this_month_a_mission_is_his_words_and_what_should_i_do_this_month_is_not():
    from core import assistant_turn

    route = next(p for name, p, _ in assistant_turn._OWN_TOOLS if name == "homestead_month")
    assert route.search("make this month a mission") and route.search("turn this month into a mission")
    assert not route.search("what should I be doing on the homestead this month?")


def test_his_words_make_the_month_a_mission_and_one_month_mission_at_a_time(tmp_path, monkeypatch):
    from core import homestead_year
    from core.assistant_achievement_actions import _homestead_month
    from tests.engine_world import build_world

    world = build_world(tmp_path, monkeypatch)
    world.paths = paths.PathBook(world, data_dir=tmp_path / "paths")
    world.projects = _projects()
    from core.actions import ActionCenter

    world.actions = ActionCenter()
    monkeypatch.setattr(homestead_year, "month_items", lambda context, today, asked: ([], ["order seeds"]))
    said = _homestead_month(world, {"question": "make this month a mission"})
    assert "It's waiting for your yes" in said  # his words set it going, never "say make this month a mission"
    world.missions.add_mission("November on the homestead")  # one left open from last month
    assert sr.month(world, WINTER)["mission"] == "November on the homestead"
    with pytest.raises(ValueError):
        sr.make_month_mission(world, WINTER)
    assert '"November on the homestead" is in your Missions.' in _homestead_month(world, {"make": True})


def test_the_month_offers_no_more_course_starts_than_can_be_on_the_go(home):
    for course in ("gardening", "carpentry", "bushcraft"):
        home.paths.start(paths.program_of(home, course))
    rows = sr.month(home, date(2027, 6, 10))["areas"]
    assert all(r["kind"] != "course" for r in rows)
