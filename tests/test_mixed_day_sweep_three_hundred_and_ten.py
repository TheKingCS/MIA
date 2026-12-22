"""
tests/test_mixed_day_sweep_three_hundred_and_ten.py — mixed day sweep 310, the pets.

What it is: the fixes from putting everyday pet sentences through whole turns. What it does: checks that "Quillpaw
got his rabies shot today" is kept in the pet's records and then answers "when is Quillpaw due for shots", that
"got vaccinated" is kept as shots, and that money spent at the vet, the mechanic, the dentist or the groomer is an
expense in the right budget category. How: pet_said.answer and _spent_reply on the live context's stores.
"""

import pytest

from core import pet_said
from core.assistant_turn import _spent_reply
from tests import live_model_check


@pytest.fixture
def context():
    """The live context with a dog named Quillpaw."""
    ctx = live_model_check._build_context()
    if not any(p.name == "Quillpaw" for p in ctx.relationships.all_pets()):
        ctx.relationships.add_pet("Quillpaw", species="Dog")
    return ctx


def test_a_shot_given_is_kept_and_answers_when_shots_are_due(context):
    assert pet_said.answer(context, "Quillpaw got his rabies shot today") == "Kept: Quillpaw had the rabies shot today."
    assert pet_said.answer(context, "when is Quillpaw due for shots").startswith("Quillpaw's last shots I have: ")
    assert pet_said.answer(context, "Quillpaw got vaccinated") == "Kept: Quillpaw had the shots today."


def test_money_spent_at_a_service_place_is_an_expense(context):
    assert _spent_reply(context, "I spent $180 at the vet") == "Recorded $180.00 expense (Animals & Feed)."
    assert _spent_reply(context, "I spent 60 at the mechanic") == "Recorded $60.00 expense (Maintenance)."
    assert _spent_reply(context, "paid $25 at the dentist for a cleaning") == "Recorded $25.00 expense (Medical)."
    assert _spent_reply(context, "I spent $30 at the groomer") == "Recorded $30.00 expense (Animals & Feed)."
