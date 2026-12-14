"""The mixed day sweep: 30 everyday questions from all over a homestead day, each to its own answer, in code.

What it is: the tests for a mixed sweep (2026-12-14), in which 7 of 30 questions went to the model, "how do I get
sap off my hands?" got the answer for sap on a vehicle, and "how do I make a compost bin out of pallets?" got the
pallet's wood from the salvage parts.
What it does: checks each one has a route and the answer recorded (rows added to the season tables: kindling,
a hose's leaky connection, sap on hands, a cover crop for clay, a pallet compost bin, keeping knives sharp, telling
a fertile egg, trimming a goat's hooves; a leaky window on the older drafty window row); that sap on a truck keeps
the vehicle's answer; and that the pallet bin names heat-treated pallets.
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
from core.house_fixes import house_fix  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

TOOLS = {"animal_facts": say, "grow_rule": grow_rule, "equipment_rule": equipment_rule, "house_fix": house_fix,
         "woods_rule": woods_rule}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "what's the best way to split kindling?": ('woods_rule', 'Splitting kindling: straight-gr'),
    'how do I get sap off my hands?': ('house_fix', 'Sap off your hands: rub in a li'),
    'how do I fix a leaky hose connection?': ('house_fix', 'A leaky hose connection: the us'),
    "what's a good cover crop for clay soil?": ('grow_rule', 'Cover crops for clay soil: deep'),
    'how do I keep my knives sharp?': ('equipment_rule', 'Keeping knives sharp: hone them'),
    'how do I tell if eggs are fertile?': ('animal_facts', 'Telling a fertile egg: crack it'),
    'how do I make a compost bin out of pallets?': ('grow_rule', 'A compost bin from pallets: fou'),
    "how do I trim a goat's hooves?": ('animal_facts', "Trimming a goat's hooves: on a "),
    'how do I seal a leaky window?': ('house_fix', 'A drafty window: feel for the a'),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_mixed_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


def test_sap_on_a_truck_keeps_the_vehicle_answer():
    assert house_fix(SimpleNamespace(), "how do I get sap off my truck?").startswith("Sap off a vehicle")


def test_the_pallet_bin_names_heat_treated_pallets():
    assert "HT" in grow_rule(SimpleNamespace(), "how do I make a compost bin out of pallets?")


def test_how_often_to_trim_hooves_keeps_its_older_answer():
    assert say(SimpleNamespace(), "how often should I trim goat hooves?").startswith("Hoof trimming: about every")
