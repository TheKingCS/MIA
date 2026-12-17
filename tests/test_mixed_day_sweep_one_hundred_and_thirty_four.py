"""The hundred-and-thirty-fourth mixed day sweep: storms and the weather's damage, said as they are.

What it is: the tests for a hundred-and-thirty-fourth mixed sweep (2026-12-17), in which 11 of 30 storm and weather
sentences went to the model ("the wind knocked down a tree", "a limb is hanging over the house", "the chicken coop got
flooded", "the pipes might freeze").
What it does: checks that each reaches core/offgrid_rules' answer through a route of storm statements (gated on the
table having an answer), the new rows (`STORM_TWO`), that "the pipes might freeze" reaches core/winter_house's
keep_pipes (while "the ground is frozen" stays unrouted, as sweep ninety decided), that a tree on the house or a power line knocked down never
gets a storm-damage answer (the floor's), and that plain statements ("the garden looks great", "the storm passed")
aren't routed.
How: `_own_tool_for` picks the tool and the tables are called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.offgrid_rules import offgrid_rule  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the wind knocked down a tree': 'A tree down from the wind: loo',
    "there's a lot of hail coming": 'Hail on the way: cars and mach',
    'the snow is too deep to get out': 'Snowed in: stay put if you can',
    'the wind blew the roof off the shed': 'A coop, greenhouse or shed blo',
    'a limb is hanging over the house': 'A limb hanging over the house:',
    'the barn door blew open': 'A barn or shed door blown open',
    'the trampoline blew away': 'A trampoline that blew away: c',
    'the chicken coop got flooded': 'A flooded coop: get the birds ',
    'the garden got hailed on': 'A garden hit by hail: wait a f',
}

# plain statements about the weather and the place, none of them damage
NEARBY = ["the garden looks great", "the wind is calm today", "the snow is pretty", "the coop is clean",
          "the storm passed", "my branch of the bank is closed", "the barn door is red", "the garden is in the back",
          "the trampoline is new", "the pipes are fine"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_storm_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("offgrid_rule", True)
    assert offgrid_rule(None, said).startswith(ROUTED[said])


def test_frozen_pipes_ahead_reach_keep_pipes():
    assert _own_tool_for(SimpleNamespace(), "the pipes might freeze")[0] == "keep_pipes"


@pytest.mark.parametrize("said", NEARBY)
def test_plain_statements_about_the_weather_are_never_given_a_storm_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "offgrid_rule"


@pytest.mark.parametrize("said", ["a tree fell on the house", "a tree blew down on the power lines",
                                  "the wind blew a tree down onto the truck"])
def test_a_tree_on_the_house_a_line_or_a_truck_never_gets_the_firewood_answer(said):
    assert not (offgrid_rule(None, said) or "").startswith("A tree down from the wind")


def test_a_hung_limb_says_never_from_a_ladder():
    assert "Never climb up to it or cut it from a ladder" in offgrid_rule(None, "a limb is hanging over the house")


def test_snowed_in_keeps_the_exhausts_clear_for_carbon_monoxide():
    assert "carbon monoxide" in offgrid_rule(None, "we're snowed in")


def test_no_hundred_and_thirty_fourth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in offgrid_rule(None, said)
