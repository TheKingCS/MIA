"""A hundred-and-eighty-first mixed day (2026-12-18): the shopping list and errands.

What it is: of thirty shopping and errand sentences, nineteen went to the model, and "I got the milk" was kept as a
thing he did ("Noted: got the milk.") with the milk left on his list. What it does: checks that a thing bought is
checked off only when it's an open line on his list (`_GOT_GROCERY`, never "I got the mail"), "did I already get
milk?" said from the list, "we're low on toilet paper" and "put dog food on the list" added, and "I'm going to
Walmart, what do I need?" reading the list. How: through the turn's own reply (`_own_tool_reply`) on the whole app's
context (tests/live_model_check) and `_own_tool_for`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _OUT_OF, _own_tool_for, _own_tool_reply


@pytest.fixture()
def context():
    """The whole app's context with milk and eggs on the list."""
    from tests import live_model_check

    ctx = live_model_check._build_context()
    ctx.assistant_actions.execute(ctx, "add_grocery_item", {"items": ["milk", "eggs"]})
    return ctx


def test_a_thing_bought_is_checked_off_and_asked_about_from_the_list(context):
    assert _own_tool_reply(context, "I got the milk") == "Checked off milk."
    assert _own_tool_reply(context, "did I already get milk") == "Yes, milk is checked off your list."
    assert _own_tool_reply(context, "did I get the eggs") == "Not yet: eggs is still on your list."
    assert all(g.checked for g in context.kitchen.all_grocery_items() if g.name == "milk")


def test_something_got_that_is_not_on_the_list_is_never_checked_off(context):
    before = [g.checked for g in context.kitchen.all_grocery_items()]
    assert _own_tool_reply(context, "I got the mail") != "Checked off mail."
    assert [g.checked for g in context.kitchen.all_grocery_items()] == before


def test_low_on_and_a_pet_food_go_on_the_list(context):
    assert _own_tool_reply(context, "we're low on toilet paper") == "Added toilet paper to the grocery list."
    assert _own_tool_reply(context, "put dog food on the list") == "Added dog food to the grocery list."
    assert _OUT_OF.match("we're running low on coffee").group(1) == "coffee"


@pytest.mark.parametrize("said", ["I'm going to Walmart what do I need", "we're heading to town, what do we need",
                                  "what do I need at Costco"])
def test_going_to_the_store_reads_the_list(said):
    assert _own_tool_for(SimpleNamespace(), said)[0] == "list_grocery_list"
