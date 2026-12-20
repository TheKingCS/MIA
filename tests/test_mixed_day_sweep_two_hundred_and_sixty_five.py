"""Mixed day sweep two hundred and sixty-five (2026-12-20), goals and learning: "what are my goals" and "how much have
I practiced this week" (no course named) went to the model, and "when is the tire rotation due on the truck" found no
task called "Rotate tires" (rotation and rotate were different words). Now his goals are his chain of reasons
(show_my_why), the bare practice question is each course he's started (learning_progress), and "rotation" and
"rotate" are one word to an upkeep question. Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_sixty_five.py
"""
from types import SimpleNamespace

from tests import live_model_check
from core import assistant_turn, paths


def test_what_are_my_goals_is_his_chain_of_reasons():
    context = live_model_check._build_context()
    for said in ("what are my goals", "what are my reasons again", "why am I doing all this"):
        assert assistant_turn._own_tool_for(context, said) == ("show_my_why", False), said
    assert assistant_turn._own_tool_for(context, "what are my savings goals") != ("show_my_why", False)


def test_practice_asked_with_no_course_named_is_each_course_he_started(monkeypatch):
    context = SimpleNamespace(paths=SimpleNamespace(started=lambda: ["guitar"]), assistant_actions=None)
    monkeypatch.setattr(paths, "find_program", lambda context, said: None)
    assert assistant_turn._own_tool_for(context, "how much have I practiced this week") == ("learning_progress", True)
    context.paths = SimpleNamespace(started=lambda: [])
    assert assistant_turn._own_tool_for(context, "how much have I practiced this week") is None


def test_a_job_s_noun_and_its_verb_find_the_same_task():
    context = live_model_check._build_context()
    store = context.maintenance
    asset = store.add_asset("Quillmobile", category="Vehicle")
    store.add_task(asset.asset_id, "Rotate tires", interval_days=180)
    for said in ("when is the tire rotation due on the quillmobile", "when do I need to rotate the quillmobile tires"):
        assert assistant_turn._task_due(context, said).startswith("Rotate tires (Quillmobile) has never been logged"), said
