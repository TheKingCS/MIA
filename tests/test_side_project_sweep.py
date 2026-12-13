"""The homestead side-project sweep: maple sugaring, growing mushrooms and nut trees answered in code.

What it is: the tests for a side-project sweep (2026-12-13), in which 8 of 30 everyday questions about tapping maples,
growing mushrooms and planting nut trees went to the model, and "why is my maple syrup cloudy?" got the sap sums.
What it does: checks each question the rule tables answer has a route to its tool and the answer recorded
(woods_rules' `SUGARBUSH` and tapping rows, making_facts' mushroom rows, land_rules' nut rows), that cloudy syrup gets
the filtering answer while cloudy sap keeps its own, and that a maple's size goes by the same diameters as the tap
sums.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.land_rules import land_rule  # noqa: E402
from core.making_facts import making_rule  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

TOOLS = {"woods_rule": woods_rule, "land_rule": land_rule, "making_rule": lambda c, w: making_rule(w)}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'how do I tap maple trees?': ('woods_rule', 'Tapping a maple: when nights fr'),
    'how big does a maple tree need to be to tap?': ('woods_rule', 'A maple is big enough to tap at'),
    'how do I boil sap into syrup?': ('woods_rule', 'Boiling down sap: outdoors, in '),
    'how do I know when maple syrup is done?': ('woods_rule', 'Maple syrup is done at 7 F abov'),
    'how long does sap keep before boiling?': ('woods_rule', 'Keeping maple sap: it spoils li'),
    'can I tap other trees besides sugar maple?': ('woods_rule', 'Other trees to tap: any maple ('),
    'how do I store maple syrup?': ('woods_rule', 'Canning maple syrup: heat the f'),
    'why is my maple syrup cloudy?': ('woods_rule', 'Filtering maple syrup: filter i'),
    'how do I grow shiitake on logs?': ('making_rule', 'Mushrooms on logs (shiitake the'),
    'what wood is best for shiitake logs?': ('making_rule', 'Mushrooms on logs (shiitake the'),
    'how long until shiitake logs fruit?': ('making_rule', 'Mushrooms on logs (shiitake the'),
    'how do I pasteurize straw for mushrooms?': ('making_rule', 'Pasteurizing straw for mushroom'),
    'how do I make a mushroom grow bag?': ('making_rule', 'A mushroom grow bag: a filter-p'),
    "how do I grow lion's mane?": ('making_rule', "Lion's mane: on supplemented ha"),
    'can I grow mushrooms in my basement?': ('making_rule', 'Mushrooms in a basement: yes, a'),
    'how do I grow wine cap mushrooms?': ('making_rule', 'A wine cap mushroom bed: in spr'),
    'how do I plant walnut trees?': ('land_rule', 'Planting walnut trees: black wa'),
    'how long until a pecan tree produces nuts?': ('land_rule', 'A pecan tree takes about 6 to 1'),
    'how do I grow hazelnuts?': ('land_rule', 'Growing hazelnuts: shrubs 10 to'),
    'how do I harvest black walnuts?': ('land_rule', 'Harvesting black walnuts: gathe'),
    'how do I crack black walnuts?': ('woods_rule', 'Black walnuts: gather them when'),
    'how do I grow chestnuts?': ('land_rule', 'Growing chestnuts: Chinese and '),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_side_project_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


def test_cloudy_syrup_gets_the_filter_and_cloudy_sap_keeps_its_own():
    assert woods_rule(SimpleNamespace(), "why is my maple syrup cloudy?").startswith("Filtering maple syrup")
    assert woods_rule(SimpleNamespace(), "my sap is cloudy, is it ok?").startswith("Keeping maple sap")


def test_a_maples_size_to_tap_agrees_with_the_tap_sums():
    from core.maple_syrup import TAPS_BY_DIAMETER
    said = woods_rule(SimpleNamespace(), "how big does a maple tree need to be to tap?")
    assert "10 in across" in said and "18 to 24 in two" in said
    assert TAPS_BY_DIAMETER[0] == (9, 0) and TAPS_BY_DIAMETER[1] == (17, 1)


def test_planting_walnuts_warns_of_juglone_and_basement_mushrooms_of_spores():
    assert "juglone" in land_rule(SimpleNamespace(), "how do I plant walnut trees?")
    assert "spores" in making_rule("can I grow mushrooms in my basement?")
