"""A natural building sweep (2026-12-12): forty log cabin, cob, straw bale, earth and timber frame questions through whole turns; thirty-four had gone to the model, and "what is the cob mix ratio?" got the two-stroke fuel mix.

What it does: checks each now reaches its own answer in core/shop_facts.py's `NATURAL` (log cabins, drying, notching,
chinking, peeling and hewing logs; cob, straw bale, earthbag, adobe, rammed earth, cordwood and earth-sheltered
houses; lime and earthen plaster; timber frames, mortise and tenon, pegging; sod roofs, shakes, thatch; pole barn
posts; a rocket mass heater, a cob oven, an earthen floor, wattle and daub); that the rocket mass heater says it
needs a CO alarm and an inspector's or insurer's okay, lime says it's caustic, and a house to live in names the
permit; and that a chainsaw's fuel mix and a rocket stove keep their own answers.
How: `_own_tool_for` for the route, `shop_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.shop_facts import shop_rule  # noqa: E402

ROUTED = {
    'how do I build a log cabin?': 'A log cabin, in outline',
    'how long do logs need to dry before building a cabin?': 'Logs for a cabin',
    'what is the best wood for a log cabin?': 'Woods for a log cabin',
    'how do I notch logs?': 'Notching logs',
    'what is a saddle notch?': 'Notching logs',
    'how do I chink a log cabin?': 'Chinking a log cabin',
    'how do I peel logs?': 'Peeling logs',
    'how do I build a cob house?': 'A cob house',
    'what is the cob mix ratio?': 'Cob',
    'how do I make cob?': 'Cob',
    'how do I build a straw bale house?': 'A straw bale house',
    'how do I plaster straw bale walls?': 'Plastering straw bale walls',
    'what is lime plaster?': 'Lime plaster',
    'how do I make lime plaster?': 'Lime plaster',
    'how do I make earthen plaster?': 'Earthen (clay) plaster',
    'how do I build an earth bag house?': 'An earthbag building',
    'what is rammed earth?': 'Rammed earth',
    'how do I make adobe bricks?': 'Adobe bricks',
    'how do I build a timber frame?': 'A timber frame',
    'what is a mortise and tenon joint?': 'A mortise and tenon',
    'how do I peg a timber frame?': 'Pegging a timber frame',
    'how do I build a cordwood wall?': 'Cordwood masonry',
    'what is cordwood masonry?': 'Cordwood masonry',
    'how do I build a sod roof?': 'A living (sod) roof',
    'how do I build a living roof?': 'A living (sod) roof',
    'how do I make wooden shingles?': 'Making shakes and shingles',
    'how do I split shakes?': 'Making shakes and shingles',
    'how deep do pole barn posts go?': 'Pole barn posts',
    'how do I build an earth sheltered house?': 'An earth-sheltered house',
    'how do I build a rocket mass heater?': 'A rocket mass heater',
    'how do I build a cob oven?': 'A cob oven',
    'how do I make an earthen floor?': 'An earthen floor',
    'how do I seal an earthen floor?': 'An earthen floor',
    'what is wattle and daub?': 'Wattle and daub',
    'how do I build a thatched roof?': 'A thatched roof',
    'how do I hew a log?': 'Hewing a log',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_natural_building_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("shop_rule", True)
    assert shop_rule(said).startswith(ROUTED[said])


def test_the_mass_heater_needs_a_co_alarm_lime_is_caustic_and_a_house_names_its_permit():
    heater = shop_rule("how do I build a rocket mass heater?")
    assert "CO alarm" in heater and "insurer" in heater
    assert "caustic" in shop_rule("how do I make lime plaster?")
    assert "permit" in shop_rule("how do I build a log cabin?")
    assert "$" not in "".join(shop_rule(q) for q in ROUTED)


def test_a_chainsaws_fuel_mix_and_a_rocket_stove_keep_their_own_answers():
    assert _own_tool_for(SimpleNamespace(), "what is the mix ratio for my chainsaw?") != ("shop_rule", True)
    assert _own_tool_for(SimpleNamespace(), "how do I build a rocket stove?") != ("shop_rule", True)
