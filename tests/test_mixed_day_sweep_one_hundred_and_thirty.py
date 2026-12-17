"""The hundred-and-thirtieth mixed day sweep: hunting and fishing, said as they are.

What it is: the tests for a hundred-and-thirtieth mixed sweep (2026-12-17), in which 21 of 30 hunting and fishing
sentences went to the model ("my rifle isn't sighted in", "the deer ran off after I shot it", "my tree stand is
wobbly", "the ice is too thin to fish") and "I got buck fever" was noted as something done.
What it does: checks that each reaches core/woods_rules' answer through a route of hunting and fishing statements
(gated on the table having an answer), the new rows (`HUNT_TWO`), that gamey or tough game and a dull skinning knife
reach the kitchen's answers and deer in the garden the garden's, that "I got buck fever" is a trouble rather than
"Noted" (core/did_it), that the ice row never answers ice cream, and that nearby sentences ("I lost my keys", "the
ice is melting", "the traps are in the barn") aren't routed to the woods.
How: `_own_tool_for` picks the tool and the tables are called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import did_it  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the fish keep stealing my bait': "Fish stealing the bait: they'r",
    'I keep losing fish at the net': 'Losing fish near the net: a du',
    'my reel is backlashing': 'Fishing line that keeps tangli',
    "I can't find any deer": 'Finding deer: scout for fresh ',
    'the deer keep seeing me': 'Deer seeing or smelling you: h',
    "my rifle isn't sighted in": 'Sighting in a rifle: on a stea',
    'my scope is fogging up': 'A scope fogging on the outside',
    'I missed a deer': 'After a miss: first go look wh',
    'the deer ran off after I shot it': 'A deer that ran after the shot',
    'my tree stand is wobbly': 'A wobbly tree stand: get down ',
    'I got buck fever': 'Buck fever is just adrenaline.',
    "the turkeys won't come to my call": 'Turkeys not coming to a call: ',
    'the rabbits are hard to find': 'Finding rabbits: brush piles, ',
    'the hooks keep rusting': 'Rusting hooks: dry the tackle ',
    'the ice is too thin to fish': 'Ice: stay off under 4 inches o',
    "the trap isn't catching anything": 'Traps or snares coming up empt',
    'the snare came up empty': 'Traps or snares coming up empt',
    'my bow is shooting high': 'A bow shooting high: move the ',
    'the arrows are flying sideways': 'Arrows flying sideways or wobb',
    'I need a hunting license': 'A hunting or fishing license c',
}

# sentence -> the tool that already had its answer
ELSEWHERE = {
    "the meat smells gamey": "making_food",
    "the squirrel meat is tough": "making_food",
    "my knife is dull for skinning": "making_food",
    "the deer are eating my garden": "garden_trouble",
}

# nearby sentences, none of them the woods'
NEARBY = ["I need a new truck", "I lost my keys", "the ice is melting", "the deer are beautiful", "I missed the bus",
          "the line at the store was long", "my gun safe is full", "the turkeys are roosting",
          "the hooks are in the tackle box", "my rabbits are breeding", "the traps are in the barn",
          "I need to lose 20 minutes a day on email", "I got a new job", "I have a question"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_hunting_or_fishing_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("woods_rule", True)
    assert woods_rule(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", sorted(ELSEWHERE))
def test_game_meat_a_skinning_knife_and_deer_in_the_garden_reach_their_own_answers(said):
    assert _own_tool_for(SimpleNamespace(), said) == (ELSEWHERE[said], True)


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_never_given_a_woods_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("woods_rule", True)


def test_buck_fever_is_a_trouble_never_noted_as_done():
    said = "i got buck fever"
    assert did_it._TROUBLE_LEAD.match(said) and did_it._TROUBLE.search(said)


@pytest.mark.parametrize("said", ["is the ice cream safe", "the ice maker is thin"])
def test_the_ice_row_never_answers_the_kitchens_ice(said):
    assert woods_rule(None, said) is None


def test_thin_ice_says_four_inches_and_never_alone():
    answer = woods_rule(None, "the ice is too thin to fish")
    assert "under 4 inches" in answer and "never alone" in answer


def test_no_hundred_and_thirtieth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in woods_rule(None, said)
