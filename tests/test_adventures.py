"""
tests.test_adventures
=======================

Adventures (core/adventures.py; docs/MISSION_SYSTEM.md section 1): a project started, a one-off event today or his
words ("today I'm building a bench") made a mission named for its guild and his rank, its objectives the real steps;
a project's tasks ticking themselves (the project_task measure), one open per thing, offered in the morning.
"""

from __future__ import annotations

from datetime import date, datetime

import pytest

from core import adventures
from tests.engine_world import build_world

TODAY = date(2026, 11, 30)


@pytest.fixture
def world(tmp_path, monkeypatch):
    """The engine's test world with its rank read as untouched everywhere, the clock on TODAY and the action
    contract."""
    from core import clock, self_reliance
    from core.actions import ActionCenter

    context = build_world(tmp_path, monkeypatch)
    monkeypatch.setattr(self_reliance, "areas", lambda c: [{"id": a.id, "tier": 0} for a in self_reliance.AREAS])
    monkeypatch.setattr(clock, "today", lambda c=None: TODAY)
    context.actions = ActionCenter()
    return context


def test_his_words_name_what_hes_doing_from_a_fixed_list_of_verbs():
    assert adventures.doing("today I'm building a bench") == ("build", "a bench")
    assert adventures.doing("I'm putting up a fence today.") == ("put up", "a fence")
    assert adventures.doing("Today, I am making a spice rack") == ("make", "a spice rack")
    assert adventures.doing("I'm going to the store") is None  # no verb of making: never an adventure
    assert adventures.thing_of("make the chicken coop an adventure") == "the chicken coop"


def test_a_furniture_plan_is_named_by_its_own_longest_name_and_a_job_by_whole_words():
    assert adventures.plan_named("a toy box") == "toy-box"  # never the planter box
    assert adventures.plan_named("two benches") == "entry-bench"
    assert adventures.plan_named("a box of screws") is None
    assert adventures.job_named("the chicken coop").id == "chicken_coop"
    assert adventures.job_named("painting a picture") is None  # "paint" is a whole word, never a fragment


def test_today_im_building_a_bench_is_the_woodworkers_apprentice_quest_with_the_plans_steps(world):
    said = adventures.make(world, words="today I'm building a bench")
    mission = world.missions.all_missions()[-1]
    assert mission.name == "Woodworkers' Guild, Apprentice Quest: build a bench" and mission.name in said
    from core import wood_plans

    assert [o.description for o in mission.objectives] == wood_plans.worked("entry-bench")["steps"]
    assert mission.mission_type == "ADVENTURE" and mission.occurrence_key == "adventure:plan:entry-bench:2026-11-30"
    with pytest.raises(ValueError, match="already in your Missions"):  # one at a time
        adventures.make(world, words="I'm building a bench today")


def test_a_projects_open_tasks_are_its_steps_and_tick_themselves_when_done(world):
    project = world.projects.add_project("Chicken coop", status="Active")
    first = world.tasks.add_task(project.project_id, "Pour the piers")
    world.tasks.add_task(project.project_id, "Frame the floor")
    done = world.tasks.add_task(project.project_id, "Buy hardware cloth")
    world.tasks.toggle_done(done.task_id)
    adventures.make(world, words="make the coop an adventure")
    mission = world.missions.all_missions()[-1]
    assert mission.name.startswith("Keepers of the Flock, Apprentice Quest:")  # a coop is the flock's
    assert mission.project_id == project.project_id
    assert [o.description for o in mission.objectives] == ["Frame the floor", "Pour the piers"]  # only the open
    index = [o.stat_id for o in mission.objectives].index(first.task_id)
    assert not world.missions.is_objective_complete(mission.mission_id, index)
    world.tasks.toggle_done(first.task_id)
    assert world.missions.is_objective_complete(mission.mission_id, index)
    world.tasks.delete_task(mission.objectives[1 - index].stat_id)  # taken off the project: no longer in the way
    assert world.missions.is_objective_complete(mission.mission_id, 1 - index)


def test_a_project_with_no_tasks_takes_its_plan_or_says_to_add_tasks(world):
    shed = world.projects.add_project("Garden shed")
    got = adventures.plan(world, project_id=shed.project_id)
    assert got["name"].startswith("Builders' Guild, Apprentice Quest:") and len(got["objectives"]) == 12  # every step
    bare = world.projects.add_project("Fix the mailbox")
    with pytest.raises(ValueError, match="add its tasks"):
        adventures.plan(world, project_id=bare.project_id)


