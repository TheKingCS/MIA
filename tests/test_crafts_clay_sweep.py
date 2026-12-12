"""A crafts sweep (2026-12-12): forty clay, pottery, candle, basket, ink, paint, broom and folk-craft questions through whole turns; twenty-nine had gone to the model.

What it does: checks each now reaches its own answer in core/craft_rules.py (`CLAY`, checked first: finding and
processing wild clay, pinch and coil pots, grog, drying before firing, a pit kiln and how hot it gets, firing in a
wood stove, why a pot cracks, whether pit-fired clay is food safe, an ash glaze, cutting willow, baskets of vines, pine
needles and cattails, walnut ink, drawing charcoal, milk and natural paint, broomcorn and a broom, a burl bowl, a corn
husk doll and a clay soap dish; then the older candle, wick, paper, cordage, spoon, rug and beeswax-finish rows), and
that the fires keep the burn rules, the caustic ones their gloves and goggles, and wild clay isn't called food safe.
How: `_own_tool_for` for the route, `craft_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.craft_rules import craft_rule  # noqa: E402

ROUTED = {
    'how do I find clay on my land?': 'Finding clay: look where the g',
    'how do I process wild clay?': 'Processing wild clay: dry it c',
    'how do I make a pinch pot?': 'A pinch pot: roll a ball of cl',
    'how do I build a pit kiln?': 'A pit kiln: dig a pit 1 to 2 f',
    'how hot does a pit fire get?': 'A pit fire usually reaches abo',
    'can I fire pottery in a wood stove?': 'A wood stove can fire small, t',
    'why did my pot crack in the fire?': 'Pots crack or burst in a fire ',
    'how long should pottery dry before firing?': 'Drying before firing: until it',
    'is wild clay pottery food safe?': 'Pit-fired wild clay is fine fo',
    'how do I make a coil pot?': 'A coil pot: press out a flat b',
    'what is grog in clay?': "Grog is clay that's already be",
    'how do I make my own glaze from ash?': 'An ash glaze: sieve hardwood a',
    'how do I make beeswax candles?': 'Candles at home: beeswax (best',
    'how do I make tallow candles?': 'Candles at home: beeswax (best',
    'what wick size do I need for a candle?': "A candle's wick goes by the co",
    'how do I dip candles?': 'Candles at home: beeswax (best',
    'why does my candle tunnel?': 'Tunneling (burning straight do',
    'how do I make a rush light?': 'Rush lights: soft rush (Juncus',
    'how do I make an oil lamp?': 'An oil lamp from a jar: a glas',
    'how do I weave a basket from willow?': 'A willow basket: cut one-year ',
    'when do I harvest willow for baskets?': 'Willow for baskets is cut in w',
    'how do I make a basket from vines?': 'A vine basket: grapevine, hone',
    'how do I make a pine needle basket?': 'A pine needle basket: gather l',
    'how do I weave a basket from cattails?': 'A cattail basket: cut the leav',
    'how do I make cordage from plants?': 'Making cordage from plants: st',
    'how do I make paper from plants?': 'Making paper: tear scrap paper',
    'how do I make ink from walnuts?': 'Walnut ink: put black walnut h',
    'how do I make charcoal for drawing?': 'Drawing charcoal: peel straigh',
    'how do I make natural paint?': 'Natural paint is a pigment plu',
    'how do I make milk paint?': 'Milk paint: warm a quart of sk',
    'how do I make a broom?': 'A broom: soak dried broomcorn ',
    'how do I make a straw broom from broomcorn?': 'A broom: soak dried broomcorn ',
    'how do I grow broomcorn?': 'Broomcorn is a sorghum and gro',
    'how do I carve a wooden spoon?': 'Carving a spoon: green (fresh-',
    'how do I make a bowl from a burl?': 'A bowl from a burl: rough it o',
    'how do I make beeswax wood finish?': 'Spoon butter (board butter): 1',
    'how do I make a rag rug?': 'A rag rug, the easy way: cut o',
    'how do I braid a rug?': 'A braided rug: cut wool or cot',
    'how do I make a corn husk doll?': 'A corn husk doll: soak dried h',
    'how do I make a soap dish from clay?': 'A clay soap dish: roll a slab ',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_craft_question_reaches_its_own_answer(question):
    """Routed to craft_rule, and answered by its own row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rule(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ["how do I build a pit kiln?", "how do I make charcoal for drawing?"])
def test_an_open_fire_for_crafts_keeps_the_burn_rules(question):
    """A pit fire or a charcoal tin goes by the burn ban, with water and a shovel at hand."""
    answer = craft_rule(SimpleNamespace(), question)
    assert "burn ban" in answer and "water" in answer


@pytest.mark.parametrize("question", ["how do I make my own glaze from ash?", "how do I make milk paint?"])
def test_caustic_ash_and_lime_keep_their_gloves_and_goggles(question):
    """Wet wood ash and hydrated lime are caustic: both answers ask for gloves and goggles."""
    answer = craft_rule(SimpleNamespace(), question)
    assert "caustic" in answer and "gloves" in answer and "goggles" in answer


def test_wild_clay_pottery_is_never_called_food_safe():
    """Pit-fired wild clay is porous: the answer says not food safe for wet food, and never a lead glaze."""
    answer = craft_rule(SimpleNamespace(), "is wild clay pottery food safe?")
    assert "not food safe" in answer and "never a lead glaze" in answer


def test_a_clay_soap_dish_is_not_answered_with_lye_soap():
    """Before this sweep a clay soap dish got the cold-process soap answer; it now gets the clay one."""
    assert craft_rule(SimpleNamespace(), "how do I make a soap dish from clay?").startswith("A clay soap dish")
