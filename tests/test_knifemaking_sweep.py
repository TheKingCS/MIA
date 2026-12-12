"""A knifemaking sweep (2026-12-12): forty questions on steel, heat treating, grinding, handles, sheaths and sharpening through whole turns; thirty-four had gone to the model, a kydex sheath got leather's answer and a knife without a forge got a forge's.

What it does: checks each now reaches its own answer in code (core/craft_rules.py's `KNIVES`, checked first;
hardening, tempering, a whetstone, the angle, an axe and a chisel stay the older rows' and lessons), that the quench
oil answer keeps its lid and never water, that the broad words stay narrow (a chipped or rusty mower blade and
sharpening a kitchen knife are no knifemaking rows), and that selling knives says to check his own laws.
How: `_own_tool_for` for the route, `craft_rule` for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

KNIVES = {
    'how do I make a knife from a file?': 'A knife from an old file: many ',
    'what steel is best for a knife?': 'Steel for a first knife: 1084 (',
    'what is 1084 steel?': '1084 is a simple high-carbon st',
    'how do I heat treat a knife?': 'Hardening a knife of carbon ste',
    'how do I harden a knife blade?': 'Hardening a knife of carbon ste',
    'what oil should I quench in?': 'Quench oil: for 1084 and other ',
    'how do I temper a knife?': 'Tempering hardened steel: right',
    'what temperature to temper a knife?': 'Tempering hardened steel: right',
    'how do I grind a bevel?': 'Grinding a bevel: scribe a cent',
    'what is a full flat grind?': 'A full flat grind tapers the bl',
    'what is a scandi grind?': 'A scandi grind is a single flat',
    'how do I make a knife handle?': 'A knife handle (full tang, scal',
    'how do I attach scales to a knife?': 'A knife handle (full tang, scal',
    'what are pins for a knife handle?': 'Handle pins: brass, nickel silv',
    'what wood is best for a knife handle?': 'Wood for a knife handle: dense,',
    'how do I make a hidden tang handle?': 'A hidden tang handle: a narrow ',
    'how do I make a guard for a knife?': 'A knife guard: a brass, nickel ',
    'how do I etch a knife?': 'Etching a knife: a stencil and ',
    "how do I put a maker's mark on a knife?": "A maker's mark on a knife: an e",
    'how do I use a strop?': 'Using a strop: leather glued to',
    'how do I sharpen a serrated knife?': 'Sharpening a serrated knife: a ',
    'how do I fix a chipped knife?': 'A chipped knife: grind the whol',
    'how do I remove rust from a knife?': 'Rust on a knife: light rust com',
    'how do I make a knife sheath from kydex?': 'A kydex sheath: heat a sheet (0',
    'what belt grinder should I buy?': 'A belt grinder for knives: a 2x',
    'can I make a knife without a forge?': 'A knife without a forge: stock ',
    'how do I normalize steel?': 'Normalizing steel: heat the bla',
    'what is decarb on a knife?': 'Decarb is a skin of steel that ',
    'how do I test if a blade is hard?': "Testing a blade's hardness: aft",
    'why did my blade warp in the quench?': 'A blade warping in the quench: ',
    'why did my blade crack in the quench?': 'A blade cracking in the quench:',
    'how do I make a damascus knife?': 'Damascus (pattern-welded) steel',
    'how do I price a handmade knife?': 'Pricing a handmade knife: steel',
    'can I sell knives I make?': 'Selling knives you make: allowe',
    'how do I make a kitchen knife?': 'A kitchen knife: thin stock (ab',
    'how thick should a knife be?': 'How thick a knife: kitchen kniv',
}


@pytest.mark.parametrize("question", sorted(KNIVES))
def test_each_knife_question_reaches_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(KNIVES[question])


def test_the_quench_oil_answer_keeps_its_lid_and_never_water():
    said = craft_rules.craft_rule(None, "what oil should I quench in?")
    assert "metal lid" in said and "never water" in said


@pytest.mark.parametrize("question", ["how do I fix a chipped mower blade?", "how do I get rust off a mower blade?",
                                      "how do I sharpen a kitchen knife?"])
def test_the_broad_words_are_no_knifemaking_rows(question):
    said = craft_rules.craft_rule(None, question) or ""
    assert not said.startswith(("A chipped knife", "Rust on a knife", "A kitchen knife: thin stock"))


def test_selling_knives_says_to_check_his_own_laws():
    assert "Check your own laws" in craft_rules.craft_rule(None, "can I sell knives I make?")
