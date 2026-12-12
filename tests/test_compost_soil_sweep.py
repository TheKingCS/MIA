"""A compost and soil sweep (2026-12-12): forty compost and soil questions through whole turns; thirty-one had gone to the model.

What it does: checks each now reaches its own answer: core/crop_growing.py's `SOIL` (greens to browns, a smelly pile,
one that won't heat, how hot, turning, meat and manure in compost, pet waste, compost tea, worm bins, biochar,
hugelkultur, sheet mulching, raising pH, sandy soil, nitrogen, amendments, green manure, sawdust, coffee grounds,
humus, organic matter, mycorrhizae, bokashi, a cold pile) or its older rows (chicken manure, N-P-K), and wood ash in
core/land_rules.py; that pet waste stays out of a food garden and meat out of a home pile.
How: `_own_tool_for` for the route, `grow_rule` or `land_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402
from core.land_rules import land_rule  # noqa: E402

ROUTED = {
    'what is the ratio of greens to browns in compost?': 'Greens to browns:',
    'why does my compost smell?': 'A smelly compost',
    'why is my compost not heating up?': 'A compost pile',
    'how hot should compost get?': 'A hot compost',
    'how often should I turn compost?': 'Turning compost: a',
    'can I compost meat?': 'Meat, bones, fish,',
    'can I compost manure?': 'Composting manure: yes,',
    'how long should chicken manure age?': 'Chicken manure is',
    'is dog poop safe to compost?': 'Dog and cat',
    'how do I make compost tea?': 'Compost tea: a',
    'what is vermicomposting?': 'Vermicomposting is composting',
    'how do I start a worm bin?': 'Vermicomposting is composting',
    'what is biochar?': 'Biochar is charcoal',
    'what is hugelkultur?': 'Hugelkultur is a',
    'how do I build a hugelkultur bed?': 'Hugelkultur is a',
    'what is sheet mulching?': 'Sheet mulching (lasagna',
    'how do I do lasagna gardening?': 'Sheet mulching (lasagna',
    'how do I raise soil pH?': 'Raising soil pH',
    'how do I fix sandy soil?': 'Improving sandy soil:',
    'what is NPK?': 'N-P-K, the three',
    'what does nitrogen do for plants?': 'Nitrogen grows leaves',
    'what is a soil amendment?': 'A soil amendment',
    'what is green manure?': 'A green manure',
    'is sawdust good for the garden?': 'Sawdust in the',
    'how do I use coffee grounds in the garden?': 'Coffee grounds in',
    'what is humus?': 'Humus is the',
    'how do I increase organic matter in soil?': 'Building organic matter:',
    'what is mycorrhizae?': 'Mycorrhizae are fungi',
    'what is bokashi?': 'Bokashi is fermenting',
    'what is a cold compost pile?': 'A cold compost',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_compost_and_soil_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("grow_rule", True)
    assert grow_rule(None, said).startswith(ROUTED[said])


def test_wood_ash_in_the_garden_keeps_the_land_rule():
    said = "how do I use wood ash in the garden?"
    assert _own_tool_for(SimpleNamespace(), said) == ("land_rule", True)
    assert land_rule(None, said).startswith("Wood ash raises")


def test_pet_waste_stays_out_of_a_food_garden_and_meat_out_of_a_home_pile():
    assert "doesn't go in a food garden" in grow_rule(None, "is dog poop safe to compost?")
    assert "don't go in a home compost pile" in grow_rule(None, "can I compost meat?")
