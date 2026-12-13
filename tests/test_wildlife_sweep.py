"""A wildlife sweep (2026-12-13): forty everyday questions on critters in and around the house through whole turns; twenty-six had gone to the model and two got the wrong answer.

What it does: checks each now reaches its own answer in core/house_fixes.py's `CRITTERS` (raccoons, squirrels and
bats, wasps, yellow jackets, hornets and carpenter bees, snakes, mice in a car, termites, carpenter and fire ants,
ticks, fleas, cockroaches, mosquitoes, nesting birds, woodpeckers, chipmunks, bears, possums, gophers), and coyotes
core/animal_facts' predators; that snaking a drain, a snake plant, a baseball bat and a wasp sting stay out of them;
that a bat in a sleeper's room says rabies and the health department, and a snake bite the emergency number.
How: `_own_tool_for` for the route, `house_fix` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402

ROUTED = {
    'how do I get rid of raccoons?': 'Raccoons: take away what draws ',
    'how do I keep raccoons out of my trash?': 'Raccoons: take away what draws ',
    'how do I get squirrels out of my attic?': 'Squirrels in the attic: find th',
    'how do I get a bat out of my house?': 'A bat in the house: close inter',
    'how do I get rid of bats in my attic?': 'A bat in the house: close inter',
    'how do I get rid of a wasp nest?': 'Wasps, hornets and yellow jacke',
    'how do I get rid of yellow jackets in the ground?': 'Wasps, hornets and yellow jacke',
    'how do I get rid of carpenter bees?': 'Carpenter bees drill neat round',
    'how do I get rid of hornets?': 'Wasps, hornets and yellow jacke',
    'how do I keep snakes away from my house?': 'Snakes: treat any snake you can',
    'what do I do if I find a snake in my house?': 'Snakes: treat any snake you can',
    'how do I tell if a snake is venomous?': 'Snakes: treat any snake you can',
    'how do I keep mice out of my car?': 'Keeping mice out of a car: no f',
    'how do I get rid of termites?': 'Termites: look for mud tubes (p',
    'how do I tell if I have termites?': 'Termites: look for mud tubes (p',
    'how do I get rid of ticks in my yard?': 'Fewer ticks in a yard: keep the',
    'how do I get rid of fleas in my house?': 'Fleas in the house: treat every',
    'how do I get rid of cockroaches?': 'Cockroaches: take away food and',
    'how do I get rid of mosquitoes in my yard?': 'Fewer mosquitoes in a yard: tip',
    'how do I keep birds from nesting on my porch?': 'Keeping birds from nesting on a',
    'how do I get rid of woodpeckers on my house?': 'Woodpeckers on the house: they ',
    'how do I get rid of chipmunks?': 'Chipmunks: take the bird feeder',
    'how do I keep bears away from my house?': 'Keeping bears away: no food out',
    'how do I get rid of possums?': "Possums: they're harmless and e",
    'how do I get rid of gophers?': 'Pocket gophers (fan-shaped moun',
    'how do I get rid of fire ants?': 'Fire ants: a broadcast bait spr',
    'how do I get rid of carpenter ants?': 'Carpenter ants: big black ants ',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_critter_question_gets_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("house_fix", True)
    assert (house_fix(None, question) or "").startswith(ROUTED[question])


def test_coyotes_are_the_predator_answer():
    assert _own_tool_for(SimpleNamespace(), "how do I keep coyotes away?") == ("animal_facts", True)


def test_a_drain_snake_a_snake_plant_a_bat_and_a_sting_stay_out():
    for question in ("how do I snake a drain in my house?", "how do I care for a snake plant in my house?",
                     "where do I keep a baseball bat in the house?", "how do I treat a wasp sting?"):
        said = house_fix(None, question) or ""
        assert not said.startswith(("Snakes:", "A bat in the house", "Wasps, hornets")), question


def test_rabies_and_a_snake_bite_are_said():
    assert "rabies" in house_fix(None, "how do I get a bat out of my house?")
    assert "your emergency number" in house_fix(None, "how do I tell if a snake is venomous?")
