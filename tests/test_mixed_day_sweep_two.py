"""The second mixed day sweep: 30 more everyday questions from all over a homestead day, each to its own answer.

What it is: the tests for a second mixed sweep (2026-12-14), in which 15 of 30 questions went to the model.
What it does: checks each one has a route and the answer recorded (rows added to the season tables: pitch on clothes,
muddy boots, a clogged downspout, a loose fence post, seeds kept over winter, bread kept from going stale, a horse
that bites, a goat kept in milk; a bird feeder in craft_rules; older rows for a bottle calf, jerky in the oven, a
truck battery in winter, a grill grate and flies), that sap on a truck still gets the vehicle's answer and pitch on
clothes doesn't, and that cleaning boots with no mud stays off the muddy boots row.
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
from core.crop_growing import grow_rule  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402
from core.kitchen_sums import jerky_time  # noqa: E402
from core.land_rules import land_rule  # noqa: E402
from core.offgrid_rules import offgrid_rule  # noqa: E402

TOOLS = {"animal_facts": say, "craft_rule": craft_rule, "grow_rule": grow_rule, "equipment_rule": equipment_rule,
         "house_fix": house_fix, "making_food": making_food, "jerky_time": jerky_time, "land_rule": land_rule,
         "offgrid_rule": offgrid_rule}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'how do I store seeds over winter?': ('grow_rule', 'Keeping seeds over winter: cool'),
    'how do I keep bread from going stale?': ('making_food', 'Keeping bread from going stale:'),
    'how do I clean a chimney cap?': ('house_fix', 'Cleaning a chimney yourself: th'),
    'how do I fix a loose fence post?': ('land_rule', 'A loose fence post: dig around '),
    'what do I feed a bottle calf?': ('animal_facts', 'Bottle feeding a calf: colostru'),
    'how do I make a bird feeder?': ('craft_rule', 'A simple bird feeder: the easie'),
    'how do I clean muddy boots?': ('house_fix', 'Cleaning muddy boots: let the m'),
    'how do I stop a horse from biting?': ('animal_facts', "A horse that bites: often it's "),
    'how do I make jerky in the oven?': ('jerky_time', 'Jerky: slice the meat 1/4 inch '),
    'how do I unclog a gutter downspout?': ('house_fix', 'Unclogging a downspout: start a'),
    'how do I keep my truck battery charged in winter?': ('equipment_rule', 'A car battery and the cold: a b'),
    'how do I clean a rusty grill grate?': ('making_food', 'Cleaning a grill grate: heat it'),
    'how do I keep flies off my porch?': ('offgrid_rule', 'Keeping flies down: take away w'),
    'how do I get pine pitch off my clothes?': ('house_fix', 'Sap or pitch on clothes: scrape'),
    'how do I keep my milk goat in milk?': ('animal_facts', 'Keeping a goat in milk: milk he'),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_second_mixed_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


def test_sap_on_a_truck_is_the_vehicle_and_pitch_on_clothes_is_not():
    assert house_fix(SimpleNamespace(), "how do I get sap off my truck?").startswith("Sap off a vehicle")
    assert house_fix(SimpleNamespace(), "how do I get pine pitch off my jacket?").startswith("Sap or pitch on clothes")


def test_boots_with_no_mud_stay_off_the_muddy_boots_row():
    assert not (house_fix(SimpleNamespace(), "how do I clean leather boots?") or "").startswith("Cleaning muddy boots")
