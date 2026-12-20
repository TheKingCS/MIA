"""A hundred-and-eighty-second mixed day (2026-12-18): the dog and the cats.

What it is: of thirty pet sentences, eleven went to the model, and "remind me to give Biscuit his flea medicine on
the first of every month" put an event titled "Give Biscuit his flea medicine on the first of" on today's date. What
it does: checks the monthly reminder reading "on the first of every month" as its day (`_monthly_reminder_reply`),
a pet's dose, last dose, weight, age and shots from his records (core/pet_said, only for a pet of his by name),
tuna for cats, chocolate's dose and a breed's exercise (core/animal_facts), and their route to animal_facts. How: through the
modules, the turn's own replies on the whole app's context (tests/live_model_check) and `_own_tool_for`.
"""

from datetime import date
from types import SimpleNamespace

import pytest

from core import animal_facts, pet_said
from core.assistant_turn import _monthly_reminder_reply, _own_tool_for


@pytest.fixture()
def context():
    """The whole app's context, with a dog called Biscuit."""
    from tests import live_model_check

    ctx = live_model_check._build_context()
    if not any(p.name == "Biscuit" for p in ctx.relationships.all_pets()):
        ctx.relationships.add_pet("Biscuit", species="Dog")
    return ctx


def test_the_first_of_every_month_is_the_reminder_s_day_not_part_of_its_title(context):
    said = _monthly_reminder_reply(context, "remind me to give Biscuit his flea medicine on the first of every month")
    assert said.startswith("Added \"Give Biscuit his flea medicine\" to your calendar for ")
    event = next(e for e in context.calendar.all_events() if e.title == "Give Biscuit his flea medicine")
    assert event.date.endswith("-01") and event.recurrence == "monthly"


def test_a_dose_given_is_kept_and_its_day_said_back(context):
    assert pet_said.answer(context, "I gave Biscuit his heartworm pill") == "Kept: Biscuit got the heartworm pill today."
    said = pet_said.answer(context, "when did I last give Biscuit his heartworm pill")
    assert said.startswith("Biscuit's heartworm pill: ") and "(today)" in said
    assert pet_said.answer(context, "when did I last give Biscuit his ear drops").startswith(
        "I don't have Biscuit's ear drops in the records.")


def test_weight_age_and_shots_come_from_the_records(context):
    assert pet_said.answer(context, "Biscuit weighs 62 pounds") == "Kept: Biscuit weighs 62 lb."
    assert pet_said.answer(context, "how much does Biscuit weigh").startswith("Biscuit weighs 62 lb (as of ")
    pet = next(p for p in context.relationships.all_pets() if p.name == "Biscuit")
    context.relationships.update_pet(pet.pet_id, birthday="2021-03-03")
    assert pet_said.answer(context, "how old is Biscuit", today=date(2026, 12, 18)) == "Biscuit is 5 years and 9 months old."
    assert "boosted every year or every three years" in pet_said.answer(context, "when is Biscuit due for shots")


def test_a_name_that_is_not_his_pet_is_left_alone(context):
    assert pet_said.answer(context, "how old is Sarah") is None
    assert pet_said.answer(context, "I gave Sarah her present") is None


def test_tuna_chocolate_and_exercise_are_answered_and_chocolate_is_never_a_feeding_chart():
    assert animal_facts.can_eat("can cats eat tuna").startswith("Tuna for cats: a little now and then")
    assert animal_facts.pet_answer("how much chocolate can a dog eat").startswith("How much chocolate harms a dog")
    assert animal_facts.pet_answer("how much exercise does a lab need").startswith("Exercise for a dog:")
    assert animal_facts.pet_answer("how much should I feed a 50 pound dog").startswith("Feeding a dog:")


@pytest.mark.parametrize("said", ["how much should I feed a 50 pound dog", "how much chocolate is toxic to a dog",
                                  "how much exercise does a lab need"])
def test_each_pet_question_goes_to_animal_facts(said):
    assert _own_tool_for(SimpleNamespace(), said)[0] == "animal_facts"
