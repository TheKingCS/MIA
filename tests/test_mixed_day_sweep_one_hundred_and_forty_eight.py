"""The hundred-and-forty-eighth mixed day sweep: baking troubles, said as they are.

What it is: the tests for a hundred-and-forty-eighth mixed sweep (2026-12-17), in which 12 of 30 baking sentences went
to the model ("the bread is burnt on the bottom", "the yeast didn't foam", "the cake is stuck to the pan"), three of
them with answers core/kitchen_making already had.
What it does: checks that each reaches its answer through a route of baking statements (gated on making_food), the
new rows (`BAKING_THREE`, last; a soggy pie bottom reusing the older answer through `_baking`), and that plain
statements and baking gone well aren't routed.
How: `_own_tool_for` picks the tool and `making_food` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the bread is burnt on the bottom': 'Burnt on the bottom: the pan t',
    'the dough is too dry': 'Dough too dry: add water a tab',
    'the cake is stuck to the pan': 'A cake stuck in the pan: let i',
    "the dough won't stretch": "Dough that won't stretch or sn",
    'the bread tastes too sour': 'Sourdough too sour: the starte',
    "the yeast didn't foam": "Yeast that didn't foam: the wa",
    'the brownies are cakey': 'Fudgy brownies: more fat and c',
    'the bottom of the pie is soggy': 'A soggy pie crust: blind bake ',
    'the bread has a big hole under the crust': 'A big hole under the crust (a ',
    'the cornbread is crumbly': 'Crumbly cornbread: too much co',
    'the rolls are too brown on top': 'Too brown on top before the in',
}

# plain statements and baking gone well: none routed here
NEARBY = ["the bread is in the oven", "the cake is delicious", "the bread is ready", "the pie is for Sunday",
          "the dough is rising", "the cookies are for the bake sale", "the cake is chocolate", "my bread has mold"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_baking_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert making_food(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_plain_baking_statements_are_never_given_a_baking_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "making_food"
