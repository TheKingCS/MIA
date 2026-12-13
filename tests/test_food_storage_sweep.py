"""The food storage sweep: everyday questions about keeping food answered in code.

What it is: the tests for the food storage sweep (2026-12-13), in which 28 of 40 questions about the fridge, the
pantry and keeping food went to the model, "how do I store onions?" got a course lesson on drying herbs, and
"how long do canned goods last?" got only home-canned jars.
What it does: checks each of those questions now has a route to making_food and the answer recorded
(kitchen_making's `STORAGE`, and older rows for flour bugs and food left out), that dry beans keep their own storage
answer and coffee beans don't get it, and the food safety lines.
How: `_own_tool_for` picks the tool and `kitchen_making.making_food` is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

from core import kitchen_making
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'do eggs need to be refrigerated?': 'Refrigerating eggs: store-bough',
    'how do I store fresh herbs?': 'Storing fresh herbs: soft ones ',
    'how do I keep lettuce fresh longer?': 'Keeping lettuce fresh: wash and',
    'how do I store bananas?': 'Storing bananas: at room temper',
    'should tomatoes go in the fridge?': 'Tomatoes and the fridge: keep w',
    'can I store potatoes and onions together?': 'Potatoes and onions together: n',
    'how long does milk last after opening?': 'Milk after opening: about 5 to ',
    'how long does butter last on the counter?': 'Butter on the counter: salted b',
    'can I freeze bread?': "Freezing bread: yes, and it's t",
    'how long does cooked chicken last in the fridge?': 'Cooked chicken or meat in the f',
    'how long do opened condiments last?': 'Opened condiments, in the fridg',
    'does ketchup need to be refrigerated?': 'Opened condiments, in the fridg',
    'how do I keep bugs out of flour?': 'Weevils in flour: throw out flo',
    'how do I store cheese?': 'Storing cheese: wrap it in wax ',
    'how long does opened wine last?': 'Opened wine: re-cork or cap it ',
    'how do I store berries?': "Storing berries: don't wash the",
    'how do I keep strawberries from molding?': "Storing berries: don't wash the",
    'how do I store avocados?': 'Storing avocados: hard ones on ',
    'are dented cans safe?': 'Dented cans: a small dent on th',
    'what is the difference between best by and use by?': 'Date labels: "best by" or "best',
    'how cold should my fridge be?': 'The fridge: 40 F (4 C) or below',
    'how cold should my freezer be?': 'The freezer: 0 F (-18 C) or bel',
    'how do I organize my fridge?': 'Organizing a fridge, by tempera',
    'how long can food sit out?': 'Cooked food left out: 2 hours a',
    'how long does deli meat last?': 'Deli meat: sliced at the counte',
    'how do I store garlic?': 'Storing garlic: whole heads in ',
    'how long do spices last?': "Spices: they don't spoil but lo",
    'how do I store coffee beans?': 'Storing coffee: whole beans in ',
    'how do I store onions?': 'Storing onions: whole dry onion',
    'how long do canned goods last?': 'Canned goods: store-bought cans',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_food_storage_question_goes_to_its_own_answer(question):
    """Each question the model used to get, or got wrong, has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("making_food", True)
    assert kitchen_making.making_food(SimpleNamespace(), question).startswith(ROUTED[question])


def test_dry_beans_keep_their_storage_answer_and_coffee_beans_do_not_get_it():
    """Narrowing the dry beans row for coffee left dry beans with it."""
    assert kitchen_making.making_food(SimpleNamespace(), "how do I store dry beans?").startswith("Storing dry beans")
    assert kitchen_making.making_food(SimpleNamespace(), "how do I store coffee beans?").startswith("Storing coffee")


def test_a_bad_can_is_thrown_out_without_tasting():
    """A bulging, leaking or sharply dented can can carry botulism, so the answer says don't taste it."""
    assert "Don't taste it" in kitchen_making.making_food(SimpleNamespace(), "are dented cans safe?")


def test_garlic_in_oil_is_kept_cold_and_short():
    """Garlic in oil at room temperature can grow botulism, so the storage answer says the fridge and 4 days."""
    assert "garlic in oil only in the fridge and for 4 days" in kitchen_making.making_food(
        SimpleNamespace(), "how do I store garlic?")
