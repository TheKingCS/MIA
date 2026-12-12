"""A workshop setup sweep (2026-12-12): forty questions on setting up a woodshop, its tools, dust, power, safety and jigs through whole turns; thirty-four had gone to the model, the tools to buy first got the deals tool's "nothing found", and soundproofing put up a brand-voice card.

What it does: checks each now reaches its own answer in core/craft_rules.py (`WORKSHOP`, checked first; a first
bench and storing lumber stay the older rows'), that the deals tool no longer takes every "should I buy", that a
question about soundproofing never sets a brand record, that the electrical answer sends the panel to a licensed
electrician, and that the broad words stay narrow (lighting a workshop for filming is the content row's).
How: `_own_tool_for` for the route, `craft_rule` for the answers, `maker_said.route_for` for the records.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.maker_said import route_for  # noqa: E402

WORKSHOP = {
    'how do I set up a small woodshop?': 'A small woodshop: a solid workb',
    'what tools should I buy first for woodworking?': 'First woodworking tools: a tape',
    'what is the best first power tool?': 'First woodworking tools: a tape',
    'do I need a table saw?': 'Table saw or bandsaw: a table s',
    'table saw or bandsaw first?': 'Table saw or bandsaw: a table s',
    'how do I set up dust collection?': 'Setting up dust collection: a c',
    'what size dust collector do I need?': 'Sizing a dust collector: a sing',
    'is a shop vac enough for dust collection?': 'A shop vac for dust: enough for',
    'how do I cool my workshop in summer?': 'Cooling a shop in summer: insul',
    'how do I wire my workshop?': 'Wiring a workshop: a subpanel w',
    'how many outlets should a workshop have?': 'Wiring a workshop: a subpanel w',
    'how do I light my workshop?': 'Lighting a workshop: bright, ev',
    'what is the best floor for a workshop?': 'A workshop floor: sealed concre',
    'how do I make my workbench?': 'A first workbench: a thick, fla',
    'how tall should a workbench be?': 'Workbench height: for hand-tool',
    'how do I organize my workshop?': 'Organizing a workshop: work zon',
    'how do I store lumber?': 'Storing lumber: flat and well s',
    'how do I build a lumber rack?': 'A lumber rack: 2x4 uprights bol',
    'how do I store clamps?': 'Storing clamps: on the wall nea',
    'how do I make a french cleat wall?': 'A French cleat wall: rip plywoo',
    'how do I soundproof my workshop?': 'Soundproofing a workshop: mass ',
    'how do I control humidity in my shop?': 'Shop humidity: aim for 35 to 55',
    'how do I set up a shop in a garage?': 'A shop in a garage: everything ',
    'how do I make a mobile base?': 'A mobile base: a frame of 2x4s ',
    'what fire extinguisher should I have in the shop?': 'Fire in the shop: an ABC fire e',
    'how do I keep the shop safe from fire?': 'Fire in the shop: an ABC fire e',
    'what safety gear do I need in the shop?': 'Safety gear in the shop: safety',
    'what hearing protection should I use?': 'Safety gear in the shop: safety',
    'what respirator do I need for woodworking?': 'Safety gear in the shop: safety',
    'how do I set up a finishing room?': 'A finishing area: clean and awa',
    'how do I make a router table?': 'A router table: a flat top (two',
    'how do I make a crosscut sled?': 'A crosscut sled: a flat plywood',
    'how do I build an outfeed table?': 'An outfeed table: level with or',
    'how do I tune up a table saw?': 'Tuning a table saw (power unplu',
    'how do I align a table saw blade?': 'Tuning a table saw (power unplu',
    'how do I set up a bandsaw?': 'Setting up a bandsaw (unplugged',
    'how do I change a bandsaw blade?': 'Changing a bandsaw blade (unplu',
    'how do I choose a table saw blade?': 'A table saw blade: a 40- to 50-',
}


@pytest.mark.parametrize("question", sorted(WORKSHOP))
def test_each_workshop_question_reaches_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(WORKSHOP[question])


def test_the_deals_tool_no_longer_takes_every_should_i_buy():
    from core.assistant_actions import AssistantActionRegistry
    from core.assistant_requirement_actions import register_requirement_actions

    registry = AssistantActionRegistry()
    register_requirement_actions(registry)
    phrases = registry._actions["what_is_worth_buying"].trigger_phrases
    assert "should i buy" not in phrases and "should i buy it" in phrases


def test_soundproofing_sets_no_brand_record():
    assert route_for("how do I soundproof my workshop?") is None


def test_the_wiring_answer_sends_the_panel_to_an_electrician():
    assert "licensed electrician" in craft_rules.craft_rule(None, "how do I wire my workshop?")


def test_lighting_for_filming_is_not_the_workshop_light_row():
    assert not (craft_rules.craft_rule(None, "how do I light my workshop for filming?") or "").startswith("Lighting a workshop")
