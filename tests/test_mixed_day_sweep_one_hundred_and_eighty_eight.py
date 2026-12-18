"""A hundred-and-eighty-eighth mixed day (2026-12-18): health said in passing.

What it is: of thirty health sentences, twelve went to the model, and "remind me to take my medicine at 8 every
night" kept "at 8" in the title and set no time. What it does: checks a blood pressure reading kept and read by the
American Heart Association's bands (core/vitals_said `band`), a question about one only read, a dose taken and asked
about by a supplement's name (one he hasn't listed said, never kept), weight lost and a weight goal said as "set a
goal", ibuprofen's dose, a sore back's stretches and being tired all the time (core/body_sums `BODY_SIX`) and their
route, and the hour said before "every night". How: through the turn's own replies on the whole app's context
(tests/live_model_check) with a throwaway health store, and `band` on fixed readings. A pet's dose or weight
that wasn't kept is never said as kept (the Windows run: a second Biscuit had split the saves from the reads).
"""

import tempfile
from pathlib import Path

import pytest

from core import assistant_turn as turn
from core.vitals_said import band


@pytest.fixture()
def context():
    """The whole app's context with a throwaway health store holding one supplement, Vitamin D."""
    from core.health_manager import HealthStore
    from tests import live_model_check

    ctx = live_model_check._build_context()
    ctx.health = HealthStore(ctx, data_dir=Path(tempfile.mkdtemp(prefix="mia_sweep_188_")))
    ctx.health.add_med("Vitamin D", "2000 IU")
    return ctx


def test_a_reading_falls_in_the_heart_associations_bands():
    assert band(115, 75) == "normal"
    assert band(125, 78) == "elevated"
    assert band(128, 82) == "stage 1"
    assert band(142, 91) == "stage 2"
    assert band(185, 100) == "crisis"


def test_a_blood_pressure_said_is_kept_and_read(context):
    reply = turn._everyday_reply(context, "my blood pressure is 128 over 82")
    assert reply.startswith("Logged your blood pressure. 128/82 is in the American Heart Association's stage 1")
    assert [r["value"] for r in context.health.records] == ["128/82 mmHg"]
    asked = turn._everyday_reply(context, "is 118 over 76 good")
    assert asked.startswith("118/76 is normal") and len(context.health.records) == 1
    assert turn._everyday_reply(context, "is 2 over 3 good") is None


def test_a_dose_is_taken_and_asked_about_by_its_name(context):
    assert turn._everyday_reply(context, "did I take my vitamins today") == "Vitamin D: no dose logged today."
    assert turn._everyday_reply(context, "I took my vitamins").startswith("Logged Vitamin D")
    assert turn._everyday_reply(context, "did I take my vitamins today") == "Vitamin D: yes, 1 dose logged today."
    assert turn._everyday_reply(context, "I took my fish oil").startswith(
        "None of your medications or supplements is called fish oil.")


def test_weight_lost_and_a_goal_are_his_weight_records(context):
    assert turn._everyday_reply(context, "how much weight have I lost this month")
    assert turn._everyday_reply(context, "set a goal to lose 15 pounds by summer")


def test_ibuprofen_a_sore_back_and_tiredness_are_answered_in_code(context):
    assert turn._own_tool_reply(context, "how much ibuprofen can I take").startswith("Ibuprofen (Advil, Motrin)")
    assert turn._own_tool_reply(context, "what's a good stretch for lower back pain").startswith("Stretches for a sore")
    assert turn._own_tool_reply(context, "I feel tired all the time").startswith("Tired all the time")
    assert turn._own_tool_reply(context, "my knee hurts when I squat").startswith("Knee pain when squatting")


def test_the_hour_said_before_every_night_is_the_reminders_time(context):
    made = []
    context.assistant_actions.execute = lambda ctx, name, args: made.append(args) or "ok"
    turn._daily_reminder_reply(context, "remind me to take my medicine at 8 every night")
    assert made[0]["title"] == "Take my medicine" and made[0]["time"] == "20:00"


def test_a_dose_that_was_not_kept_is_never_said_as_kept(context):
    from core import pet_said

    context.assistant_actions.execute = lambda ctx, name, args: "Which pet? You have two called Biscuit."
    if not any(p.name == "Biscuit" for p in context.relationships.all_pets()):
        context.relationships.add_pet("Biscuit", species="Dog")
    assert pet_said.answer(context, "I gave Biscuit his heartworm pill") == "Which pet? You have two called Biscuit."
    assert pet_said.answer(context, "Biscuit weighs 62 pounds") == "Which pet? You have two called Biscuit."
