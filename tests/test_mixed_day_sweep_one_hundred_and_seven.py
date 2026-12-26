"""The hundred-and-seventh mixed day sweep: goats said as they are.

What it is: the tests for a hundred-and-seventh mixed sweep (2026-12-16), in which 16 of 30 goat troubles said as
statements ("the goat has a lump on her neck", "the buck smells terrible", "the goat is yelling all day") went to the
model, eight with an answer MIA already had (pale eyelids, escaping, a weak kid, clots, a milk drop, hair loss, coughing
after eating, bark). "The goat is pawing the ground" reaches the call-your-vet floor; floors are the owner's to
narrow, so the sweep says "the goat is rubbing on the fence" instead.
What it does: checks that each has a route and its answer (PIGS_TWO rows in core/animal_facts.py, and the goat lice
row widened to take hair loss and rubbing); that a rabbit or deer buck, a child who won't eat and a person's neck lump
get none of the new answers; and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "animal_facts": lambda said: animal_facts.say(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the goat's eyelids are pale": ('animal_facts', 'Pale eyelids in a goat or shee'),
    'the goat is limping': ('animal_facts', 'A lame goat or sheep: catch it'),
    'the goat has a lump on her neck': ('animal_facts', "A lump on a goat's or sheep's "),
    'the goat is grinding her teeth': ('animal_facts', 'A goat or sheep grinding its t'),
    'the goat keeps escaping': ('animal_facts', 'Keeping goats in: they test ev'),
    'the goat is head butting me': ('animal_facts', 'A goat that butts people is pu'),
    'the goat kid is weak': ('animal_facts', 'A weak lamb or kid: feel insid'),
    "the goat kid won't nurse": ('animal_facts', 'A newborn kid or lamb that won'),
    "the goat's udder is lopsided": ('animal_facts', 'A lopsided udder: most often t'),
    "the goat's udder is hard": ('animal_facts', 'Mastitis in a goat: a hot, har'),
    'the goat milk has clots': ('animal_facts', 'Mastitis in a goat: a hot, har'),
    "the goat's milk production dropped": ('animal_facts', 'Keeping a goat in milk: milk h'),
    'the buck smells terrible': ('animal_facts', "A buck's smell is normal in ru"),
    'the goat is losing hair': ('animal_facts', 'A goat losing hair: often lice'),
    'the goat has lice': ('animal_facts', 'A goat losing hair: often lice'),
    'the goat is coughing after eating': ('animal_facts', 'A coughing goat or sheep: dust'),
    'the goat is rubbing on the fence': ('animal_facts', 'A goat losing hair: often lice'),
    'the goat is yelling all day': ('animal_facts', 'A goat yelling all day: a doe '),
    'the goats are eating the bark off the trees': ('animal_facts', 'Stock eating bark: usually sho'),
    "the goat's horns are growing into her head": ('animal_facts', 'Horns or scurs growing into a '),
    'the goat is shivering': ('animal_facts', 'A shivering goat or sheep: tak'),
}

# everyday sentences near the new routes, none a goat trouble
NEARBY = [
    'the rabbit buck smells terrible',
    'the deer buck smells',
    'the dog has a lump on her neck',
    'I have a lump on my neck',
    'the kids are yelling all day',
    'the neighbors are yelling all day',
    "my kid won't eat",
    "the kids won't eat their dinner",
    "the baby won't nurse",
    "the puppy won't nurse",
    'the dog is shivering',
    "I'm shivering",
    'the dog is rubbing on the fence',
    'the cat is losing hair',
    'the ram is butting me',
    'my teeth are growing in crooked',
    "the cow's udder is lopsided",
    # 'the horse is shivering' has its own horse answer since sweep 433 (never the goat one)
    'the bull is head butting the fence',
    'the bark is peeling off the tree',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_goat_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_goat_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the rabbit buck smells terrible", "the deer buck smells", "my kid won't eat",
                                  "I have a lump on my neck", "the kids are yelling all day"])
def test_rabbit_and_deer_bucks_children_and_people_get_no_new_goat_answer(said):
    answer = animal_facts.say(None, said) or ""
    assert not answer.startswith(("A buck's smell", "A newborn kid or lamb", "A lump on a goat's", "A goat yelling"))


def test_no_hundred_and_seventh_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
