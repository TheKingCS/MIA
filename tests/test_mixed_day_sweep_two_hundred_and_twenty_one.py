"""A two-hundred-and-twenty-first mixed day (2026-12-19): bills, subscriptions and papers.

What it is: sweep 221 found "the truck title is in the gray file box" and "where is the truck title" going to the
model (nowhere kept a paper's place), "add a bill for internet, $70 on the 12th every month" and "how many bills are
overdue" too.
What it does: checks where a paper or a key is kept is said back and found again (its place said as it is, never "in
under the mat", and no count of 0), a second place moves it rather than adding another, "the dog is in the yard" is
never taken for one, a bill said with its amount and day is added (a day of the month alone repeats monthly), and
the overdue question reaches the bills. How: the turn's `_KEPT_IN` and `_ADD_BILL_SAID`, add_inventory_item's
location, core/shop_said and the list_bills route, on the whole app's context (tests/live_model_check).
"""

import pytest

from core import assistant_turn as turn
from core import shop_said


@pytest.fixture()
def context():
    """The whole app's context."""
    from tests import live_model_check

    return live_model_check._build_context()


def test_where_a_paper_is_kept_is_found_again_and_moved(context):
    found = turn._KEPT_IN.match("the Quillwagon title is in the gray file box")
    assert found.group("thing") == "Quillwagon title" and found.group("place") == "in the gray file box"
    said = context.assistant_actions.execute(context, "add_inventory_item", {
        "name": "Quillwagon title", "location": "in the gray file box"})
    assert said == "Kept: the Quillwagon title is in the gray file box."
    assert shop_said.find(context, "where is the Quillwagon title") == "Quillwagon title: in the gray file box."
    context.assistant_actions.execute(context, "add_inventory_item", {"name": "Quillwagon title", "location": "the safe"})
    assert shop_said.find(context, "where is the Quillwagon title") == "Quillwagon title: in the safe."
    assert sum(i.name == "Quillwagon title" for i in context.inventory.all_items()) == 1


def test_a_place_said_with_its_own_word_is_kept_as_it_is(context):
    found = turn._KEPT_IN.match("I put the Quill spare key under the mat")
    assert found.group("thing2") == "Quill spare key"
    context.assistant_actions.execute(context, "add_inventory_item", {"name": "Quill spare key", "location": "under the mat"})
    assert shop_said.find(context, "where did I put the Quill spare key") == "Quill spare key: under the mat."


def test_an_animal_or_a_vehicle_somewhere_is_never_a_kept_thing():
    for words in ("the dog is in the yard", "the truck is in the shop"):
        assert turn._KEPT_IN.match(words) is None, words


def test_a_bill_said_with_its_amount_and_day_is_added():
    found = turn._ADD_BILL_SAID.match("add a bill for internet, $70 on the 12th every month")
    assert (found.group("name"), found.group("n"), found.group("day")) == ("internet", "70", "the 12th")
    found = turn._ADD_BILL_SAID.match("add my phone bill, $45, due the 3rd")
    assert (found.group("name2"), found.group("n")) == ("phone", "45")
    assert turn._ADD_BILL_SAID.match("add milk to my list") is None


def test_overdue_bills_asked_reach_the_bills():
    for words in ("how many bills are overdue", "what bills are overdue"):
        assert "list_bills" in [n for n, p, _w in turn._OWN_TOOLS if p.search(words)], words
