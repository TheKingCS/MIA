"""A hundred-and-ninety-second mixed day (2026-12-18): a job said done closes its mission.

What it is: sweep 191 found "I finished mowing the lawn" only noted, with the mission "Mow the lawn" left open.
What it does: checks the job words (core/did_it `_stem`, `_job_words`: "mowing", "mowed" and "Mow" are one job), the
one active mission an activity is (`mission_for`: never a completed one, never two at once, never a different
job), and that a whole turn completes it. How: on the whole app's context (tests/live_model_check) with missions
added for the test, and through `did_it.reply` with a conversation.
"""

import pytest

from core import did_it


@pytest.fixture()
def context():
    """The whole app's context with the active missions "Mow the lawn" and "Clean the gutters", one of each (any
    left active by an earlier test set aside first)."""
    from tests import live_model_check

    ctx = live_model_check._build_context()
    for mission in ctx.missions.all_missions():  # the missions' store can be shared between tests: none left over
        if mission.name in ("Mow the lawn", "Clean the gutters") and mission.status == "active":
            ctx.missions.update_mission(mission.mission_id, status="abandoned")
    ctx.missions.add_mission("Mow the lawn")
    ctx.missions.add_mission("Clean the gutters")
    return ctx


def test_the_job_words_match_however_the_job_is_said():
    assert did_it._job_words("finished mowing the lawn") == did_it._job_words("Mow the lawn") == {"mow", "lawn"}
    assert did_it._stem("cutting") == "cut" and did_it._stem("cleaned") == "clean" and did_it._stem("falling") == "fall"


def test_an_activity_is_the_one_active_mission_with_its_job(context):
    assert did_it.mission_for(context, "finished mowing the lawn").name == "Mow the lawn"
    assert did_it.mission_for(context, "cleaned the gutters").name == "Clean the gutters"
    assert did_it.mission_for(context, "finished the puzzle") is None
    assert did_it.mission_for(context, "mowed the pasture") is None


def test_saying_it_done_completes_the_mission(context):
    conversation = context.conversations.start_new_active_conversation()
    said = did_it.reply(context, conversation, "I finished mowing the lawn")
    assert said.startswith("Marked the mission 'Mow the lawn' as completed.")
    assert did_it.mission_for(context, "finished mowing the lawn") is None
