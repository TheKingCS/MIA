"""Mixed day sweep two hundred and eighty-four (2026-12-21), projects: "put the chicken coop on hold" and "I finished
framing the walls" were only noted (the coop stayed active, its step "Frame the walls" open), and "what projects are
on hold?" and "how long did the chicken coop take?" went to the model. Now "put X on hold" pauses the project, a
finished step said with its verb's -ing marks the one open task it names done, the projects of a status are listed,
and how long one took is its hours.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_eighty_four.py
"""
from types import SimpleNamespace

from core import assistant_turn


def test_put_on_hold_is_the_project_s_pause():
    found = assistant_turn._PROJECT_STATUS.match("put the quillgrove coop on hold")
    assert found.group("p5") == "the quillgrove coop" and found.group("verb3") == "on hold"


def test_a_finished_step_marks_its_open_task_done():
    ran = []
    tasks = [SimpleNamespace(title="Frame the walls", done=False), SimpleNamespace(title="Cut the rafters", done=False),
             SimpleNamespace(title="Paint the walls", done=True)]
    context = SimpleNamespace(tasks=SimpleNamespace(all_tasks=lambda: tasks),
                              assistant_actions=SimpleNamespace(execute=lambda c, n, a: ran.append((n, a)) or "done"))
    assert assistant_turn._step_finished(context, "I finished framing the walls") == "done"
    assert assistant_turn._step_finished(context, "we just finished cutting the rafters") == "done"
    assert ran == [("mark_task_done", {"title": "Frame the walls"}), ("mark_task_done", {"title": "Cut the rafters"})]
    assert assistant_turn._step_finished(context, "I finished the dishes") is None
    assert assistant_turn._step_finished(context, "I finished painting the walls") is None, "already done: a note"


def test_projects_of_a_status_are_listed():
    projects = [SimpleNamespace(name="Quillgrove coop", status="On Hold"), SimpleNamespace(name="Quillwood shed",
                                                                                           status="Active")]
    context = SimpleNamespace(projects=SimpleNamespace(all_projects=lambda: projects))
    assert assistant_turn._projects_by_status(context, "what projects are on hold?") == \
        "1 project is on hold: Quillgrove coop."
    assert assistant_turn._projects_by_status(context, "which projects are done") == "No projects are done right now."
    assert assistant_turn._projects_by_status(context, "what projects should I start") is None


def test_how_long_one_took_is_its_hours():
    assert assistant_turn._HOURS_ASK.match("how long did the quillgrove coop take").group("p_took") == "the quillgrove coop"
