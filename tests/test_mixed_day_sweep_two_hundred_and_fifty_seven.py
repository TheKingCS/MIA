"""Mixed day sweep two hundred and fifty-seven (2026-12-20), people: "what's Sarah's phone number" and "Tom's number is
555-0142" went to the model, and People kept no phone number at all. A person now has a phone number (kept by
update_person, the People screen's form and its card), said and asked by voice. Run with:
pytest tests/test_mixed_day_sweep_two_hundred_and_fifty_seven.py
"""
from tests import live_model_check
from core import people_said
from core.relationships_manager import Person


def test_a_phone_number_is_kept_and_read_back():
    context = live_model_check._build_context()
    context.relationships.add_person("Quillbert")
    assert people_said.answer(context, "what's Quillbert's number") == \
        "I don't have Quillbert's number. Say \"Quillbert's number is ...\" and I'll keep it."
    assert people_said.answer(context, "Quillbert's number is 555-0142") == "Got it, Quillbert: phone 555-0142."
    assert people_said.answer(context, "what's Quillbert's cell number?") == "Quillbert's number is 555-0142."


def test_a_phone_number_survives_saving_and_an_old_record_loads_without_one():
    assert Person.from_dict(Person("p1", "Quillann", phone="555 0199").to_dict()).phone == "555 0199"
    assert Person.from_dict({"person_id": "p2", "name": "Quillold"}).phone == ""


def test_words_that_arent_a_number_are_never_kept_as_one():
    context = live_model_check._build_context()
    context.relationships.add_person("Quillfay")
    said = context.assistant_actions.execute(context, "update_person", {"name": "Quillfay", "phone": "her cell"})
    assert "phone" not in said
