"""A two-hundred-and-seventh mixed day (2026-12-19): a project's day.

What it is: sweep 207 found "how much time have I spent on the garage rewire" going to the model, though the hours
were logged a sentence earlier and core/project_time keeps them.
What it does: checks a project's hours asked in his words read that project's log (the route only for a project of
his), and that the same words about anything else pass by. How: core/project_time's tool on a small project book
made here, and `_own_tool_for` on the whole app's context with a project added and removed.
"""

from datetime import date
from types import SimpleNamespace

from core import project_time


def _context():
    """A project book with the Garage Rewire and three hours logged today."""
    rewire = SimpleNamespace(name="Garage Rewire", project_id="g",
                             time_log=[{"date": date.today().isoformat(), "hours": 3.0}])
    return SimpleNamespace(projects=SimpleNamespace(all_projects=lambda: [rewire]))


def test_a_project_s_hours_asked_are_read():
    context = _context()
    for words in ("how much time have I spent on the garage rewire", "how many hours have I put into the garage rewire?"):
        said = project_time._hours_tool(context, {"question": words})
        assert said.startswith("3 hours on Garage Rewire in all"), words


def test_the_route_only_for_a_project_of_his():
    from core.assistant_turn import _own_tool_for
    from tests import live_model_check

    whole = live_model_check._build_context()
    project = whole.projects.add_project("Quillmark Fence Repair")
    try:
        assert _own_tool_for(whole, "how much time have I spent on the quillmark fence repair")[0] == "project_hours"
        assert (_own_tool_for(whole, "how much time did I spend on the phone") or ("",))[0] != "project_hours"
    finally:
        whole.projects.delete_project(project.project_id)
