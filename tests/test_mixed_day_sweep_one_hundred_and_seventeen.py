"""The hundred-and-seventeenth mixed day sweep: the weather said as it is.

What it is: the tests for a hundred-and-seventeenth mixed sweep (2026-12-16), in which 17 of 30 weather sentences
("there's a frost coming", "the power might go out tonight", "a tornado watch is out", "it's too cold for the goats")
went to the model.
What it does: checks that each has a route and its answer (core/offgrid_rules.py's WEATHER_TWO rows, a frost coming
and a hot week given the freeze's and the heat's own answers and pollen core/body_sums' allergies answer), and that
nearby everyday sentences (dry skin, a foggy head, a frozen screen, a dog that knocked a fence) aren't routed to it.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import body_sums, offgrid_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "offgrid_rule": lambda said: offgrid_rules.offgrid_rule(None, said),
    "body_rule": body_sums.body_rule,
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "there's a frost coming": ('offgrid_rule', 'A freeze tonight, a quick roun'),
    "it's going to snow tomorrow": ('offgrid_rule', 'Snow on the way, a quick round'),
    "it's really windy today": ('offgrid_rule', 'A windy day: tie down or bring'),
    "it's going to be really hot this week": ('offgrid_rule', 'A heat wave for the animals: s'),
    "it hasn't rained in weeks": ('offgrid_rule', 'A dry spell: water the garden '),
    'the power might go out tonight': ('offgrid_rule', 'If the power might go out: cha'),
    'a tornado watch is out': ('offgrid_rule', 'A tornado watch means the weat'),
    "it's going to be below zero": ('offgrid_rule', 'Below zero: drip the faucets o'),
    "there's a drought": ('offgrid_rule', 'A dry spell: water the garden '),
    "it's too cold for the goats": ('offgrid_rule', 'Cold for the animals: most liv'),
    'the wind knocked over the fence': ('offgrid_rule', 'The wind took a fence down: ge'),
    'the driveway is icy': ('offgrid_rule', 'Icy roads: stay home if you ca'),
    "there's a lot of pollen today": ('body_rule', 'Bad allergies: a non-drowsy an'),
    'the air quality is bad today': ('offgrid_rule', 'Bad air (smoke or ozone): stay'),
    "it's foggy": ('offgrid_rule', 'Driving in fog: low beams (hig'),
}

# everyday sentences near the new routes, none the weather
NEARBY = [
    'my skin is dry',
    'the cake is dry',
    "it's foggy in my head",
    'my brain is foggy',
    'the coffee is too hot',
    'the market might close',
    'my phone might die',
    'the meeting is frozen',
    'the screen is frozen',
    'my hands are frozen',
    "I'm too cold",
    'the soup is too cold',
    'the dog knocked over the fence',
    'the water is deep',
    'the movie is really deep',
    'the joke went over',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_weather_sentence_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_the_weather_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


def test_a_tornado_watch_says_how_it_differs_from_a_warning():
    assert "a warning means" in TOOLS["offgrid_rule"]("a tornado watch is out")


def test_no_hundred_and_seventeenth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
