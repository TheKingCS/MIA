"""
tests.test_mission_trophies
=============================

A mission's rewards beyond XP and its objectives counted from records (core/mission_trophies.py, the game layer's
step 2): a structure, song or skill earned once on completion and kept in the history, a recipe unlocked, and "put
up 20 jars" counted from the jars logged after it was set, said ready to claim once, never completed for him.
And a mission found when the model says "my canning mission".
And completing a mission that rewards a song offers it to the songbook, and a records objective names the
achievement its chain leads to, on the page and when he asks for his missions by voice. And the character sheet
shows his class, earned titles and guild ranks.
"""

import pytest

from core import canning_shelf, life_events, mission_trophies, progress_history
from core.actions import ACTION_TYPES, ActionError
from core.rewards_manager import RewardsManager
from tests.engine_world import build_world


def _world(tmp_path, monkeypatch):
    """The engine's small household with rewards (the stats an objective counts) and unlocks kept in the history."""
    world = build_world(tmp_path, monkeypatch)
    world.rewards = RewardsManager(world)
    progress_history.subscribe(world)
    return world


def _trophies(world):
    """The trophy_earned events in the signed-in person's history, as (summary, kind)."""
    return [(e.summary, e.payload.get("kind")) for e in life_events.events_for(world, types=("trophy_earned",))]


def test_a_missions_trophies_are_earned_once_when_it_completes(tmp_path, monkeypatch):
    """A structure and a song on a mission are earned when it's completed, in the person's own history, and setting
    it back to active and completing it again earns nothing twice."""
    world = _world(tmp_path, monkeypatch)
    mission = world.missions.add_mission("Raise the coop", profile_id=world.me.profile_id)
    world.missions.add_trophy(mission.mission_id, "structure", "Chicken coop")
    world.missions.add_trophy(mission.mission_id, "song", "Wagon Wheel")
    assert _trophies(world) == []
    world.missions.update_mission(mission.mission_id, status="completed")
    assert sorted(_trophies(world)) == [("Song Unlocked: Wagon Wheel", "song"),
                                        ("Structure Built: Chicken coop", "structure")]
    world.missions.update_mission(mission.mission_id, status="active")
    world.missions.update_mission(mission.mission_id, status="completed")
    assert len(_trophies(world)) == 2


def test_a_bad_kind_or_a_finished_mission_is_refused(tmp_path, monkeypatch):
    """Only the six kinds, with a name, on a mission that isn't done."""
    world = _world(tmp_path, monkeypatch)
    mission = world.missions.add_mission("Learn to can", profile_id=world.me.profile_id)
    with pytest.raises(ValueError):
        world.missions.add_trophy(mission.mission_id, "trophy", "Gold cup")
    with pytest.raises(ValueError):
        world.missions.add_trophy(mission.mission_id, "skill", "  ")
    world.missions.update_mission(mission.mission_id, status="completed")
    with pytest.raises(ValueError):
        world.missions.add_trophy(mission.mission_id, "skill", "Canning")


def test_a_recipe_trophy_unlocks_its_kitchen_recipe(tmp_path, monkeypatch):
    """A recipe trophy whose ref is a Kitchen recipe unlocks it when the mission completes."""
    world = _world(tmp_path, monkeypatch)
    recipe = world.kitchen.add_recipe("Grandma's salsa")
    world.kitchen.update_recipe(recipe.recipe_id, locked=True)
    mission = world.missions.add_mission("Salsa season", profile_id=world.me.profile_id)
    world.missions.add_trophy(mission.mission_id, "recipe", "Grandma's salsa", recipe.recipe_id)
    world.missions.update_mission(mission.mission_id, status="completed")
    assert world.kitchen.get_recipe(recipe.recipe_id).locked is False


def test_an_objective_counted_from_records_counts_only_what_is_logged_after_it(tmp_path, monkeypatch):
    """Seven jars put up before "put up 10 jars" don't count; ten after it meet it, he's told once it's ready to
    claim, and the mission waits for his press."""
    world = _world(tmp_path, monkeypatch)
    canning_shelf.put_up(world.kitchen, "tomatoes", 7, "quarts")
    mission = world.missions.add_mission("Fill the shelf", profile_id=world.me.profile_id)
    world.missions.add_objective(mission.mission_id, "10 jars put up", "records", 10, stat_id="jars_canned")
    assert world.missions.objective_progress(mission.mission_id, 0) == 0
    canning_shelf.put_up(world.kitchen, "peaches", 6, "pints")
    assert world.missions.objective_progress(mission.mission_id, 0) == 6
    assert not world.missions.get_mission(mission.mission_id).ready_said
    canning_shelf.put_up(world.kitchen, "pickles", 4, "pints")
    again = world.missions.get_mission(mission.mission_id)
    assert again.ready_said and again.status == "active"
    assert mission_trophies.ready_to_claim(world) == []  # said once


def test_the_actions_add_a_reward_and_a_counted_objective_and_refuse_nonsense(tmp_path, monkeypatch):
    """mission.trophy and objective.count from the screen; an unknown stat or a target of 0 is refused before
    anything changes; "jars" is understood as jars put up."""
    world = _world(tmp_path, monkeypatch)
    mission = world.missions.add_mission("Canning season", profile_id=world.me.profile_id)
    params = {"mission_id": mission.mission_id, "kind": "skill", "name": "Canning"}
    assert "Skill: Canning" in ACTION_TYPES["mission.trophy"].describe(world, params)
    ACTION_TYPES["mission.trophy"].execute(world, params)
    count = {"mission_id": mission.mission_id, "stat": "jars", "target": 20}
    assert "20 jars put up" in ACTION_TYPES["objective.count"].describe(world, count)
    ACTION_TYPES["objective.count"].execute(world, count)
    kept = world.missions.get_mission(mission.mission_id)
    assert kept.trophies == [{"kind": "skill", "name": "Canning", "ref": ""}]
    assert kept.objectives[0].metric_type == "records" and kept.objectives[0].stat_id == "jars_canned"
    with pytest.raises(ActionError):
        ACTION_TYPES["objective.count"].describe(world, {**count, "stat": "sunshine"})
    with pytest.raises(ActionError):
        ACTION_TYPES["objective.count"].describe(world, {**count, "target": 0})


