"""Mixed day sweep two hundred and forty-four (2026-12-20), projects and progress: "add a task to the chicken coop
project: buy hardware cloth" went to the model, though her own reply tells him to say it that way; so did "how many
missions did I finish this week", "what's my streak" and "log 8 glasses of water". A task goes under a project of
his by name, missions finished are counted from his history, streaks are read from his courses and routines, and
"log" logs water ("about 8 glasses", never "8.0").
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_forty_four.py
"""
from tests import live_model_check
from core import assistant_turn


def test_a_task_goes_under_his_project_by_name_said_either_way():
    context = live_model_check._build_context()
    context.projects.add_project("Quillcoop")
    said = assistant_turn._project_task(context, "add a task to the quillcoop project: buy hardware cloth")
    assert said == "Task 'Buy hardware cloth' added under project 'Quillcoop'."
    said = assistant_turn._project_task(context, "add paint the trim to the Quillcoop project")
    assert said == "Task 'Paint the trim' added under project 'Quillcoop'."


def test_a_list_that_isnt_a_project_is_left_to_its_own_answer():
    context = live_model_check._build_context()
    assert assistant_turn._project_task(context, "add milk to the quillnothing project") is None
    assert assistant_turn._project_task(context, "add milk to the shopping list") is None


def test_missions_finished_and_streaks_are_answered_in_code():
    context = live_model_check._build_context()
    assert assistant_turn._MISSIONS_DONE_ASK.match("how many missions did I finish this week?")
    assert assistant_turn._MISSIONS_DONE_ASK.match("how many missions have I completed this month")
    from core import life_events

    before = assistant_turn._missions_done(context, "today")
    life_events.record(context.missions, "mission_completed", "Finished Quillquest")
    said = assistant_turn._missions_done(context, "today")
    count = 0 if before.startswith("No ") else int(before.split()[0])
    assert said.startswith(f"{count + 1} mission") and said.endswith("The latest: Finished Quillquest.")
    assert assistant_turn._STREAK_ASK.match("what's my streak?")
    assert assistant_turn._STREAK_ASK.match("am I on a streak")
    assert assistant_turn._streaks(context).endswith(".")


def test_log_glasses_of_water_is_read_as_water_drunk():
    found = assistant_turn._DRANK.match("log 8 glasses of water")
    assert found and found.group("n") == "8" and found.group("unit") == "glasses"
