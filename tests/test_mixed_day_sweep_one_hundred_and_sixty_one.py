"""A hundred-and-sixty-first mixed day (2026-12-18): soap, candles and salves said as they are, and lye spilled.

What it is: the soap and candle sentences that went to the model ("the candle wick mushroomed", "the bath bombs
aren't fizzing", "the soap is zapping my tongue"), and "the lye splashed on the counter", which got a person's burn
reply, while a dog licking lye got nothing. What it does: checks each soap and candle trouble reaches craft_rule
with its own answer; that lye on a counter gets calm clean-up steps, with skin, eyes or a person still the floor's;
that a pet that licked or drank lye, drain cleaner or bleach gets the poison floor; and that nearby sentences aren't
routed. How: through `_own_tool_for`, `craft_rules.craft_rule`, `calm_checks` and `animal_floor.answer`.
"""

from types import SimpleNamespace

import pytest

from core import animal_floor, calm_checks, first_aid_floor
from core.assistant_turn import _own_tool_for
from core.craft_rules import craft_rule

ANSWERS = {
    'the soap has oily spots': 'Pockets of oil or liquid in so',
    'the soap smells like nothing': 'Soap that lost its scent: lye ',
    "the soap won't come out of the mold": 'Soap stuck in the mold: give i',
    'the candle tunneled': 'Tunneling (burning straight do',
    'the candle has a sinkhole': 'Sinkholes in a homemade candle',
    'the candle wick mushroomed': 'A mushrooming wick (a carbon k',
    'the candle has frosting': 'Frosting on a candle (white cr',
    'the candle pulled away from the jar': 'A candle pulling away from the',
    'the candle smells weak': 'A candle with a weak smell: ad',
    'the wax is cracking': 'Wax cracking as it sets: it co',
    'the beeswax candle is dripping': 'A beeswax candle dripping: the',
    'the salve is too greasy': 'A salve too greasy or soft: to',
    'the bath bombs are crumbling': 'Bath bombs crumbling: the mix ',
    "the bath bombs aren't fizzing": 'Bath bombs not fizzing: the ci',
    'the soap is zapping my tongue': 'Soap that zaps your tongue is ',
    'the melt and pour soap has bubbles': 'Bubbles on melt-and-pour soap:',
}

NEARBY = [
    'the soap smells great',
    'the candles are beautiful',
    'the candle is in the window',
    'the soap sold out',
]


@pytest.mark.parametrize("said, start", sorted(ANSWERS.items()))
def test_each_soap_or_candle_trouble_said_as_it_is_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("craft_rule", True)
    assert craft_rule(None, said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_not_routed_to_soap_and_candles(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("craft_rule", True)


@pytest.mark.parametrize("said", ["the lye splashed on the counter", "lye spilled on the floor"])
def test_lye_spilled_on_a_counter_or_floor_gets_calm_clean_up_steps(said):
    assert not first_aid_floor.kinds(calm_checks.without(said))
    assert calm_checks.answer(said).startswith("Lye on the counter")


@pytest.mark.parametrize("said", ["the lye splashed on my hand", "lye splashed in my eye",
                                  "the lye splashed on the counter and on my arm", "my kid drank the lye"])
def test_lye_on_a_person_still_gets_the_first_aid_floor(said):
    assert first_aid_floor.kinds(calm_checks.without(said))
    assert calm_checks.answer(said) is None


@pytest.mark.parametrize("said", ["the dog licked the lye", "my dog licked drain cleaner", "the cat drank bleach",
                                  "the lye spilled on the counter and the dog licked it"])
def test_a_pet_that_licked_or_drank_a_caustic_gets_the_poison_floor(said):
    assert animal_floor.answer(said).startswith("This is an emergency for the animal")
