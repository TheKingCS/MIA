"""The hundred-and-fourth mixed day sweep: soap, candles, tallow, leather, hides and balms said as they are.

What it is: the tests for a hundred-and-fourth mixed sweep (2026-12-16), in which 28 of 30 soap, candle, tallow,
leather, hide and balm troubles said as statements ("the soap seized in the pot", "the hide is slipping hair", "the lip
balm is grainy") went to the model, six with an answer MIA already had (soft soap, soda ash, crumbly soap, sinkholes,
cracked leather, loose stitches). "The candle wick keeps drowning" reaches the drowning emergency floor; floors are
the owner's to narrow, so the sweep says "the candle wick is too small" instead.
What it does: checks that each has a route and its answer (SOAP rows in core/craft_rules.py, the lye ones carrying the
lye safety note, and the candle-wick row widened); that dish and hand soap, mayonnaise and a dog's shedding get none of
the new answers; and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "craft_rule": lambda said: craft_rules.craft_rule(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the soap is soft': ('craft_rule', 'Soft soap: too much liquid or '),
    'the soap has white powder on top': ('craft_rule', 'White powder on top of soap is'),
    'the soap seized in the pot': ('craft_rule', 'Soap seizing (the batter goes '),
    'the soap is crumbly': ('craft_rule', 'Crumbly or cracked soap usuall'),
    'the soap has oily pockets': ('craft_rule', 'Pockets of oil or liquid in so'),
    'the soap cracked on top': ('craft_rule', 'Crumbly or cracked soap usuall'),
    'the soap is sweating': ('craft_rule', 'Soap sweating (little beads of'),
    'the soap smells rancid': ('craft_rule', 'Orange spots or a rancid smell'),
    "the soap won't trace": ('craft_rule', "Soap that won't trace: a stick"),
    'the soap has orange spots': ('craft_rule', 'Orange spots or a rancid smell'),
    'the lye solution is cloudy': ('craft_rule', 'Cloudy lye water: often it cle'),
    'the soap is too harsh': ('craft_rule', 'Harsh soap: it may just need i'),
    'the candles are tunneling': ('craft_rule', 'Tunneling (burning straight do'),
    'the candle wick is too small': ('craft_rule', "A candle that won't stay lit u"),
    'the candles have sinkholes': ('craft_rule', 'Sinkholes in a homemade candle'),
    'the candle is smoking': ('craft_rule', 'A smoking candle: trim the wic'),
    'the beeswax candles have white bloom': ('craft_rule', 'White bloom on beeswax is natu'),
    'the candles cracked': ('craft_rule', 'Cracked candles: they cooled t'),
    "the candle won't stay lit": ('craft_rule', "A candle that won't stay lit u"),
    'the tallow smells': ('craft_rule', 'Smelly tallow: render it again'),
    'the leather is too stiff': ('craft_rule', 'Stiff leather: veg-tan is stif'),
    'the leather cracked': ('craft_rule', 'Cleaning and conditioning leat'),
    'the leather got moldy': ('craft_rule', 'Moldy leather: take it outdoor'),
    'the leather stitches came loose': ('craft_rule', 'Sewing leather by hand (the sa'),
    'the rawhide is too hard': ('craft_rule', 'Rawhide is meant to dry hard: '),
    'the hide is slipping hair': ('craft_rule', 'Hair slipping on a hide: bacte'),
    'the deer hide is stiff after tanning': ('craft_rule', 'A tanned hide that dried stiff'),
    'the lip balm is grainy': ('craft_rule', 'Grainy lip balm or body butter'),
    'the lotion separated': ('craft_rule', 'Lotion separating: beeswax doe'),
    'the salve is too hard': ('craft_rule', 'A salve too hard: too much bee'),
}

# everyday sentences near the new routes, none a soap, candle, leather, hide or balm trouble
NEARBY = [
    'the dish soap is too harsh',
    'the hand soap smells off',
    'the soap dispenser is leaking',
    'the soap opera is boring',
    'my skin is too dry',
    'my hands are stiff',
    'the paint cracked',
    'the candle is lit',
    'the chimney is smoking',
    'the bread is too hard',
    'the ice cream is too hard',
    'the butter is too hard',
    'the gravy separated',
    'the dog is shedding hair',
    'my hair is falling out',
    'the leather couch is nice',
    'the shea butter is in the cupboard',
    'the steak is too dry',
    'the house smells',
    'the garbage smells',
    'my back is stiff',
    'the baby lotion is in the bag',
    'the concrete cracked',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_soap_candle_leather_or_balm_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_soap_candle_leather_or_balm_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the dish soap is too harsh", "the hand soap smells off", "the mayonnaise separated",
                                  "the dog is shedding hair", "the ice cream is too hard"])
def test_kitchen_soap_food_and_dogs_get_no_new_soap_or_hide_answer(said):
    answer = craft_rules.craft_rule(None, said) or ""
    assert not answer.startswith(("Harsh soap", "Orange spots or a rancid", "Lotion separating", "Hair slipping",
                                  "A salve too hard"))


def test_lye_answers_carry_the_lye_safety_note():
    for said in ("the soap seized in the pot", "the soap won't trace", "the lye solution is cloudy", "the soap is too harsh"):
        assert craft_rules.LYE.strip() in craft_rules.craft_rule(None, said)


def test_no_hundred_and_fourth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
