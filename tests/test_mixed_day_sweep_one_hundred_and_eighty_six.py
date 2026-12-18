"""A hundred-and-eighty-sixth mixed day (2026-12-18): projects and builds.

What it is: of thirty project sentences, fourteen went to the model, among them "start a project called Shed", the
very words her own answer suggests when a project isn't there, so "I worked on the shed for 3 hours" was only noted.
"Mark the shed as done", "pause the greenhouse project" and "rename the greenhouse project to hoop house" had no tool
at all. What it does: checks a project started from his words (`_START_PROJECT`), the project list shown
(`_LIST_PROJECTS`), the new tool update_project (done, paused, active, renamed; an unknown project or a taken name
changes nothing) and the words that reach it (`_PROJECT_STATUS`, only for a project of his), and that hours then
log to the new project. How: through the turn's own reply (`_project_time_reply`) and the tools on the whole app's
context (tests/live_model_check).
"""

import pytest

from core.assistant_turn import _project_time_reply


@pytest.fixture()
def context():
    """The whole app's context with no Shed or Greenhouse project."""
    from tests import live_model_check

    ctx = live_model_check._build_context()
    for project in list(ctx.projects.all_projects()):
        if project.name.lower() in ("shed", "greenhouse", "hoop house"):
            ctx.projects.delete_project(project.project_id)
    return ctx


def test_a_project_is_started_from_his_words_and_hours_then_log_to_it(context):
    assert _project_time_reply(context, "start a project called Shed") == "Project 'Shed' created."
    assert _project_time_reply(context, "start a new project to build a greenhouse") == "Project 'Greenhouse' created."
    assert _project_time_reply(context, "start a project called Shed") == "You already have a project called Shed."
    assert _project_time_reply(context, "I worked on the shed for 3 hours").startswith("Logged 3 hours on Shed.")
    assert _project_time_reply(context, "show me my project list").startswith("Your projects:")


def test_a_project_is_marked_done_paused_resumed_and_renamed(context):
    _project_time_reply(context, "start a project called Shed")
    _project_time_reply(context, "start a project called Greenhouse")
    assert _project_time_reply(context, "mark the shed as done") == "Shed: marked done."
    assert _project_time_reply(context, "pause the greenhouse project") == "Greenhouse: paused."
    assert _project_time_reply(context, "resume the greenhouse") == "Greenhouse: set to Active."
    assert _project_time_reply(context, "rename the greenhouse project to hoop house") == (
        "Greenhouse: renamed to Hoop house.")
    statuses = {p.name: p.status for p in context.projects.all_projects()}
    assert statuses["Shed"] == "Complete" and statuses["Hoop house"] == "Active"


def test_a_thing_that_is_not_his_project_is_left_alone(context):
    assert _project_time_reply(context, "mark the mower as done") is None
    run = context.assistant_actions.execute
    assert run(context, "update_project", {"name": "the barn", "status": "Complete"}).startswith(
        "I don't have a project called 'the barn'.")
    _project_time_reply(context, "start a project called Shed")
    _project_time_reply(context, "start a project called Greenhouse")
    assert run(context, "update_project", {"name": "Shed", "new_name": "greenhouse"}) == (
        "You already have a project called greenhouse.")
    assert run(context, "update_project", {"name": "Shed", "status": "Someday"}).startswith("A project's status is one of")
