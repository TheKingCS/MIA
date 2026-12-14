"""The sixteenth mixed day sweep: 30 garden troubles said as they are, each to its answer, none kept as done.

What it is: the tests for a sixteenth mixed sweep (2026-12-14), in which 25 of 30 garden troubles said as statements
("there are slugs everywhere", "the deer ate my beans", "my onions are bolting") went to the model, since
core/garden_trouble.py only heard a trouble that opened with "my" or asked a question, and "I planted too early and
it froze" was kept as something done ("Noted": core/did_it.py).
What it does: checks each trouble has a route and its answer; that the new rows (tiny bugs under the leaves, something
eating the lettuce or digging up the garden, onions bolting, yellow garlic, worms in the corn, strawberries eaten, peas
browning, hard soil, a garden full of weeds, plants caught by a frost) and the widened ones (seedlings that fell over,
squash vines dying from the base) answer; that a frost after planting isn't kept as done while "I planted the garlic"
still is; and that nearby everyday sentences stay out of the garden's answers.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; did_it and
`garden_trouble.trouble` are called directly; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, did_it, garden_trouble, kitchen_making, land_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"garden_trouble": garden_trouble.trouble, "grow_rule": lambda w: crop_growing.grow_rule(None, w),
         "land_rule": lambda w: land_rules.land_rule(None, w),
         "making_food": lambda w: kitchen_making.making_food(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'my tomato leaves are turning yellow': ('garden_trouble', 'Yellowing tomato leaves, by wh'),
    'my tomatoes are splitting': ('garden_trouble', 'Tomatoes split when a lot of w'),
    'there are black spots on the bottom of my tomatoes': ('garden_trouble', 'Blossom end rot (a dark, sunke'),
    'my squash plants are wilting': ('garden_trouble', 'A squash or cucumber wilting, '),
    'something is eating my lettuce': ('garden_trouble', 'Something eating the lettuce, '),
    'my cucumbers taste bitter': ('grow_rule', 'Bitter cucumbers come from str'),
    "my peppers aren't setting fruit": ('grow_rule', 'Peppers not setting fruit: hea'),
    'there are tiny white bugs under my kale leaves': ('garden_trouble', 'Tiny bugs under the leaves: to'),
    'my potatoes have green skin': ('making_food', 'Green potatoes: the green come'),
    'the deer ate my beans': ('garden_trouble', 'Deer: only a fence really work'),
    'my seedlings fell over': ('garden_trouble', 'Seedlings falling over at the '),
    'my zucchini flowers are falling off': ('grow_rule', 'Squash flowers falling is norm'),
    "there's white powder on my squash leaves": ('garden_trouble', 'Powdery mildew (white powder o'),
    'my carrots are forked': ('grow_rule', 'Forked or twisted carrots come'),
    'my onions are bolting': ('garden_trouble', 'Onions bolting (a thick seed s'),
    'my garlic leaves are yellow': ('garden_trouble', 'Yellow garlic leaves: in late '),
    'something dug up my garden': ('garden_trouble', 'Something digging in the garde'),
    'my corn has worms in the ears': ('garden_trouble', 'Worms in the corn ears are cor'),
    'my strawberries are getting eaten': ('garden_trouble', 'Strawberries getting eaten, by'),
    'my apple tree has no apples this year': ('land_rule', "A fruit tree that won't fruit,"),
    'my blueberry leaves are red': ('grow_rule', 'Red blueberry leaves: in fall '),
    'my raised bed soil is hard': ('garden_trouble', "Hard, compacted soil: don't wo"),
    'the garden is full of weeds': ('garden_trouble', 'A garden overrun with weeds: o'),
    'my compost smells bad': ('grow_rule', 'A smelly compost pile: a rotte'),
    "my compost isn't heating up": ('grow_rule', "A compost pile that won't heat"),
    'there are slugs everywhere': ('garden_trouble', 'Slugs: lay boards or overturne'),
    'my peas are turning brown': ('garden_trouble', 'Pea vines turning brown: in su'),
    'the hornworms are back': ('garden_trouble', 'Big bites gone from tomato lea'),
    'my pumpkin vines are dying from the base': ('garden_trouble', 'Squash vine borers: a moth lay'),
    'I planted too early and it froze': ('garden_trouble', 'Plants caught by a frost: wait'),
}

# everyday sentences near the new openings, none the garden's
NEARBY = ["there are 3 eggs in the fridge", "there's a meeting at noon", "the deer are in the field",
          "the garden looks great", "the beds are made", "something is wrong with my phone",
          "something got into the trash", "the birds are singing", "the weeds are pulled", "my peas are up",
          "there are bugs in the flour"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_garden_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_with_the_same_openings_are_not_the_gardens(said):
    assert garden_trouble.trouble(said) is None


def test_a_frost_after_planting_is_never_kept_as_done():
    assert did_it.activities("i planted too early and it froze")[0] == []


@pytest.mark.parametrize("said", ["i planted the garlic", "i planted tomatoes today",
                                  "i planted the peas before it froze"])
def test_planting_said_as_done_is_still_kept(said):
    assert did_it.activities(said)[0] != []


def test_no_sixteenth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
