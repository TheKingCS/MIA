"""Mixed day sweep two hundred and fifty-eight (2026-12-20), more about people: "how old is Sarah", "Sarah was born in
1990", "add a gift idea for Sarah: a cast iron skillet", "what gift ideas do I have for Sarah", "Sarah is my sister",
"who is Sarah" and "how many people do I have" went to the model. Each is answered or kept from his People. Run with:
pytest tests/test_mixed_day_sweep_two_hundred_and_fifty_eight.py
"""
from datetime import date

from tests import live_model_check
from core import people_said

DAY = date(2026, 12, 20)


def test_how_old_someone_is_needs_the_year_and_the_year_can_be_said_alone():
    context = live_model_check._build_context()
    context.relationships.add_person("Quillrose", birthday="2000-03-03")
    assert people_said.answer(context, "how old is Quillrose", DAY).startswith(
        "I have Quillrose's birthday (March 3) but not the year.")
    assert people_said.answer(context, "Quillrose was born in 1990", DAY) == "Got it, Quillrose: birthday March 3, 1990."
    assert people_said.answer(context, "how old is Quillrose?", DAY) == "Quillrose is 36."


def test_gift_ideas_are_kept_and_read_back():
    context = live_model_check._build_context()
    context.relationships.add_person("Quillivy")
    assert people_said.answer(context, "what gift ideas do I have for Quillivy", DAY).startswith(
        "No gift ideas saved for Quillivy yet.")
    assert people_said.answer(context, "add a gift idea for Quillivy: a cast iron skillet", DAY) == \
        "Got it, Quillivy: gift idea: cast iron skillet."
    assert people_said.answer(context, "what gift ideas do I have for Quillivy", DAY) == \
        "Gift ideas for Quillivy: cast iron skillet."


def test_who_someone_is_and_how_many_people_he_has():
    context = live_model_check._build_context()
    context.relationships.add_person("Quillmae", birthday="2000-07-04")
    assert people_said.answer(context, "Quillmae is my cousin", DAY) == "Got it, Quillmae: relationship cousin."
    assert people_said.answer(context, "who is Quillmae", DAY) == "Quillmae is your cousin. Birthday July 4."
    said = people_said.answer(context, "how many people do I have", DAY)
    assert " in your People: " in said  # the shared test People may list more than ten
    assert people_said.answer(context, "who is the president", DAY) is None
