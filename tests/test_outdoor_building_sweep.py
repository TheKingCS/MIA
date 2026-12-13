"""An outdoor building sweep (2026-12-13): forty everyday questions on decks, sheds and outdoor building through whole turns; twenty-three had gone to the model.

What it does: checks each now reaches its own answer in core/shop_facts.py's `OUTDOOR` (a deck's ledger, wood,
staining, a rotten board, stairs, railings, leveling for a patio, a shed and its floor, a pergola, a walkway, a fire
pit, a carport, downspouts, a dry well, standing water, a ramp, a porch roof, screening a porch) or its older pavers
and shed foundation rows, and the asphalt driveway in core/house_fixes.py; that a brick path, leveling for a shed and
a trailer ramp keep their own answers, and that the railing height is said as the US code's with others differing.
How: `_own_tool_for` for the route, `shop_rule` or `house_fix` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402
from core.shop_facts import shop_rule  # noqa: E402

ROUTED = {
    'how do I attach a ledger board to my house?': "A deck's ledger is where most d",
    'what wood should I use for a deck?': 'Deck wood: pressure-treated pin',
    'how do I stain a deck?': 'Staining or sealing a deck: new',
    'how often should I seal my deck?': 'Staining or sealing a deck: new',
    'how do I fix a rotten deck board?': 'Replacing a rotten deck board: ',
    'how do I build deck stairs?': 'Deck stairs: measure the total ',
    'how high does a deck railing need to be?': 'A deck railing (guard): in the ',
    'how do I level ground for a patio?': 'Leveling ground for a patio: st',
    'how much gravel do I need under pavers?': 'Laying pavers: dig out about 7 ',
    'how do I build a shed?': 'Building a shed, in order: chec',
    'what foundation should I use for a shed?': 'A shed foundation, by size and ',
    'how do I build a shed floor?': 'A shed floor: treated 2x6 joist',
    'how do I build a pergola?': 'Building a pergola: 6x6 treated',
    'how do I build a walkway?': 'A walkway: mark it out (3 ft wi',
    'how do I build a fire pit?': 'A fire pit: check your local bu',
    'how do I build a carport?': 'A carport: a kit (metal, anchor',
    'how do I install a downspout extension?': 'Extending a downspout: the wate',
    'how do I build a dry well?': 'A dry well: call before you dig',
    'how do I fix standing water in my yard?': 'Standing water in a yard: find ',
    'how do I build a ramp?': 'A ramp: a slope of 1 in rise fo',
    'how do I build a porch roof?': 'A porch roof: it ties into the ',
    'how do I screen in a porch?': 'Screening in a porch: frame the',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_outdoor_building_question_gets_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("shop_rule", True)
    assert (shop_rule(question) or "").startswith(ROUTED[question])


def test_sealing_an_asphalt_driveway_is_the_house_answer():
    question = "how do I seal an asphalt driveway?"
    assert _own_tool_for(SimpleNamespace(), question) == ("house_fix", True)
    assert house_fix(None, question).startswith("Sealing an asphalt driveway")


def test_a_brick_path_shed_leveling_and_a_trailer_ramp_keep_their_own_answers():
    assert not (shop_rule("how do I lay a brick path?") or "").startswith("A walkway")
    assert not (shop_rule("how do I level ground for a shed?") or "").startswith("Leveling ground for a patio")
    assert not (shop_rule("how do I build a trailer ramp?") or "").startswith("A ramp:")


def test_the_railing_height_is_the_us_codes_and_says_others_differ():
    said = shop_rule("how high does a deck railing need to be?")
    assert "in the US" in said and "check yours" in said


def test_a_ledger_is_never_nailed_and_a_dry_well_calls_before_digging():
    assert "never nail it" in shop_rule("how do I attach a ledger board to my house?")
    assert "call before you dig" in shop_rule("how do I build a dry well?")
