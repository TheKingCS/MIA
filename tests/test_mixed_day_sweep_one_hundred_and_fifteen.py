"""The hundred-and-fifteenth mixed day sweep: the house said as it is.

What it is: the tests for a hundred-and-fifteenth mixed sweep (2026-12-16), in which 5 of 30 house troubles said as
statements ("the house is too cold", "the window won't close", "the basement is wet") went to the model; one (the AC
not cooling) had an answer MIA already had.
What it does: checks that each has a route and its answer (core/house_fixes.py's HOUSE_THREE rows); that a fridge that
isn't cold keeps core/home_trouble's food-first answer, as the forty-fourth sweep decided; and that nearby everyday
sentences (cold feet, a car window, a cracked phone, a wet dog) aren't routed to the house.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import house_fixes  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "house_fix": lambda said: house_fixes.house_fix(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the house is too cold': ('house_fix', "A house that won't warm up: ch"),
    "the ac isn't cooling": ('house_fix', 'An AC not cooling: check the t'),
    "the window won't close": ('house_fix', "A window that won't close: loo"),
    "there's a crack in the wall": ('house_fix', 'A crack in the wall: hairline '),
    'the basement is wet': ('house_fix', 'A wet basement: most of it is '),
}

# everyday sentences near the new routes, none a house trouble
NEARBY = [
    'my feet are cold',
    'the coffee is cold',
    'the baby is cold',
    "the car window won't close",
    "the app won't close",
    "the store won't close",
    "there's a crack in my phone",
    "there's a crack in the windshield",
    'my lips are cracked',
    'the paint is wet',
    'the dog is wet',
    'my hair is wet',
    "the kid isn't cooling down",
    "the engine isn't cooling",
    'the pool is too cold',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_house_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_house_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


def test_a_warm_fridge_has_its_fixes_but_the_turn_keeps_the_food_first_answer():
    from core import home_trouble

    assert TOOLS["house_fix"]("the fridge isn't cold").startswith("A fridge that isn't cold")
    assert home_trouble.reply("the fridge isn't cold").startswith("Keep the door shut first")


def test_no_hundred_and_fifteenth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
