"""The fifty-eighth mixed day sweep: fermenting, curing, smoking and drying troubles said as they are.

What it is: the tests for a fifty-eighth mixed sweep (2026-12-15), in which 21 of 30 food-preserving troubles said as
statements ("the sauerkraut is slimy", "the jerky came out wet", "the hard cider stopped fermenting") went to the
model, twelve of them with an answer kitchen_making or woods_rules already had.
What it does: checks that each trouble has a route and its answer (new rows in core/kitchen_making.py for wet jerky,
bitter smoked meat, a gray cure, bursting casings, sour kefir, a stuck ferment, flat homebrew and moldy dried food;
the ferment row no longer takes fermented pickles from the soft-pickle row, and the jerky and smoker rows hear "too
tough" and "won't hold temperature"); that wet jerky is held to 160 F; and that nearby everyday sentences aren't
routed. "The wine smells like rotten eggs" meets first_aid_floor's gas leak answer, a question for Zac.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import kitchen_making, woods_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"making_food": lambda w: kitchen_making.making_food(None, w), "woods_rule": lambda w: woods_rules.woods_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the sauerkraut is slimy': ('making_food', 'Sauerkraut gone wrong (the Nat'),
    "there's white film on my pickles": ('making_food', 'A flat white film on a ferment'),
    'the kimchi is too salty': ('making_food', 'Too much salt: add more of eve'),
    'the fermented pickles are soft': ('making_food', 'Soft pickles, by the usual cau'),
    'the kombucha scoby is moldy': ('making_food', 'A black or fuzzy kombucha scob'),
    'the kefir is too sour': ('making_food', 'Kefir too sour: it fermented t'),
    'the jerky is too tough': ('making_food', 'Jerky too dry: it went too lon'),
    'the jerky came out wet': ('making_food', 'Jerky that came out wet: it is'),
    'the dried tomatoes got moldy': ('making_food', 'Dried tomatoes or other dried '),
    'the smoked meat tastes bitter': ('making_food', 'Smoked meat tasting bitter: di'),
    "the smoker won't hold temperature": ('making_food', 'Keeping a smoker steady: contr'),
    'the ham cure turned the meat gray': ('making_food', 'Cured meat turning gray instea'),
    'the sausage casings keep bursting': ('making_food', 'Sausage casings bursting: stuf'),
    'the sausage is crumbly': ('making_food', 'Dry, crumbly sausage: too litt'),
    "the cheese didn't set": ('making_food', "Cheese milk that won't curdle:"),
    'the hard cider stopped fermenting': ('making_food', 'Cider or wine that stopped fer'),
    'the beer is flat': ('making_food', 'Flat homebrew in bottles: give'),
    'the vinegar mother sank': ('making_food', 'A vinegar mother is the slimy,'),
    'the maple syrup is cloudy': ('woods_rule', 'Filtering maple syrup: filter '),
    "the dried beans won't soften": ('making_food', "Old beans that won't soften: b"),
    'the onions are sprouting in storage': ('making_food', 'Sprouting onions: still fine t'),
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the sauerkraut is ready',
    'the pickles are in the jar',
    'the kimchi is delicious',
    'the kefir is in the fridge',
    'the jerky is in the bag',
    'the smoked meat is done',
    'the smoker is hot',
    'the bacon is cooking',
    'the sausage is frying',
    'the cheese is aging',
    'the beer is cold',
    'the cider is pressed',
    'the maple syrup is in jars',
    'the beans are soaking',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_preserving_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_preserving_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_wet_jerky_is_held_to_a_safe_temperature():
    assert "160 F" in kitchen_making.making_food(None, "the jerky came out wet")


def test_fermented_pickles_that_are_soft_get_the_soft_pickle_answer():
    assert kitchen_making.making_food(None, "the fermented pickles are soft").startswith("Soft pickles")


def test_no_fifty_eighth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
