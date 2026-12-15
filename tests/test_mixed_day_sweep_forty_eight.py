"""The forty-eighth mixed day sweep: pests and cleaning troubles said as they are.

What it is: the tests for a forty-eighth mixed sweep (2026-12-15), in which 22 of 30 pest and cleaning troubles said
as statements ("there are rats in the barn", "the shower has mildew", "there's a skunk under the porch") went to the
model, 15 of them with an answer house_fixes or animal_facts already had, and fruit flies met the house fly answer.
What it does: checks that each trouble has a route and its answer (new rows in core/house_fixes.py for mildew in
the shower and a stinking trash can; the oven, spiders, streaky windows and mosquitoes everywhere widened; a
groundhog under a building in core/animal_facts.py; rats in the barn routed to animal_care's barn answer); and that
nearby everyday sentences (the oven is preheating, the trash can is full) aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_care, animal_facts, house_fixes  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"house_fix": lambda w: house_fixes.house_fix(None, w), "animal_facts": lambda w: animal_facts.say(None, w),
         "animal_care": lambda w: animal_care.care_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'there are mice in the kitchen': ('house_fix', 'Mice: seal the way in first (a'),
    'there are rats in the barn': ('animal_care', 'Mice or rats in the barn or co'),
    'the shower has mildew': ('house_fix', 'Mildew in the shower: spray it'),
    'there are fruit flies in the kitchen': ('house_fix', 'Fruit flies: get rid of what f'),
    'there are cockroaches in the house': ('house_fix', 'Cockroaches: take away food an'),
    "there's a snake in the garage": ('house_fix', 'Snakes: treat any snake you ca'),
    "there's a raccoon in the attic": ('house_fix', 'Raccoons: take away what draws'),
    'the squirrels are in the attic': ('house_fix', 'Squirrels in the attic: find t'),
    "there's a skunk under the porch": ('animal_facts', 'A skunk under the porch: wait '),
    'the groundhog is under the shed': ('animal_facts', 'A groundhog under the shed or '),
    'there are termites in the deck': ('house_fix', 'Termites: look for mud tubes ('),
    'there are carpenter ants in the wall': ('house_fix', 'Carpenter ants: big black ants'),
    'the spiders are everywhere': ('house_fix', 'Spiders out of the house: seal'),
    'there are bed bugs': ('house_fix', 'Bed bugs: be sure first (small'),
    'there are ticks in the yard': ('house_fix', 'Fewer ticks in a yard: keep th'),
    'there are mosquitoes everywhere': ('house_fix', 'Fewer mosquitoes in a yard: ti'),
    'the carpet smells like pet urine': ('house_fix', 'Pet odor: an enzyme cleaner (i'),
    'the grout is black': ('house_fix', 'Cleaning grout: a paste of bak'),
    'the oven is really dirty': ('house_fix', 'Cleaning an oven, without the '),
    'the windows are streaky': ('house_fix', 'Streak-free windows: on a clou'),
    'the trash can stinks': ('house_fix', 'A trash can that stinks: empty'),
    'the basement smells musty': ('house_fix', "A musty basement: it's damp, s"),
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'there are mice in the story',
    'there are rats in the movie',
    'the shower is hot',
    'the shower has a new head',
    'there are fruit trees in the yard',
    "there's a snake in the book",
    "there's a raccoon on the trail camera",
    'the squirrels are in the trees',
    "there's a skunk crossing the road",
    'the groundhog saw his shadow',
    'there are ticks on the dog',
    'the spiders are pretty',
    'there are bed sheets in the dryer',
    'there are mosquitoes in the forecast',
    'the carpet is new',
    'the grout is drying',
    'the oven is preheating',
    'the oven is really hot',
    'the windows are open',
    'the trash can is full',
    'the basement is finished',
    'there are rats in my dreams',
    'the barn is red',
    'there are mice in the field',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_pest_or_cleaning_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_pest_or_cleaning_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_rats_in_the_barn_get_the_barns_answer_not_the_houses():
    assert animal_care.care_rule(None, "there are rats in the barn").startswith("Mice or rats in the barn")


def test_fruit_flies_get_their_own_answer_not_the_house_flys():
    assert house_fixes.house_fix(None, "there are fruit flies in the kitchen").startswith("Fruit flies")


def test_no_forty_eighth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
