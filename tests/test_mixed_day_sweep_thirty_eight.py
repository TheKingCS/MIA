"""The thirty-eighth mixed day sweep: 30 pantry, freezer and food storage troubles said as they are.

What it is: the tests for a thirty-eighth mixed sweep (2026-12-14), in which 25 of 30 troubles with food kept and
stored, said as statements ("the jars lost their seal", "the freezer lost power", "the onions are sprouting"),
went to the model, nine of them with an answer in core/kitchen_making.py or core/house_fixes.py that no route reached.
What it does: checks each has a route and its answer: new FOOD_SAFE rows (a jar that lost its seal on the shelf, a
freezer without power, a floating egg, rancid oil, nuts or flour, sprouting onions, soft potatoes and apples, limp
vegetables, squash rotting in storage, old dried beans, bananas ripening fast, chewy dried food, stale coffee), the
dented can and pantry moth rows widened; that a seal lost on the shelf is never told to be reprocessed; and that
everyday kitchen and garden sentences ("are the potatoes soft yet", "the onions are sprouting in the garden")
aren't routed or answered as storage troubles.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import house_fixes, kitchen_making  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"making_food": lambda w: kitchen_making.making_food(None, w), "house_fix": lambda w: house_fixes.house_fix(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'there are bugs in the flour': ('making_food', 'Weevils in flour: throw out fl'),
    'the rice has weevils': ('making_food', 'Weevils in flour: throw out fl'),
    'the onions are sprouting': ('making_food', 'Sprouting onions: still fine t'),
    'the potatoes are soft': ('making_food', 'Soft potatoes: a little soft a'),
    'the meat has freezer burn': ('making_food', "Preventing freezer burn: it's "),
    'the freezer is frosting up': ('house_fix', 'A freezer frosting up: the doo'),
    'the bread is moldy': ('making_food', 'Moldy bread: throw out the who'),
    'the apples are going soft': ('making_food', 'Apples going soft: they keep b'),
    'the carrots are limp': ('making_food', "Limp vegetables: they've lost "),
    'the squash is rotting in storage': ('making_food', 'Squash rotting in storage: cur'),
    'the jars lost their seal': ('making_food', 'A jar that lost its seal on th'),
    'the brown sugar is hard': ('making_food', 'Brown sugar soft: an airtight '),
    'the flour smells off': ('making_food', 'Rancid oil, nuts or flour: a s'),
    'the oil smells rancid': ('making_food', 'Rancid oil, nuts or flour: a s'),
    'the eggs are floating': ('making_food', "An egg that floats: it's older"),
    'the cheese has mold': ('making_food', 'Mold on cheese: hard and semi-'),
    'the dried beans are old': ('making_food', "Old dried beans: they don't sp"),
    'the canned food is dented': ('making_food', 'Dented cans: a small dent on t'),
    'the bananas are ripening too fast': ('making_food', 'Bananas ripening too fast: sep'),
    'the lettuce is wilted': ('making_food', "Limp vegetables: they've lost "),
    'the herbs are wilting': ('making_food', "Limp vegetables: they've lost "),
    'the freezer lost power': ('making_food', 'A freezer without power: keep '),
    'the dehydrated food is chewy': ('making_food', "Chewy dehydrated food: it isn'"),
    'the pantry has moths': ('house_fix', 'Pantry moths: throw out anythi'),
    'the coffee is stale': ('making_food', 'Stale coffee: whole beans stay'),
}

# everyday sentences near the new routes, none a storage trouble
NEARBY = ["the potatoes are soft enough", "are the potatoes soft yet", "the onions are growing well",
          "the onions are sprouting in the garden", "the eggs are fresh", "the jars are on the shelf",
          "the freezer is full", "the apples are baked soft", "the carrots are in the fridge", "the coffee is ready",
          "the bananas are yellow", "the herbs are wilting in the garden", "the pantry is organized"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_food_storage_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_storage_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


@pytest.mark.parametrize("said", ["are the potatoes soft yet", "the apples are baked soft", "the onions are growing well",
                                  "the herbs are wilting in the garden"])
def test_cooking_or_the_garden_never_gets_a_storage_answer(said):
    answer = kitchen_making.making_food(None, said) or ""
    assert not answer.startswith(("Soft potatoes", "Apples going soft", "Sprouting onions", "Limp vegetables"))


def test_a_seal_lost_on_the_shelf_is_thrown_out_never_reprocessed():
    answer = kitchen_making.making_food(None, "the jars lost their seal")
    assert "throw it out" in answer and "botulism" in answer


def test_no_thirty_eighth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
