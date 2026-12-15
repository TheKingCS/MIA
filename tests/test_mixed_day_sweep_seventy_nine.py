"""The seventy-ninth mixed day sweep: home dairy said as it is.

What it is: the tests for a seventy-ninth mixed sweep (2026-12-15), in which 26 of 30 home dairy troubles said as
statements ("the curd is too soft", "the butter tastes sour", "the goat is holding her milk") went to the model, a
few with an answer MIA already had (goaty milk, cream that won't separate, milk that smells off) and mastitis once
widened to hear a hot, hard teat, clots in the milk and salty milk.
What it does: checks that each has a route and its answer (new DAIRY rows in core/kitchen_making.py for a soft curd,
a dry or cracked cheese, cloudy whey, a dripping press, sour yogurt, kefir grains, milk souring fast, milking gear,
sour butter, thin buttermilk, mozzarella, ricotta, cream cheese, ghee and milk freezing in the fridge; a FOOD_SAFE
row for mold on an aging cheese's rind; new GOATS_TWO rows in core/animal_facts.py for a doe holding her milk, a
milking machine losing suction and kicking at milking); that the old milking machine row no longer takes a machine
losing suction; that "my uncle kicked the bucket" and peanut butter get none of these answers; and that nearby
everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts, kitchen_making  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "making_food": lambda said: kitchen_making.making_food(None, said),
    "animal_facts": lambda said: animal_facts.say(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the milk tastes goaty': ('making_food', 'Goat milk tastes goaty from sl'),
    "the butter won't come": ('making_food', "Butter that won't come: the cr"),
    "the cream won't separate": ('making_food', "Separating cream: cow's milk, "),
    "the cheese didn't set": ('making_food', "Cheese milk that won't curdle:"),
    'the curd is too soft': ('making_food', 'A curd too soft for a clean br'),
    'the cheese is too dry': ('making_food', 'A dry, hard cheese lost too mu'),
    'the cheese has mold on the rind': ('making_food', 'Mold on the rind of a cheese y'),
    'the yogurt is runny': ('making_food', 'Runny yogurt, the usual causes'),
    'the yogurt is too sour': ('making_food', 'Yogurt too sour incubated too '),
    'the kefir grains stopped working': ('making_food', 'Kefir grains that seem to have'),
    'the milk soured too fast': ('making_food', 'Milk souring in a day or two w'),
    "the goat's milk is salty": ('animal_facts', 'Mastitis in a goat: a hot, har'),
    'the milk has clots in it': ('animal_facts', 'Mastitis in a goat: a hot, har'),
    'the goat is holding her milk': ('animal_facts', 'A doe holding her milk: let-do'),
    'the teat is hard and hot': ('animal_facts', 'Mastitis in a goat: a hot, har'),
    'the milking machine lost suction': ('animal_facts', 'A milking machine losing sucti'),
    'the milk pail is dirty': ('making_food', 'Cleaning milking gear: rinse p'),
    'the butter tastes sour': ('making_food', 'Butter that tastes sour or goe'),
    'the buttermilk is thin': ('making_food', 'Thin buttermilk is normal when'),
    "the mozzarella won't stretch": ('making_food', "Mozzarella that won't stretch:"),
    'the ricotta is grainy': ('making_food', 'Grainy or rubbery ricotta: the'),
    'the cream cheese is too wet': ('making_food', "Cream cheese too wet hasn't dr"),
    'the ghee burned': ('making_food', 'Ghee that burned (dark brown, '),
    'the cheese press is leaking whey': ('making_food', 'Whey dripping from the cheese '),
    'the cheese cracked while aging': ('making_food', 'Cracks in an aging cheese: it '),
    'the whey is cloudy': ('making_food', 'Cloudy, milky whey means fat a'),
    'the milk froze in the fridge': ('making_food', 'Milk freezing in the fridge me'),
    'the raw milk smells off': ('making_food', 'Milk that smells sour or has l'),
    'the cow kicked the bucket over': ('animal_facts', 'An animal kicking at milking: '),
}

# everyday sentences near the new routes, none a home dairy trouble
NEARBY = [
    'my uncle kicked the bucket',
    'the peanut butter tastes off',
    'the cheese is in the fridge',
    'the cheese sauce is too dry',
    'the crackers and cheese are ready',
    'the yogurt is in the fridge',
    'the milk is in the fridge',
    'the whey protein is gone',
    'the bench press is broken',
    'the press is calling about the story',
    'the ghee is in the pantry',
    'the frozen milk is thawing',
    'the milk is cold',
    'the cream is whipped',
    'the butter is soft',
    'the curd is set',
    'the kids kicked the ball over',
    'the goat is on the milk stand',
    'the milking machine is new',
    'the teat cups need replacing',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_home_dairy_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_home_dairy_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


def test_the_old_milking_machine_row_no_longer_takes_a_machine_losing_suction():
    assert animal_facts.say(None, "the milking machine lost suction").startswith("A milking machine losing suction")


@pytest.mark.parametrize("said", ["my uncle kicked the bucket", "the peanut butter tastes off"])
def test_an_idiom_and_peanut_butter_get_no_dairy_answer(said):
    for answer in (kitchen_making.making_food(None, said), animal_facts.say(None, said)):
        assert not (answer or "").startswith(("An animal kicking", "Butter that tastes"))


def test_no_seventy_ninth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
