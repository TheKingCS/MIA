"""The third water sweep: a home's well, tank, filters, rain barrels and drinking water, answered in code.

What it is: the tests for a water sweep (2026-12-14), in which 12 of 30 everyday questions about the water at home
went to the model, a waterlogged pressure tank got the answer for a well with no water, and "how often should I
change my water filter?" got the garden bed's watering schedule.
What it does: checks each one has a route and the answer recorded (water_system's `WELL_THREE` and older rows); that
a waterlogged tank is no longer home_trouble's no-water emergency while a well pump that quit still is; and that
the bleach answer gives both strengths' drops and says it doesn't remove chemicals.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import home_trouble  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.offgrid_rules import offgrid_rule  # noqa: E402
from core.water_system import water_rule  # noqa: E402

TOOLS = {"water_rule": lambda _c, said: water_rule(said), "offgrid_rule": offgrid_rule}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'how do I keep rain barrel water from going stagnant?': ('water_rule', 'Keeping rain barrel water fresh'),
    'how much bleach do I add to water to make it drinkable?': ('water_rule', 'Making water safe with bleach ('),
    "how do I fix a pressure tank that's waterlogged?": ('water_rule', 'A waterlogged pressure tank (th'),
    'how do I build a spring box?': ('water_rule', 'Building a spring box: dig back'),
    'how often should I change my water filter?': ('water_rule', 'Changing water filters: a sedim'),
    'is hard water bad for you?': ('offgrid_rule', 'Hard water (calcium and magnesi'),
    'how do I install a water softener?': ('offgrid_rule', 'Hard water (calcium and magnesi'),
    'why is my water cloudy?': ('water_rule', 'Cloudy water: fill a clear glas'),
    'how do I know if my well is contaminated?': ('water_rule', 'Knowing whether a well is conta'),
    'how much water does a family use a day?': ('water_rule', 'How much water a household uses'),
    'how do I winterize a well pump house?': ('water_rule', 'Keeping a pump house from freez'),
    'can I drink water from a hand pump?': ('water_rule', 'Water from a hand pump is only '),
    "how do I check my well's water level?": ('water_rule', "Checking a well's water level: "),
    'what is a sand point well?': ('water_rule', 'A sand point (driven) well is a'),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_water_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


def test_a_waterlogged_tank_is_no_emergency_but_a_quit_pump_still_is():
    assert home_trouble.reply("how do I fix a pressure tank that's waterlogged?") is None
    assert home_trouble.reply("my well pump quit and we have no water")


def test_the_bleach_answer_gives_both_strengths_and_its_limit():
    said = water_rule("how much bleach do I add to water to make it drinkable?")
    assert "8 drops" in said and "6 drops" in said and "chemicals" in said


def test_a_well_or_cistern_and_a_said_amount_stay_off_the_drinking_water_bleach_row():
    for said in ("how much bleach to disinfect my well?", "how much bleach to disinfect a cistern?"):
        assert not (water_rule(said) or "").startswith("Making water safe with bleach")
    assert _own_tool_for(SimpleNamespace(), "how much bleach for 5 gallons of water?") == ("bleach_for_water", True)
