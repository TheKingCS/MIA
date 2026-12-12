"""An aquaponics sweep (2026-12-12): forty aquaponics, tank and fish-raising questions through whole turns; twenty-four had gone to the model, "why are my fish gasping at the surface?" got a person's emergency floor, and a power cut got the fridge's checklist.

What it does: checks each now reaches its own answer in core/land_rules.py's `AQUA` (the nitrogen cycle, fish per
gallon, plants per fish, grow beds, deep water culture, NFT, a bell siphon, ammonia, gasping fish, testing, feeding
and keeping tilapia, warmth, oxygen, a pump's size and turnover, yellow plants and iron, harvesting and breeding
tilapia, fish food, black soldier fly larvae, the plants, tomatoes, a power cut and a clean tank), checked before the
pond's rows; that gasping fish are the vet's and not the floor's while a person near fish still is; that a power cut
in aquaponics is the fish's oxygen, not the house's checklist; and that no fish answer reaches for soap or bleach.
How: `_own_tool_for` for the route, `land_rule` for the answer, `first_aid_floor.detect` and
`outage_plan.reply` for the two that went wrong.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import first_aid_floor, outage_plan  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.land_rules import AQUA, land_rule  # noqa: E402

ROUTED = {
    'what is the nitrogen cycle in aquaponics?': 'The nitrogen cycle in aquaponi',
    'how much fish do I need per gallon?': 'Fish per gallon in aquaponics:',
    'how many plants per fish in aquaponics?': 'Balancing plants and fish: the',
    'what is a grow bed?': 'A grow bed (media bed) is a co',
    'what is media bed aquaponics?': 'A grow bed (media bed) is a co',
    'what is deep water culture?': 'Deep water culture (rafts): pl',
    'what is NFT in aquaponics?': 'NFT (nutrient film technique):',
    'what is a bell siphon?': 'A bell siphon drains a grow be',
    'how do I build a bell siphon?': 'A bell siphon drains a grow be',
    'what is ammonia toxicity in fish?': 'Ammonia is fish waste, and it ',
    'why are my fish gasping at the surface?': 'Fish gasping at the surface me',
    'how do I test water for ammonia?': 'Testing water for ammonia: a l',
    'what do I feed tilapia?': 'Feeding tilapia: a floating fi',
    'what water temperature do tilapia need?': 'Tilapia are tropical: best at ',
    'how do I keep fish warm in winter?': 'Keeping fish warm in winter: i',
    'how do I add oxygen to a fish tank?': 'Adding oxygen to a fish tank: ',
    'what size pump do I need for aquaponics?': 'Pump size for aquaponics: aim ',
    'how often should I cycle water in aquaponics?': 'How often to cycle the water: ',
    'why are my aquaponics plants yellow?': 'Yellow aquaponics plants: usua',
    'do I need to add iron to aquaponics?': 'Iron in aquaponics: yes, usual',
    'how do I harvest tilapia?': 'Harvesting tilapia: stop feedi',
    'how do I breed tilapia?': 'Breeding tilapia: they breed e',
    'how do I make fish food?': 'Homemade fish food: the easy o',
    'how do I raise black soldier fly larvae?': 'Black soldier fly larvae: set ',
    'what plants grow best in aquaponics?': 'Plants for aquaponics: leafy g',
    'can I grow tomatoes in aquaponics?': 'Tomatoes in aquaponics: yes, i',
    'what to do if the power goes out in aquaponics?': 'When the power goes out in aqu',
    'how do I clean a fish tank without killing fish?': 'Cleaning a fish tank without k',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_aquaponics_question_reaches_its_own_answer(question):
    """Routed to land_rule, and answered by its own AQUA row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("land_rule", True)
    assert land_rule(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("said, kind", [
    ("why are my fish gasping at the surface?", None),
    ("the tilapia are gasping", None),
    ("my son fell in the fish pond and is gasping", "breathing"),
    ("I am gasping after cleaning the fish tank", "breathing"),
    ("my daughter choked on a fish bone", "choking"),
])
def test_gasping_fish_are_not_the_floors_but_a_person_near_fish_still_is(said, kind):
    """Fish join the floor's animals; anyone named as a person keeps the emergency answer."""
    assert first_aid_floor.detect(said) == kind


def test_a_power_cut_in_aquaponics_is_not_the_houses_checklist():
    """The fish need air, not the fridge's hours."""
    assert outage_plan.reply(SimpleNamespace(), "what to do if the power goes out in aquaponics?") is None


def test_no_fish_answer_reaches_for_soap_or_bleach():
    """Soap and bleach kill fish: an AQUA answer only ever forbids them."""
    for _pattern, answer in AQUA:
        lowered = answer.lower()
        if "bleach" in lowered or "soap" in lowered:
            assert "never with soap or bleach" in lowered
