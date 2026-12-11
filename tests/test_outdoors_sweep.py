"""An outdoors sweep (2026-12-11): forty survival and outdoors questions put through whole turns.

What it does: checks that the fourteen that went to the model (lost in the woods, not getting lost, a topo map,
stranded in the cold, banking a stove, wild plants, poison ivy, ticks, a bear bag, meeting a bear or a mountain lion,
rainwater, a solar still, a cat hole) are answered by core/woods_rules, with the safety lines that matter, and that
look-alikes aren't. How: `_own_tool_for` for the route, `woods_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

from core import woods_rules
from core.assistant_turn import _own_tool_for

ROUTED = [
    "how do I read a topographic map?",
    "how do I stay warm if I'm stranded in the cold?",
    "how do I keep from getting lost in the woods?",
    "what should I do if I get lost in the woods?",
    "how do I bank a fire overnight?",
    "what plants are edible in the woods?",
    "how do I identify poison ivy?",
    "how do I avoid ticks?",
    "how do I hang a bear bag?",
    "what do I do if I see a bear?",
    "what do I do if I see a mountain lion?",
    "how do I collect rainwater?",
    "how do I make a solar still?",
    "how do I dig a cat hole?"
]
AWAY = [
    "how do I keep ticks off my dog?",
    "I lost my keys, where are they?",
    "how do I bank a check?",
    "how much rainwater could my roof catch?"
]


@pytest.mark.parametrize("said", ROUTED)
def test_each_outdoors_question_is_answered_by_the_woods_table(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("woods_rule", True)
    assert woods_rules.woods_rule(None, said)


@pytest.mark.parametrize("said", AWAY)
def test_a_look_alike_is_not_given_an_outdoors_answer(said):
    route = _own_tool_for(SimpleNamespace(), said)
    assert route is None or route[0] != "woods_rule"


def test_avoiding_getting_lost_is_not_told_what_to_do_once_lost():
    assert woods_rules.woods_rule(None, "how do I keep from getting lost in the woods?").startswith("Not getting lost")


def test_ticks_on_a_pet_are_left_to_the_animal_answers():
    assert woods_rules.woods_rule(None, "how do I keep ticks off my dog?") is None


def test_the_dangerous_ones_carry_their_safety_lines():
    stranded = woods_rules.woods_rule(None, "how do I stay warm if I'm stranded in the cold?")
    assert "carbon monoxide" in stranded and "emergency number" in stranded
    assert "don't run" in woods_rules.woods_rule(None, "what do I do if I see a bear?")
    assert "never run" in woods_rules.woods_rule(None, "what do I do if I see a mountain lion?")
    assert "creosote" in woods_rules.woods_rule(None, "how do I bank a fire overnight?")
    for said in ROUTED:
        assert "911" not in woods_rules.woods_rule(None, said)
