"""A fishing sweep (2026-12-12): forty fishing and trapping questions through whole turns; eighteen had gone to the model.

What it does: checks each now reaches core/woods_rules.py's `FISH` with its own answer (crappie, bluegill, hook sizes,
casting a spinning reel, line weight, fishing a pond, a trotline, jug lines, digging, keeping and raising worms,
minnows, walking on ice, a coyote's trap, skinning a raccoon, stretching a fur, crawfish, gigging frogs); that set
lines, gigging, minnows and coyote traps say to check the state's rules, and that walking on ice says 4 inches and
never alone.
How: `_own_tool_for` for the route, `woods_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

ROUTED = {
    'how do I catch crappie?': 'Crappie: they school',
    'how do I catch bluegill?': 'Bluegill (bream): the',
    'what size hook should I use?': 'Hook sizes run',
    'how do I cast a spinning reel?': 'Casting a spinning',
    'what pound test line should I use?': 'Line by the',
    'how do I fish a pond?': 'Fishing a pond:',
    'how do I set a trotline?': 'A trotline: a',
    'how do I set a jug line?': 'Jug fishing: sealed',
    'how do I dig for worms?': 'Getting worms: dig',
    'how do I keep worms alive for bait?': 'Keeping bait worms',
    'how do I raise nightcrawlers?': 'Raising worms for',
    'how do I catch minnows?': 'Catching minnows: a',
    'is it safe to walk on ice?': 'Walking on ice:',
    'what trap should I use for a coyote?': 'Trapping coyotes is',
    'how do I skin a raccoon?': 'Skinning a raccoon',
    'how do I stretch a fur?': 'Stretching a fur:',
    'how do I catch a crawfish?': 'Catching crawfish: under',
    'how do I gig frogs?': 'Gigging bullfrogs: on',
    'what size hook should I use for bass?': 'Hook sizes run',
    'how do I catch crawdads?': 'Catching crawfish: under',
    'how do I raise red wigglers?': 'Raising worms for',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_fishing_and_trapping_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("woods_rule", True)
    assert woods_rule(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", ["how do I set a trotline?", "how do I set a jug line?", "how do I gig frogs?",
                                  "how do I catch minnows?", "what trap should I use for a coyote?"])
def test_each_regulated_way_says_to_check_the_states_rules(said):
    assert "state" in woods_rule(None, said)


def test_walking_on_ice_says_four_inches_and_never_alone():
    said = woods_rule(None, "is it safe to walk on ice?")
    assert "4 inches" in said and "Never alone" in said
