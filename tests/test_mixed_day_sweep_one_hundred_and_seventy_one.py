"""A hundred-and-seventy-first mixed day (2026-12-18): everyday how-tos around the house and shop.

What it is: "how do I remove a stuck bolt", "clean a dirty grill", "get oil stains out of concrete", "re-caulk the
tub", "get wax out of a carpet" and "clean a smoky window on the wood stove" went to the model, four of them with an
answer already written. What it does: checks each is routed to the module that answers it, that oil on concrete gets
its own answer (not the clothes one) while oil on a shirt keeps the clothes one, and that a woodstove's "window"
reads as its glass. How: through `_own_tool_for` and core/house_fixes' `house_fix`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.house_fixes import house_fix


@pytest.mark.parametrize("said, tool", [("how do I remove a stuck bolt", "shop_rule"),
                                        ("how do I loosen a rusted lug nut", "shop_rule"),
                                        ("how do I clean a dirty grill", "making_food"),
                                        ("how do I get oil stains out of concrete", "house_fix"),
                                        ("how do I re-caulk the tub", "house_fix"),
                                        ("how do I get wax out of a carpet", "house_fix"),
                                        ("how do I clean a smoky window on the wood stove", "house_fix")])
def test_each_everyday_how_to_goes_to_the_module_that_answers_it(said, tool):
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)


@pytest.mark.parametrize("said, start", [("how do I get oil stains out of concrete", "Oil on concrete"),
                                         ("motor oil on the driveway", "Oil on concrete"),
                                         ("how do I get oil out of my shirt", "Grease or oil out of clothes"),
                                         ("how do I clean a smoky window on the wood stove", "Woodstove glass")])
def test_oil_on_concrete_and_the_stove_window_get_their_own_answers(said, start):
    assert house_fix(None, said).startswith(start)
