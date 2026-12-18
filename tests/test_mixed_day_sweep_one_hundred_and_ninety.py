"""A hundred-and-ninetieth mixed day (2026-12-18): the people he knows.

What it is: of thirty sentences about people, twenty-eight went to the model, and "I had lunch with Mike today" was
logged as a meal called "Lunch". What it does: checks core/people_said for someone in his People (a birthday and
the days until it, the age turning only with a birth year, birthdays coming up, a catch-up kept through the new
caught_up_with tool and asked about, who he hasn't talked to in a while, likes and news kept and asked, who owes him
money), that a name not in his People stays the model's, and that "had lunch with" someone is no meal
(core/quick_commands `MEAL_DONE`). How: through the turn's own replies on the whole app's context
(tests/live_model_check) with one person added, Delilah (born March 3, 1990), and the date fixed.
"""

from datetime import date

import pytest

from core import people_said, quick_commands

DAY = date(2026, 12, 18)


@pytest.fixture()
def context():
    """The whole app's context with Delilah in People, born March 3, 1990, new each test (only she is removed and
    added: the people's store can be shared between tests)."""
    from tests import live_model_check

    ctx = live_model_check._build_context()
    for person in list(ctx.relationships.all_people()):
        if person.name == "Delilah":
            ctx.relationships.delete_person(person.person_id)
    ctx.relationships.add_person("Delilah", relationship="Friend", birthday="1990-03-03")
    return ctx


def test_a_birthday_and_the_age_turning_come_from_people(context):
    assert people_said.answer(context, "when is Delilah's birthday", DAY) == (
        "Delilah's birthday is March 3. That's in 75 days. Delilah turns 37.")
    assert people_said.answer(context, "how old is delilah turning", DAY).endswith("Delilah turns 37.")
    assert people_said.answer(context, "whose birthday is coming up", DAY)


def test_a_birthday_with_no_year_says_the_age_is_not_known(context):
    delilah = next(p for p in context.relationships.all_people() if p.name == "Delilah")
    context.relationships.update_person(delilah.person_id, birthday="2000-03-03")
    said = people_said.answer(context, "how old is Delilah turning", DAY)
    assert "turns" not in said and "I don't have the year Delilah was born" in said


def test_a_catch_up_is_kept_and_asked_about(context):
    assert people_said.answer(context, "when did I last talk to Delilah", DAY).startswith(
        "I don't have a catch-up with Delilah logged.")
    assert people_said.answer(context, "I called Delilah today") == "Noted: you caught up with Delilah today."
    assert people_said.answer(context, "when did I last talk to Delilah") == "You last caught up with Delilah today."
    assert people_said.answer(context, "who haven't I talked to in a while").startswith("Longest since you caught up: ")
    assert people_said.answer(context, "I had lunch with Delilah today") == "Noted: you caught up with Delilah today."


def test_likes_and_news_are_kept_and_read_back(context):
    assert people_said.answer(context, "what does Delilah like").startswith("I don't have anything Delilah likes yet.")
    assert people_said.answer(context, "Delilah likes gardening and coffee") == (
        "Got it, Delilah: likes: gardening and coffee.")
    assert people_said.answer(context, "what does Delilah like") == "Delilah likes: gardening and coffee."
    assert people_said.answer(context, "Delilah got a new job") == "Got it, Delilah: note: got a new job."
    assert people_said.answer(context, "what's new with Delilah").startswith("The latest on Delilah: ")


def test_someone_not_in_his_people_stays_the_models(context):
    for said in ("when is Mike's birthday", "I called Mike today", "Mike likes fishing", "I saw a deer today"):
        assert people_said.answer(context, said) is None


def test_who_owes_him_money_is_his_ious(context):
    assert people_said.answer(context, "does anyone owe me money")


def test_lunch_with_someone_is_no_meal():
    assert quick_commands.MEAL_DONE.search("i had lunch with mike today") is None
    assert quick_commands.MEAL_DONE.search("i had lunch")
