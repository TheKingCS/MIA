"""The hundred-and-forty-third mixed day sweep: rabbits, said as they are.

What it is: the tests for a hundred-and-forty-third mixed sweep (2026-12-17), in which 14 of 30 rabbit sentences went
to the model ("the rabbit has mites in her ears", "the kits are out of the nest", "the rabbit is thumping"), and a head
tilt and sneezing got core/animal_care's general sick rabbit answer though a fitting one existed.
What it does: checks that each reaches its answer through a route of rabbit statements (gated on `say`) or
animal_care's own route, the new rows (`RABBITS_THREE`, its nest box eye row ahead of the older rabbit rows), that
animal_care now gives core/animal_facts' wry neck and sneezing answers rather than the general one while a sick rabbit
still gets the general one, and that plain statements, rabbit as food, breeding and a bite aren't routed.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_care import care_rule  # noqa: E402
from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"animal_facts": lambda said: say(None, said), "animal_care": lambda said: care_rule(None, said)}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the rabbit has mites in her ears': ('animal_facts', 'Ear mites in rabbits: brown cr'),
    "the doe didn't make a nest": ('animal_facts', "A doe that hasn't made a nest:"),
    'the kits are out of the nest': ('animal_facts', 'Kits out of the nest: under ab'),
    'the rabbit is losing fur': ('animal_facts', 'A rabbit losing fur: molting ('),
    'the rabbit is chewing the cage': ('animal_facts', 'A rabbit chewing the cage bars'),
    'the rabbit is fat': ('animal_facts', 'A fat rabbit: cut pellets to a'),
    'the rabbit is thumping': ('animal_facts', "Thumping is a rabbit's alarm: "),
    'the rabbit cage smells like ammonia': ('animal_facts', 'An ammonia smell in a rabbitry'),
    "the rabbit won't eat pellets": ('animal_facts', "A rabbit that won't eat its pe"),
    'the rabbit is pulling her fur out': ('animal_facts', 'A doe pulling her fur out is u'),
    'the rabbit has a lump on her face': ('animal_facts', "A lump on a rabbit's jaw is mo"),
    'the rabbit is drinking a lot': ('animal_facts', 'A rabbit drinking more than us'),
    'the kits have swollen eyes': ('animal_facts', 'Kits with swollen eyes before '),
    'the rabbit has a head tilt': ('animal_care', 'Wry neck (head tilt) in rabbit'),
    'the rabbit is sneezing': ('animal_care', 'A rabbit sneezing now and then'),
}

# plain statements, rabbit as food, breeding and a bite: none routed to these tools
NEARBY = ["the rabbit is in the hutch", "the rabbit stew is ready", "the rabbit is due Friday", "the bunny is cute",
          "my rabbit bit me", "the rabbit is fried", "the rabbit is sleeping", "the doe is bred"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_rabbit_trouble_said_as_it_is_gets_its_answer(said):
    tool, start = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_plain_rabbit_statements_are_never_given_a_rabbit_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] not in TOOLS


def test_animal_care_gives_the_rabbit_tables_answers_for_a_head_tilt_and_sneezing():
    assert care_rule(None, "my rabbit has a head tilt, what do I do?").startswith("Wry neck")
    assert care_rule(None, "why is my rabbit sneezing?").startswith("A rabbit sneezing")
    assert care_rule(None, "the rabbit is sick").startswith("A rabbit that stops eating")


def test_swollen_kit_eyes_are_nest_box_eye_and_when_they_open_is_still_answered():
    assert "nest box eye" in say(None, "the kits have swollen eyes")
    assert say(None, "when do kits open their eyes").startswith("Kits open their eyes")
