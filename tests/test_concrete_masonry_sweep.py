"""A concrete and masonry sweep (2026-12-12): forty concrete, block, brick, stone and paver questions through whole turns; thirty-four had gone to the model.

What it does: checks each now reaches its own answer in core/shop_facts.py, `CONCRETE` first (mixing, the mix and
mortar ratios, rebar, footings and the frost line, finishing, when to walk on it, cracking and control joints, cold
weather, crack and floor repair, laying block, mortar, repointing, stone walls, pavers, sealing and staining, bagged
brands and yield, cement against concrete, forms, countertops, hydraulic cement, a wet block wall, a shed pad, a hot
tub pad), then its older cure, slab, post, retaining-wall and French-drain rows; that mixing and mortar warn wet
concrete and lime burn skin, and that footings go by the local frost line and code.
How: `_own_tool_for` for the route, `shop_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.shop_facts import shop_rule  # noqa: E402

ROUTED = {
    'how do I mix concrete?': 'Mixing concrete',
    'what is the ratio for concrete?': 'A concrete mix from scratch',
    'how long does concrete take to cure?': 'Concrete',
    'how do I pour a concrete slab?': 'Pouring a concrete slab, in ou',
    'how thick should a concrete slab be?': "A slab's thickness",
    'do I need rebar in a slab?': 'Reinforcing a slab',
    'how do I set a fence post in concrete?': 'Setting a fence post in concre',
    'how do I pour concrete footings?': 'Footings',
    'how deep should footings be?': 'Footings',
    'what is the frost line?': 'The frost line is how ',
    'how do I finish concrete?': 'Finishing concrete',
    'when can I walk on new concrete?': 'New concrete',
    'how do I keep concrete from cracking?': 'Keeping concrete from ',
    'what are control joints?': 'Keeping concrete from ',
    'how do I pour concrete in cold weather?': 'Pouring concrete in cold weath',
    'how do I fix a crack in concrete?': 'Fixing concrete cracks',
    'how do I patch a concrete floor?': 'Fixing concrete cracks',
    'how do I lay concrete blocks?': 'Laying concrete block',
    'how do I mix mortar?': 'Mortar',
    'what is the mortar ratio?': 'Mortar',
    'how do I repoint brick?': 'Repointing brick',
    'how do I build a stone wall?': 'A dry-stacked stone wall',
    'how do I build a retaining wall?': 'A retaining wall',
    'how do I lay pavers?': 'Laying pavers',
    'what base goes under pavers?': 'Laying pavers',
    'how do I seal concrete?': 'Sealing concrete',
    'how do I stain concrete?': 'Staining concrete',
    'what is quikrete vs sakrete?': 'Quikrete and Sakrete a',
    'how much does a bag of concrete cover?': "A bag of concrete's yield",
    'how many bags of concrete for a post?': 'A post hole about thre',
    'what is the difference between cement and concrete?': 'Cement is the powder (',
    'how do I build concrete forms?': 'Concrete forms',
    'how do I make a concrete countertop?': 'A concrete countertop',
    'what is hydraulic cement?': 'Hydraulic cement sets ',
    'how do I waterproof a block wall?': 'Waterproofing a block wall',
    'how do I build a dry stack stone wall?': 'A dry-stacked stone wall',
    'what is a french drain?': 'A French drain',
    'how do I level ground for a shed?': 'A shed pad',
    'what is gravel pad for a shed?': 'A shed pad',
    'how do I pour a concrete pad for a hot tub?': "A hot tub's pad",
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_concrete_and_masonry_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("shop_rule", True)
    assert shop_rule(said).startswith(ROUTED[said])


def test_wet_concrete_and_mortar_warn_of_burns_and_footings_follow_the_local_code():
    assert "burns skin" in shop_rule("how do I mix concrete?")
    assert "lime burns" in shop_rule("how do I mix mortar?")
    footing = shop_rule("how do I pour concrete footings?")
    assert "frost line" in footing and "building office" in footing
    assert "$" not in "".join(shop_rule(q) for q in ROUTED)


def test_how_much_concrete_for_a_slab_stays_with_the_sums():
    assert _own_tool_for(SimpleNamespace(), "how much concrete for a 10 by 10 slab?") != ("shop_rule", True)
