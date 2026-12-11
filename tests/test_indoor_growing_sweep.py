"""An indoor growing sweep (2026-12-11): forty houseplant and indoor growing questions through whole turns; thirty had gone
to the model.

What it does: checks each now reaches core/crop_growing.py's `INDOOR_HOW` with its own answer (houseplant watering,
yellow and brown leaves, drooping, repotting, fungus gnats, light, pothos cuttings, snake plants, succulents, a fiddle
leaf fig, grow lights, transplanting seedlings, microgreens, sprouts, mushrooms, a Kratky jar, a self-watering pot,
overwintering peppers, a Christmas cactus, orchids, aloe, too much sun, root rot, potting mix), that sprouts and
mushrooms say their food-safety lines, and that a dog, a business plan, a coop and a raised bed are never these.
How: `_own_tool_for` for the route, `grow_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402

ROUTED = {
    "why are my houseplant leaves turning yellow?": "Yellow leaves on",
    "how often should I water my houseplants?": "Watering houseplants: by",
    "how do I repot a plant?": "Repotting: in spring",
    "why is my plant drooping?": "A drooping plant:",
    "how do I get rid of fungus gnats?": "Fungus gnats: they",
    "what are the brown tips on my plant leaves?": "Brown leaf tips:",
    "how do I propagate a pothos?": "Propagating a pothos",
    "how do I take care of a snake plant?": "A snake plant:",
    "how do I care for a succulent?": "Succulents: as much",
    "why is my succulent getting leggy?": "A leggy succulent",
    "how do I keep a fiddle leaf fig alive?": "A fiddle leaf",
    "how much light does a houseplant need?": "Light for houseplants:",
    "how far should a grow light be from seedlings?": "Grow light height:",
    "how long should I leave grow lights on?": "Grow light hours:",
    "when do I transplant seedlings?": "Transplanting seedlings: pot",
    "how do I grow microgreens?": "Microgreens: a shallow",
    "how do I grow sprouts in a jar?": "Sprouts in a",
    "how do I grow mushrooms at home?": "Growing mushrooms at",
    "how do I start a kratky hydroponic jar?": "A Kratky jar:",
    "how do I make a self watering pot?": "A self-watering pot:",
    "how do I overwinter peppers indoors?": "Overwintering peppers: before",
    "how do I care for a christmas cactus?": "A Christmas cactus:",
    "why won't my christmas cactus bloom?": "Getting a Christmas",
    "how do I care for an orchid?": "An orchid (the",
    "how do I get an orchid to rebloom?": "Getting an orchid",
    "how do I care for an aloe plant?": "An aloe: a",
    "is my plant getting too much sun?": "Too much sun",
    "how do I fix root rot?": "Root rot: tip",
    "what potting mix should I use?": "Potting mix: for",
    "how do I make my own potting soil?": "Homemade potting mix:"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_indoor_growing_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("grow_rule", True)
    assert grow_rule(None, said).startswith(ROUTED[said])


def test_sprouts_and_mushrooms_say_their_food_safety():
    assert "E. coli" in grow_rule(None, "how do I grow sprouts in a jar?")
    assert "never wild mushrooms" in grow_rule(None, "how do I grow mushrooms at home?")


def test_what_is_never_an_indoor_plant_answer():
    for said in ("why is my dog drooping?", "how do I repot my business plan?", "how much light does my chicken coop need?",
                 "what soil should I use for my raised bed?"):
        assert _own_tool_for(SimpleNamespace(), said) != ("grow_rule", True) or not grow_rule(None, said).startswith(
            tuple(ROUTED.values())), said