def test_a_journeyman_gets_a_trade_job_one_phase_at_a_time(world, monkeypatch):
    from core import self_reliance

    monkeypatch.setattr(self_reliance, "areas", lambda c: [{"id": a.id, "tier": 3} for a in self_reliance.AREAS])
    got = adventures.plan(world, words="I'm building a shed today")
    assert got["name"] == "Builders' Guild, Journeyman Quest: build a shed" and len(got["objectives"]) == 4


def test_a_one_off_event_today_is_an_adventure_and_a_repeating_one_never_is(world):
    world.calendar.add_event("Weekly market", "2026-11-23", recurrence="weekly")
    fair = world.calendar.add_event("County craft fair", "2026-11-30", time="09:00")
    assert [e.title for e in adventures.todays_events(world, TODAY)] == ["County craft fair"]
    got = adventures.plan(world, event_id=fair.event_id)
    assert [d for d, _, _, _ in got["objectives"]] == ["Get ready for County craft fair",
                                                          "County craft fair at 09:00",
                                                          "Tell the story: a line in your journal"]
    assert got["name"] == "Adventure: County craft fair"  # no plan or job named: no guild guessed from its title


def test_nothing_known_is_said_never_a_made_up_quest(world):
    with pytest.raises(ValueError, match="I don't have the steps"):
        adventures.plan(world, words="today I'm building a time machine")


def test_the_morning_offers_a_project_just_started_then_todays_event_and_it_means_that_one(world):
    assert adventures.morning_line(world, TODAY) == ""
    world.calendar.add_event("Build the chicken coop", "2026-11-30")
    assert "Build the chicken coop (on your calendar today)" in adventures.morning_line(world, TODAY)
    project = world.projects.add_project("Spice rack", status="Active")
    world.projects.update_project(project.project_id, status="Active")
    project.created_at = f"{TODAY.isoformat()}T08:00:00"  # started on the test's day, whatever the real one is
    line = adventures.morning_line(world, TODAY)
    assert line.startswith("An adventure in view: Spice rack (a project you just started)")
    said = adventures.make(world, words="make it an adventure")  # "it": the one in view
    assert "Woodworkers' Guild, Apprentice Quest: Spice rack" in said
    assert "Build the chicken coop" in adventures.morning_line(world, TODAY)  # the project has its mission now


def test_the_morning_briefing_carries_the_offer(world):
    from core import morning_briefing

    world.calendar.add_event("Build the chicken coop", "2026-11-30")
    said = morning_briefing.briefing(world, datetime(2026, 11, 30, 7))
    assert "An adventure in view: Build the chicken coop" in said


def test_the_action_says_its_steps_and_the_voice_tool_makes_it(world):
    from core.assistant_game_actions import _make_adventure

    card = world.actions.propose(world, "mission.adventure", {"words": "today I'm making a spice rack"})
    assert card.summary.startswith("Make the adventure \"Woodworkers' Guild, Apprentice Quest: make a spice rack\"")
    assert "No adventure in view today" in _make_adventure(world, {"question": "any adventures today?"})
    said = _make_adventure(world, {"question": "today I'm building a bench"})
    assert "Woodworkers' Guild, Apprentice Quest: build a bench" in said


def test_the_routes_take_his_words_with_today_and_never_a_passing_remark():
    from core import assistant_turn

    route = next(p for name, p, _ in assistant_turn._OWN_TOOLS if name == "make_adventure")
    for words in ("today I'm building a bench", "I'm putting up a fence today", "make the chicken coop an adventure",
                  "any adventures today?"):
        assert route.search(words), words
    for words in ("I'm building a bench", "make this month a mission", "I'm working on it"):
        assert not route.search(words), words


def test_the_project_page_offers_it_until_one_is_open(world):
    from core.web_projects import _adventure

    project = world.projects.add_project("Entry bench")
    assert _adventure(world, project) == {"can": True, "open": ""}
    adventures.make(world, project_id=project.project_id)
    got = _adventure(world, project)
    assert not got["can"] and got["open"].endswith("Quest: Entry bench")


