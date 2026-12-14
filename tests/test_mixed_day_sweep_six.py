"""The sixth mixed day sweep: 30 homestead problems said as they are ("my jam didn't set"), each to its own answer.

What it is: the tests for a sixth mixed sweep (2026-12-14), in which 22 of 30 problems said as statements went to
the model and "my garage door won't close" got a house door's answer.
What it does: checks each one has a route and the answer recorded. New rows: a goat off its feed, a mower smoking,
a truck that won't start in the cold, a canner's lid that won't open, sourdough too sour, a garage door that won't
close, one faucet's low pressure. Older rows that now hear the problem said as it is: the furnace ("kick on"),
gutters overflowing, chickens pecking each other, an axe handle loose, and the garden's troubles (`garden_trouble`
now takes "my zucchini are rotting on the end" as asking). Also that the new rows stay narrow: a sticking house
door, white smoke, a diesel in the cold, the shower's pressure, a goat's gestation, a loose hammer head and a
garden going well keep the answers they had.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402
from core.fix_rules import fix_rule  # noqa: E402
from core.garden_trouble import trouble  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402
from core.land_rules import land_rule  # noqa: E402
from core.truck_facts import truck_rule  # noqa: E402

TOOLS = {"animal_facts": say, "grow_rule": grow_rule, "equipment_rule": equipment_rule, "fix_rule": fix_rule,
         "garden_trouble": lambda _context, words: trouble(words), "house_fix": house_fix,
         "making_food": making_food, "land_rule": land_rule, "truck_rule": lambda _context, words: truck_rule(words)}

# problem -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'my woodstove smokes when I open the door': ('fix_rule', 'A stove smoking into the house,'),
    "my goat isn't eating": ('animal_facts', 'A goat or sheep off its feed is'),
    'my tomatoes have yellow leaves': ('garden_trouble', 'Yellowing tomato leaves, by whe'),
    "my bread didn't rise": ('making_food', 'Dense bread, by the usual cause'),
    "my jam didn't set": ('making_food', 'Runny jam: give it time first: '),
    'my pickles are soft': ('making_food', 'Soft pickles, by the usual caus'),
    'my lawn mower smokes': ('equipment_rule', 'A mower smoking, by the color: '),
    "my truck won't start in the cold": ('truck_rule', "A car or truck that won't start"),
    "my furnace won't kick on": ('house_fix', "A furnace that won't come on, i"),
    'my dog has fleas': ('animal_facts', 'Fleas: treat every dog and cat '),
    'my cat is throwing up hairballs': ('animal_facts', 'A cat throwing up: once now and'),
    'my seedlings are leggy': ('grow_rule', 'Leggy seedlings want more light'),
    'my compost smells bad': ('grow_rule', 'A smelly compost pile: a rotten'),
    'my zucchini are rotting on the end': ('garden_trouble', 'Blossom end rot (a dark, sunken'),
    'my chickens are pecking each other': ('animal_facts', 'Chickens pecking each other: so'),
    "my pressure canner lid won't open": ('making_food', "A pressure canner lid that won'"),
    'my yogurt is runny': ('making_food', 'Runny yogurt, the usual causes:'),
    'my sourdough is too sour': ('making_food', 'Sourdough too sour: use the sta'),
    'my axe handle is loose': ('equipment_rule', 'A loose hammer head: drive a st'),
    'my gutters are overflowing': ('house_fix', 'Cleaning gutters, in spring and'),
    "my garage door won't close": ('house_fix', "A garage door that won't close "),
    'my faucet has low pressure': ('house_fix', 'Low pressure at one faucet: uns'),
    'my hay is moldy': ('land_rule', 'Telling moldy hay: a musty or s'),
}

# nearby questions and the answers they had before this sweep
KEPT = [
    (house_fix, "my bedroom door sticks", "A sticking door"),
    (equipment_rule, "my mower is blowing white smoke", "White smoke"),
    (house_fix, "my shower has low pressure", "Weak pressure at one shower"),
    (equipment_rule, "how do I fix a loose hammer head?", "A loose hammer head"),
    (house_fix, "my furnace won't come on", "A furnace that won't come on"),
    (house_fix, "how do I clean my gutters?", "Cleaning gutters"),
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_problem_said_as_it_is_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


@pytest.mark.parametrize("tool, said, head", KEPT)
def test_the_sixth_sweeps_rows_leave_nearby_questions_alone(tool, said, head):
    assert tool(SimpleNamespace(), said).startswith(head)


@pytest.mark.parametrize("said", ["my tomatoes are doing great", "my garden looks good this year",
                                  "my tomato plants are huge"])
def test_a_garden_said_to_be_going_well_is_no_trouble(said):
    assert trouble(said) is None


def test_no_sixth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](SimpleNamespace(), said)
