"""The third mixed day sweep: 30 more everyday questions from all over a homestead day, each to its own answer.

What it is: the tests for a third mixed sweep (2026-12-14), in which 18 of 30 questions went to the model.
What it does: checks each one has a route and the answer recorded (new rows: burrs in a coat, a dirty trough, barn
cats, tools kept from rust, a fleece washed, a bow saw, a shelf, a wobbly table, the stove's glass, stains on work
clothes, leveling a shed, storing honey, a propane tank in the cold; older rows for a pocket
knife, candle wax, warm feet, rusty cast iron and the fridge's coils), and that the new rows stay narrow: rust taken off tools, an oil
stain on the driveway, storing propane and honey in the hive keep their own answers.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.craft_rules import craft_rule  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402
from core.offgrid_rules import offgrid_rule  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

TOOLS = {"animal_facts": say, "craft_rule": craft_rule, "equipment_rule": equipment_rule, "house_fix": house_fix,
         "making_food": making_food, "offgrid_rule": offgrid_rule, "woods_rule": woods_rule}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "how do I get burrs out of my dog's fur?": ('animal_facts', 'Burrs out of a coat: work a lit'),
    'how do I keep my tools from rusting in the shed?': ('equipment_rule', 'Keeping tools from rusting: wip'),
    'how do I clean a dirty sheep fleece?': ('craft_rule', 'Washing a raw fleece: skirt it '),
    'how do I sharpen a pocket knife?': ('woods_rule', 'Sharpening a knife on a stone: '),
    'how do I get candle wax off a tablecloth?': ('house_fix', 'Candle wax off fabric: let it h'),
    'how do I fix a wobbly table?': ('house_fix', 'A wobbly table: first see wheth'),
    'how do I keep my woodstove glass clean?': ('house_fix', 'Woodstove glass: clean it cold '),
    'how do I clean a dirty water trough?': ('animal_facts', 'Cleaning a water trough: tip or'),
    'how do I keep my feet warm in the cold?': ('offgrid_rule', 'Keeping feet warm: wool or synt'),
    'how do I make a bow saw?': ('craft_rule', 'Making a bow saw (a frame saw):'),
    'how do I store honey?': ('making_food', 'Storing honey: tightly closed, '),
    "how do I clean an old cast iron skillet that's rusty?": ('making_food', 'Rusty cast iron: scrub the rust'),
    'how do I make a simple shelf?': ('craft_rule', 'A simple wall shelf: a board (1'),
    'how do I get stains out of a work shirt?': ('house_fix', 'Stains out of work clothes, by '),
    'how do I keep my propane tank from freezing?': ('offgrid_rule', 'A propane tank in the cold: pro'),
    'how do I level a shed?': ('house_fix', 'Leveling a shed: find the low c'),
    'how do I clean the coils on my fridge?': ('house_fix', 'Cleaning fridge coils, once or t'),
    'how do I keep the barn cats healthy?': ('animal_facts', 'Keeping barn cats healthy: spay'),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_third_mixed_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


def test_the_new_rows_stay_narrow():
    assert not (equipment_rule(SimpleNamespace(), "how do I get rust off my tools?") or "").startswith("Keeping tools")
    assert not (house_fix(SimpleNamespace(), "how do I get an oil stain off the driveway?") or "").startswith("Stains out")
    assert not (offgrid_rule(SimpleNamespace(), "how do I store propane tanks?") or "").startswith("A propane tank in")
    assert not (making_food(SimpleNamespace(), "how much honey should I leave in the hive?") or "").startswith("Storing honey")