def test_a_project_task_objective_names_a_real_task(world):
    mission = world.missions.add_mission("Something")
    with pytest.raises(ValueError, match="names a task"):
        world.missions.add_objective(mission.mission_id, "A step", "project_task", 1, stat_id="nope")


def test_said_in_passing_an_ordinary_sentence_names_nothing_and_the_turn_answers_it(world):
    from core.assistant_game_actions import _make_adventure

    world.calendar.add_event("Dentist", "2026-11-30", time="09:00")
    for words in ("I'm making dinner today", "I'm starting my new job today", "I'm working on my taxes today",
                  "I'm working on it today", "today I'm fixing that", "I'm making a bar stool today",
                  "I'm setting up the new paint sprayer today", "I'm fixing the windows on the truck today",
                  "I'm fixing the deck today", "I'm building a bench grinder stand today"):
        assert _make_adventure(world, {"question": words}) is None, words
    assert not world.missions.all_missions()


def test_his_words_must_be_a_projects_name_never_a_name_inside_them(world):
    coop = world.projects.add_project("Chicken coop")
    world.tasks.add_task(coop.project_id, "Pour the piers")
    got = adventures.plan(world, words="today I'm building a bench for the chicken coop")
    assert got["project_id"] is None  # a bench for the coop is never the coop's quest
    with pytest.raises(adventures.Unnamed):
        adventures.plan(world, words="I'm fixing the fence by the chicken coop today")


def test_two_projects_that_match_are_asked_about_never_guessed(world):
    for name in ("Shed roof", "Garden shed"):
        project = world.projects.add_project(name)
        world.tasks.add_task(project.project_id, "A step")
    with pytest.raises(ValueError, match="Which one: Shed roof or Garden shed"):
        adventures.plan(world, words="make the shed an adventure")


def test_the_longest_name_wins_across_plans_and_jobs_and_going_to_build_is_heard(world):
    assert adventures.plan(world, words="I'm building a work bench today")["key"].startswith("adventure:job:workbench")
    assert adventures.doing("I'm going to build a shed today") == ("build", "a shed")
    from core import assistant_turn

    route = next(p for name, p, _ in assistant_turn._OWN_TOOLS if name == "make_adventure")
    assert route.search("I'm going to build a shed today") and route.search("I'm planting garlic today")


def test_deleting_every_task_never_earns_the_mission_and_a_task_done_says_it_ready(world):
    from core import mission_trophies

    coop = world.projects.add_project("Chicken coop")
    one = world.tasks.add_task(coop.project_id, "Pour the piers")
    two = world.tasks.add_task(coop.project_id, "Frame the floor")
    adventures.make(world, project_id=coop.project_id)
    mission = world.missions.all_missions()[-1]
    world.tasks.delete_task(one.task_id)
    assert world.missions.group_objective_progress(mission.mission_id)[0] == 0  # nothing really done
    said = []
    world.missions._notify_all_objectives_completed = lambda m: said.append(m.name)
    world.events.subscribe("task.completed", lambda **kw: None)
    world.tasks.toggle_done(two.task_id)
    assert world.missions.group_objective_progress(mission.mission_id) == (2, 2)
    assert mission_trophies.ready_to_claim(world) == [] and said == [mission.name]  # said on the tick, once


def test_the_morning_offers_only_an_event_that_names_something_to_build(world):
    world.calendar.add_event("Fence permit hearing", "2026-11-30")
    assert adventures.in_view(world, TODAY) is None
    world.calendar.add_event("Build the chicken coop", "2026-11-30")
    assert adventures.in_view(world, TODAY)["what"] == "Build the chicken coop"
    with pytest.raises(ValueError, match="one-off event on your calendar today"):
        other = world.calendar.add_event("Build the shed", "2026-12-05")
        adventures.plan(world, event_id=other.event_id)


def test_an_offer_alone_never_makes_a_silent_morning_speak(world):
    from core import morning_briefing

    project = world.projects.add_project("Spice rack", status="Active")
    project.created_at = f"{TODAY.isoformat()}T08:00:00"  # started on the test's day, whatever the real one is
    assert adventures.in_view(world, TODAY) is not None
    assert morning_briefing.briefing(world, datetime(2026, 11, 30, 7)) == ""