def test_the_mission_is_found_when_the_model_says_my_canning_mission(tmp_path, monkeypatch):
    """The live model says "my canning mission" for a mission called "Canning season": it's found."""
    from core.mission_trophy_actions import _count_toward

    world = _world(tmp_path, monkeypatch)
    world.missions.add_mission("Canning season", profile_id=world.me.profile_id)
    said = _count_toward(world, {"mission_name": "my canning mission", "stat": "jars put up", "target": "20"})
    assert "counts 20 jars put up" in said


def test_a_tally_tick_is_refused_on_an_objective_that_counts_from_records(tmp_path, monkeypatch):
    """Tapping +1 can't inflate an objective his records count."""
    world = _world(tmp_path, monkeypatch)
    mission = world.missions.add_mission("Eggs", profile_id=world.me.profile_id)
    world.missions.add_objective(mission.mission_id, "5 dozen eggs", "records", 60, stat_id="eggs_collected")
    with pytest.raises(ActionError):
        ACTION_TYPES["objective.tick"].describe(world, {"mission_id": mission.mission_id, "index": 0})


def test_completing_a_mission_that_rewards_a_song_offers_it_to_the_songbook(tmp_path, monkeypatch):
    """mission.complete's reply asks whether he can play the song now, with the words to add it; a song already in
    his songbook isn't asked about."""
    from core import repertoire

    world = _world(tmp_path, monkeypatch)
    mission = world.missions.add_mission("Campfire night", profile_id=world.me.profile_id)
    world.missions.add_trophy(mission.mission_id, "song", "Wagon Wheel")
    world.missions.add_trophy(mission.mission_id, "song", "Ring of Fire")
    repertoire.learned(world, "Ring of Fire")
    said = ACTION_TYPES["mission.complete"].execute(world, {"mission_id": mission.mission_id})
    assert "Can you play Wagon Wheel all the way through now?" in said
    assert "I learned Wagon Wheel on guitar" in said and "Ring of Fire all the way" not in said


def test_a_records_objective_names_the_achievement_its_chain_leads_to(monkeypatch):
    from types import SimpleNamespace

    from core import mission_trophies

    monkeypatch.setattr(mission_trophies, "stat_now", lambda context, stat_id, profile_id: 150.0)
    toward = mission_trophies.chain_toward(SimpleNamespace(), "eggs_collected", "p1")
    assert toward is not None and toward["value"] == 150.0 and toward["threshold"] > 150
    assert 0 <= toward["earned"] < toward["of"]
    assert mission_trophies.chain_toward(SimpleNamespace(), "not_a_stat", "p1") is None
    monkeypatch.setattr(mission_trophies, "stat_now", lambda context, stat_id, profile_id: 10 ** 9)
    assert mission_trophies.chain_toward(SimpleNamespace(), "eggs_collected", "p1") is None  # every tier earned


def test_asking_for_missions_by_voice_names_the_chain_a_records_objective_builds_to(monkeypatch):
    from types import SimpleNamespace as E

    from core import core_runtime, mission_trophies

    monkeypatch.setattr(mission_trophies, "stat_now", lambda context, stat_id, profile_id: 150.0)
    eggs = E(description="Collect 100 eggs", metric_type="records", stat_id="eggs_collected", target=100,
             assigned_profile_id=None)
    tally = E(description="Clean the coop", metric_type="tally", stat_id="", target=1, assigned_profile_id=None)
    mission = E(mission_id="m1", name="Egg season", status="active", profile_id="p1", objectives=[eggs, tally])
    missions = E(all_missions=lambda: [mission], objective_progress=lambda mid, i: 40.0,
                 is_objective_complete=lambda mid, i: False)
    said = core_runtime._action_list_missions(E(missions=missions), {})
    line = next(x for x in said.split("\n") if "Collect 100 eggs" in x)
    assert line.startswith("    [ ] Collect 100 eggs: 40 of 100, toward ") and line.endswith(" in the chain earned)")
    assert "(150 of " in line
    assert next(x for x in said.split("\n") if "Clean the coop" in x).endswith("40 of 1")
    mission.status = "completed"
    assert "toward" not in core_runtime._action_list_missions(E(missions=missions), {})


def test_the_character_sheet_shows_his_class_earned_titles_and_guild_ranks(monkeypatch):
    from types import SimpleNamespace as E

    from core import self_reliance
    from core.web_progress import guilds_block

    tiers = {"grow": 3, "animals": 3}
    states = [{"id": a.id, "tier": tiers.get(a.id, 0), "structures": [], "guild": self_reliance.GUILDS.get(a.id, ""),
               "rank": self_reliance.rank_of(tiers.get(a.id, 0))} for a in self_reliance.AREAS]
    monkeypatch.setattr(self_reliance, "areas", lambda context: states)
    got = guilds_block(E())
    assert "Provider" in got["titles"] and "Self-Reliant" not in got["titles"]
    assert [r["rank"] for r in got["ranks"]] == ["Journeyman", "Journeyman"] and got["class"]
    monkeypatch.setattr(self_reliance, "areas", lambda context: 1 / 0)
    assert guilds_block(E()) == {"class": "", "titles": [], "ranks": []}  # the sheet shows without them
