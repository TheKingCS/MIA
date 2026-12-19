"""A hundred-and-ninety-ninth mixed day (2026-12-19): a day in the shop, where his things are.

What it is: sweep 199 found "where did I put the post hole digger?", "do I have any 3 inch screws?" and "how many
2x4s do I have?" going to the model, which can't see his inventory or workshop materials unless it picks the tool.
What it does: checks core/shop_said.find (an item's count and place, a material's amount in its unit, plurals and
sizes matched, nothing said when nothing of his matches) and the find_in_shop route with its gate. How: find() on
small stores made here, and `_own_tool_for` on the whole app's context with two records added and removed.
"""

from types import SimpleNamespace

import pytest

from core import shop_said


@pytest.fixture
def ctx():
    """A digger in the barn, a box of 2x4s and three-inch deck screws in the shop."""
    items = [SimpleNamespace(name="Post Hole Digger", quantity=1, category="tools", location="the barn", notes=""),
             SimpleNamespace(name="Drill", quantity=1, category="tools", location="", notes="")]
    mats = [SimpleNamespace(name="2x4 Stud", unit="boards", quantity_on_hand=14.0, location="the lumber rack",
                            notes=""),
            SimpleNamespace(name="Deck Screws", unit="lb", quantity_on_hand=2.5, location="", notes="3 inch")]
    return SimpleNamespace(inventory=SimpleNamespace(all_items=lambda: items),
                           materials=SimpleNamespace(all_materials=lambda: mats))


def test_where_a_thing_is_and_how_many(ctx):
    assert shop_said.find(ctx, "where did I put the post hole digger?") == "Post Hole Digger: 1, in the barn."
    assert shop_said.find(ctx, "where's my drill") == "Drill: 1, no place saved."
    assert shop_said.find(ctx, "how many 2x4s do I have") == "2x4 Stud: 14 boards on hand, in the lumber rack."
    assert shop_said.find(ctx, "do I have any 3 inch screws?") == "Deck Screws: 2.5 lb on hand."
    assert shop_said.find(ctx, "do we have any deck screws left") == "Deck Screws: 2.5 lb on hand."


def test_nothing_of_his_is_left_to_the_rest(ctx):
    assert shop_said.find(ctx, "do I have any eggs") is None
    assert shop_said.find(ctx, "where is my wife") is None
    assert shop_said.find(ctx, "do I have any 2 inch screws") is None
    assert shop_said.find(ctx, "I used 20 deck screws") is None


def test_the_route_and_its_gate():
    from core.assistant_turn import _own_tool_for
    from tests import live_model_check

    whole = live_model_check._build_context()
    item = whole.inventory.add_item("Quillmark Post Hole Digger", 1, "tools", "the quillmark shed")
    mat = whole.materials.add_material("Quillmark Deck Screws", unit="lb", quantity_on_hand=3, notes="3 inch")
    try:
        assert _own_tool_for(whole, "where did I put the quillmark post hole digger")[0] == "find_in_shop"
        assert _own_tool_for(whole, "do I have any 3 inch quillmark screws?")[0] == "find_in_shop"
        assert (_own_tool_for(whole, "where is the quillmarkzz wrench") or ("",))[0] != "find_in_shop"
    finally:
        whole.inventory.delete_item(item.item_id)
        whole.materials.delete_material(mat.material_id)
