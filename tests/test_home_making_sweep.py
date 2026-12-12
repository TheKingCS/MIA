"""A home-making sweep (2026-12-12): forty soap, candle, salve and home apothecary questions through whole turns; twenty-seven had gone to the model.

What it does: checks each now reaches core/craft_rules.py's `HOMEMADE` (or its older soap and wick rows) with its own
answer (hot-process and liquid soap, superfat, trace, lye from wood ash, soft and crumbly soap, oils for soap,
laundry soap from a bar, scenting soap, a wick's size and tunneling, infused oil, lotion, deodorant, a tincture,
beeswax wraps, shampoo bars, toothpaste, bath bombs, a poultice, herbal tea, drying herbs, an oil lamp, rush lights,
natural dyes, beeswax, tallow and dipped candles, soap molds, fire cider); that every soap answer using lye carries
its safety, that remedies say to ask a doctor first, that toothpaste says it has no fluoride, and that lotion needs a
preservative.
How: `_own_tool_for` for the route, `craft_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.craft_rules import craft_rule  # noqa: E402

ROUTED = {
    'how do I make hot process soap?': 'Hot-process soap: the',
    'what is superfat in soap?': 'Superfat is the',
    'what is trace in soap making?': 'Trace in soap',
    'how do I make lye from wood ash?': 'Lye from wood',
    'why is my soap soft?': 'Soft soap: too',
    'why is my soap crumbly?': 'Crumbly or cracked',
    'what oils are best for soap?': 'Oils for soap,',
    'how do I make liquid soap?': 'Liquid soap is',
    'how do I make laundry soap from bar soap?': 'Laundry soap from',
    'how do I add essential oils to soap?': 'Scenting soap with',
    'how do I choose a candle wick size?': "A candle's wick",
    'why does my candle tunnel?': 'Tunneling (burning straight',
    'how do I infuse oil with herbs?': 'Infusing oil with',
    'how do I make lotion?': 'Lotion: a water',
    'how do I make deodorant?': 'Deodorant: 3 tbsp',
    'how do I make a tincture?': 'A tincture: chopped',
    'how do I make beeswax wraps?': 'Beeswax wraps: 100%',
    'how do I make lye soap safely?': 'Making soap (cold',
    'how do I make shampoo bars?': 'A shampoo bar',
    'how do I make toothpaste?': 'Homemade toothpaste: about',
    'how do I make bath bombs?': 'Bath bombs: 1',
    'how do I make a poultice?': 'A poultice: herbs',
    'how do I make herbal tea blends?': 'Herbal tea blends:',
    'how do I dry herbs?': 'Drying herbs: cut',
    'how do I make an oil lamp?': 'An oil lamp',
    'how do I make rush lights?': 'Rush lights: soft',
    'how do I make a natural dye?': 'Natural dyes: wool',
    'how do I make beeswax candles?': 'Candles at home:',
    'how do I make dipped candles?': 'Candles at home:',
    'how do I make tallow candles?': 'Candles at home:',
    'how do I make soap molds?': 'Soap molds: a',
    'how do I make fire cider?': 'Fire cider is',
    'how do I make cold process soap?': 'Making soap (cold',
    'how do I dye wool naturally?': 'Natural dyes: wool',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_home_making_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("craft_rule", True)
    assert craft_rule(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", ["how do I make hot process soap?", "how do I make lye from wood ash?",
                                  "how do I make liquid soap?", "how do I make shampoo bars?",
                                  "why is my soap crumbly?"])
def test_every_soap_answer_that_uses_lye_carries_its_safety(said):
    assert "lye always into water" in craft_rule(None, said)


@pytest.mark.parametrize("said", ["how do I make a tincture?", "how do I make a poultice?",
                                  "how do I make herbal tea blends?", "how do I make fire cider?"])
def test_each_remedy_says_to_ask_a_doctor_or_pharmacist_first(said):
    assert "doctor or pharmacist" in craft_rule(None, said)


def test_toothpaste_says_no_fluoride_and_lotion_needs_a_preservative():
    assert "no fluoride" in craft_rule(None, "how do I make toothpaste?")
    assert "preservative" in craft_rule(None, "how do I make lotion?")
    assert "never a tongue test" in craft_rule(None, "how do I make hot process soap?")
