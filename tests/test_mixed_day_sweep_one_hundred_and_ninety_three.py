"""A hundred-and-ninety-third mixed day (2026-12-18): a mission's name acts on the current mission.

What it is: sweep 192 found complete_mission marking an old finished mission when a new one had the same name;
delete_mission, log_mission_progress, add_objective and the game tools' `_find_mission` had the same habit.
What it does: with a finished "Split firewood" and an active one, each tool acts on the active one, and a name with
only an old mission still finds it. How: on a throwaway household (tests/engine_world), through the tools' bodies in
core/core_runtime.py and core/assistant_game_actions.py.
"""

import pytest

from core import core_runtime
from core.assistant_game_actions import _find_mission
from tests.engine_world import build_world


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A household with "Split firewood" twice: an old one finished, the current one active with a tally of 10."""
    context = build_world(tmp_path, monkeypatch)
    old = context.missions.add_mission("Split firewood")
    context.missions.update_mission(old.mission_id, status="completed")
    current = context.missions.add_mission("Split firewood")
    context.missions.add_objective(current.mission_id, "Cords split", "tally", 10)
    context.old, context.current = old, current
    return context


def test_the_active_mission_is_found_before_an_old_one_by_the_same_name(world):
    assert core_runtime._mission_named(world, "split FIREWOOD").mission_id == world.current.mission_id
    assert _find_mission(world, "firewood").mission_id == world.current.mission_id
    assert core_runtime._mission_named(world, "Haul hay") is None


def test_logging_progress_and_adding_an_objective_go_to_the_current_mission(world):
    said = core_runtime._action_log_mission_progress(world, {"mission_name": "Split firewood", "delta": 2})
    assert "2 of 10" in said
    core_runtime._action_add_objective(world, {"mission_name": "Split firewood", "description": "Stack it",
                                               "target": 1})
    assert [o.description for o in world.missions.get_mission(world.current.mission_id).objectives] == [
        "Cords split", "Stack it"]
    assert world.missions.get_mission(world.old.mission_id).objectives == []


def test_deleting_by_name_deletes_the_current_mission_and_keeps_the_old(world):
    assert core_runtime._action_delete_mission(world, {"name": "Split firewood"}) == \
        "Deleted the mission 'Split firewood'."
    left = [m for m in world.missions.all_missions() if m.name == "Split firewood"]
    assert [m.mission_id for m in left] == [world.old.mission_id]
    # with only the old one left, the name still finds it
    assert core_runtime._mission_named(world, "Split firewood").mission_id == world.old.mission_id
