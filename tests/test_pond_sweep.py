"""A pond sweep (2026-12-11): forty farm pond, fish raising and aquaponics questions through whole turns; thirty-five had gone to the model.

What it does: checks each now reaches core/land_rules.py's `POND` (or its older stocking row) with its own answer:
what to stock and when, fish per acre, algae and green water, muddy water, a fish kill, aerating a pond, feeding fish,
raising catfish, tilapia, trout, crawfish and koi, aquaponics and its fish, testing water, weeds, cattails and grass
carp, a leak, a liner, winter ice, herons, a stock tank pond, swimming, an overflow pipe, duckweed, fertilizing, a
pond's size and a backyard pond, harvesting fish. Checks that a fish kill names oxygen, herons are never harmed, and
aerating a pond is never the lawn's answer.
How: `_own_tool_for` for the route, `land_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.land_rules import land_rule  # noqa: E402

ROUTED = {
    'what fish should I stock in my pond?': 'Stocking a farm',
    'how many fish per acre in a pond?': 'Stocking a new',
    'how do I get rid of algae in my pond?': 'Algae in a',
    'why is my pond water green?': 'Algae in a',
    'how do I clear muddy pond water?': 'Muddy pond water',
    'what causes a fish kill in a pond?': 'A fish kill',
    'how do I aerate a pond?': 'Aerating a pond:',
    'do I need a pond aerator?': 'Aerating a pond:',
    'how do I feed pond fish?': 'Feeding pond fish:',
    'what do bluegill eat?': 'Feeding pond fish:',
    'how do I raise catfish in a pond?': 'Raising fish to',
    'how do I raise tilapia?': 'Raising fish to',
    'what is aquaponics?': 'Aquaponics raises fish',
    'what fish are best for aquaponics?': 'Aquaponics raises fish',
    'how do I test pond water?': 'Testing pond or',
    'how do I control cattails in a pond?': 'Weeds in a',
    'how do I stop a pond from leaking?': 'A leaking farm',
    'what is pond liner?': 'Pond liners: EPDM',
    'how do I keep my pond from freezing?': 'A pond in',
    'how do I keep herons away from my pond?': 'Keeping herons off',
    'how do I raise crawfish?': 'Raising fish to',
    'how do I raise koi?': 'Raising fish to',
    'how do I keep a stock tank pond?': 'A stock tank',
    'can I swim in my farm pond?': 'Swimming in a',
    'how do I stock a pond with bass?': 'Stocking a farm',
    'when should I stock my pond?': 'Stocking a farm',
    'what is a pond overflow pipe?': "A pond's overflow",
    'how do I raise duckweed for feed?': 'Duckweed for feed:',
    'how do I fertilize a pond?': 'Fertilizing a pond',
    'how do I kill weeds in a pond?': 'Weeds in a',
    'what are grass carp?': 'Weeds in a',
    'how big should a pond be?': "A pond's size",
    'how do I make a small backyard pond?': "A pond's size",
    'how do I raise trout?': 'Raising fish to',
    'how do I harvest fish from my pond?': 'Harvesting pond fish:',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_pond_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("land_rule", True)
    assert land_rule(None, said).startswith(ROUTED[said])


def test_a_fish_kill_names_oxygen_and_herons_are_never_harmed():
    assert "low oxygen" in land_rule(None, "what causes a fish kill in a pond?")
    assert "never harm them" in land_rule(None, "how do I keep herons away from my pond?")


def test_aerating_a_pond_is_never_the_lawns_answer():
    assert not land_rule(None, "how do I aerate a pond?").startswith("Aerating a lawn")
    assert land_rule(None, "how do I aerate my lawn?").startswith("Aerating a lawn")
