"""The seventy-fifth mixed day sweep: wildlife around the homestead said as it is.

What it is: the tests for a seventy-fifth mixed sweep (2026-12-15), in which 21 of 30 wildlife and pest troubles said
as statements ("the hawk keeps circling the chickens", "the opossum is eating the eggs", "the bats are in the barn")
went to the model, thirteen of them with an answer MIA already had (raccoons in the trash, a bear at the feeder, a
woodpecker, wasps and yellow jackets, fleas, termites, carpenter bees, voles, a skunk under the porch, rats in the
feed, a groundhog, stray dogs after the goats) and ticks and owls once widened.
What it does: checks that each trouble has a route and its answer (new PREDATORS rows in core/animal_facts.py for a
hawk, an opossum at the eggs, a bobcat, coyotes howling close, bats in the barn and armadillos); that a bobcat
no longer gets the mountain lion answer; that baseball bats and an armadillo on TV get no wildlife answer; and that
nearby everyday sentences aren't routed or answered.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_care, animal_facts, garden_trouble, house_fixes, woods_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "animal_facts": lambda said: animal_facts.say(None, said),
    "animal_care": lambda said: animal_care.care_rule(None, said),
    "house_fix": lambda said: house_fixes.house_fix(None, said),
    "woods_rule": lambda said: woods_rules.woods_rule(None, said),
    "garden_trouble": garden_trouble.trouble,
}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the raccoons got into the trash': ('house_fix', 'Raccoons: take away what draws'),
    'the coyotes are howling close to the house': ('animal_facts', "Coyotes howling close: it's no"),
    'the hawk keeps circling the chickens': ('animal_facts', 'A hawk circling the chickens: '),
    'the skunk is living under the porch': ('animal_facts', 'A skunk under the porch: wait '),
    'the rats are in the feed room': ('animal_facts', 'Rats and mice in the chicken f'),
    'the groundhog is digging under the shed': ('animal_facts', 'A groundhog under the shed or '),
    'the bats are in the barn': ('animal_facts', 'Bats in the barn are mostly he'),
    'the opossum is eating the eggs': ('animal_facts', 'An opossum eating eggs: collec'),
    'the bear got into the bird feeder': ('house_fix', 'Keeping bears away: no food ou'),
    'the woodpecker is pecking the siding': ('house_fix', 'Woodpeckers on the house: they'),
    'the wasps built a nest under the eaves': ('house_fix', 'Wasps, hornets and yellow jack'),
    'the yellow jackets are in the ground': ('house_fix', 'Wasps, hornets and yellow jack'),
    'the ticks are bad this year': ('woods_rule', 'Keeping ticks off: permethrin '),
    'the fleas are in the house': ('house_fix', 'Fleas in the house: treat ever'),
    'the termites are in the woodpile': ('house_fix', 'Termites: look for mud tubes ('),
    'the carpenter bees are drilling the porch': ('house_fix', 'Carpenter bees drill neat roun'),
    'the bobcat is around the barn': ('animal_facts', "A bobcat around the barn: it's"),
    'the owls are after the ducks': ('animal_facts', 'Owls and chickens: owls hunt a'),
    'the voles are eating the roots': ('garden_trouble', 'Voles (small mice with short t'),
    'the stray dogs chased the goats': ('animal_care', 'A dog after your animals: get '),
    'the armadillos are digging up the lawn': ('animal_facts', 'Armadillos digging up the lawn'),
}

# everyday sentences near the new routes, none a wildlife trouble
NEARBY = [
    'the hawks are pretty',
    'the owls are hooting',
    'the coyotes are in the movie',
    'the bats are in the dugout',
    'the baseball bats are in the barn',
    'the possum is cute',
    'the armadillo is on tv',
    'the ticks of the clock are loud',
    'the dogs chased the ball',
    'the wasps are gone',
    'the bear is asleep',
    'the raccoons are cute',
    'the fleas are gone',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_wildlife_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_wildlife_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the baseball bats are in the barn", "the armadillo is on tv"])
def test_baseball_bats_and_an_armadillo_on_tv_get_no_wildlife_answer(said):
    answer = animal_facts.say(None, said) or ""
    assert not answer.startswith(("Bats in the barn", "Armadillos"))


def test_a_bobcat_no_longer_gets_the_mountain_lion_answer():
    assert animal_facts.say(None, "the bobcat is around the barn").startswith("A bobcat around the barn")


def test_no_seventy_fifth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
