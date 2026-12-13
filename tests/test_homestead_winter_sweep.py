"""The winter sweep: getting a homestead's house, machines, garden and stock through winter, in code.

What it is: the tests for a homestead winter sweep (2026-12-13), in which 13 of 30 everyday questions about winter on a
homestead went to the model.
What it does: checks each question answered by the house, machine, garden, off-grid and hay tools has a route to it
and the answer recorded (house_fixes' `WINTER_HOUSE`, equipment_rules' `WINTER_GEAR`, crop_growing's `GARDEN_SEASON`
rows), that a solar or household battery and ice dams on a roof stay off the new rows, and that the generator's
answer names carbon monoxide.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402
from core.homestead_sums import hay_needed  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402
from core.offgrid_rules import offgrid_rule  # noqa: E402

TOOLS = {"house_fix": house_fix, "equipment_rule": equipment_rule, "grow_rule": grow_rule,
         "offgrid_rule": offgrid_rule, "hay_needed": hay_needed}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'how do I winterize my house?': ('offgrid_rule', 'Winterizing the house: change t'),
    'how do I winterize a garden hose spigot?': ('offgrid_rule', 'Winterizing an outdoor faucet: '),
    'how do I winterize my lawn mower?': ('equipment_rule', 'Storing a mower or small engine'),
    'how much hay do I need for winter?': ('hay_needed', 'Hay for which animals? Like "ho'),
    'how do I keep a stock tank from freezing?': ('offgrid_rule', 'Keeping a stock tank from freez'),
    'how do I winterize my garden beds?': ('grow_rule', 'Putting the garden beds to bed:'),
    'should I cut back perennials in the fall?': ('grow_rule', 'Cutting back perennials in fall'),
    'how do I store a tiller for winter?': ('equipment_rule', 'Storing a mower or small engine'),
    'how do I winterize a camper?': ('equipment_rule', 'Winterizing a camper: drain the'),
    'how do I winterize a boat?': ('equipment_rule', 'Winterizing a boat: fill the ta'),
    'how do I keep my car battery from dying in the cold?': ('equipment_rule', 'A car battery and the cold: a b'),
    'how do I start a diesel in the cold?': ('equipment_rule', 'A diesel hard to start in the c'),
    'how do I insulate my windows cheaply?': ('house_fix', 'A drafty window: feel for the a'),
    'how do I stop drafts under doors?': ('house_fix', 'Drafts under a door: a door swe'),
    'how do I keep my generator ready for winter?': ('equipment_rule', 'Getting a generator ready for w'),
    'how do I store gasoline over winter?': ('offgrid_rule', 'Storing gasoline: in approved r'),
    'how do I protect rose bushes in winter?': ('grow_rule', 'Roses through winter: stop feed'),
    'how do I keep ice off my steps?': ('house_fix', 'Keeping ice off the steps: shov'),
    'is rock salt safe for concrete?': ('house_fix', 'Rock salt and concrete: salt it'),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_winter_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


def test_a_solar_battery_and_an_ice_dam_stay_off_the_new_rows():
    assert not (equipment_rule(SimpleNamespace(), "how do I store my solar batteries in winter?") or "").startswith("A car")
    assert not (house_fix(SimpleNamespace(), "how do I get rid of ice dams on my roof?") or "").startswith("Keeping ice")


def test_the_generators_winter_answer_names_carbon_monoxide():
    assert "carbon monoxide" in equipment_rule(SimpleNamespace(), "how do I keep my generator ready for winter?")
