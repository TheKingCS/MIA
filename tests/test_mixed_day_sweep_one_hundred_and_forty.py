"""The hundred-and-fortieth mixed day sweep: plumbing, said as it is.

What it is: the tests for a hundred-and-fortieth mixed sweep (2026-12-17), in which 8 of 30 plumbing and septic
sentences went to the model ("there's water under the sink", "the hose bib leaks when the hose is on", "the
dishwasher drain is backing into the sink").
What it does: checks that each reaches core/house_fixes' answer through a route of plumbing statements (gated on the
table having an answer), the new rows (`PLUMBING_FOUR`), that a spigot and a gurgle said first share the older
answers rather than copies, and that plain statements ("my pipes are in the basement", "the hose is leaking") and a
question about his own records ("when was the septic last pumped") aren't routed.
How: `_own_tool_for` picks the tool and the table is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the pipes are banging when I shut the water off': 'Banging pipes when a tap or th',  # water hammer's own row: sweep 483
    "there's water under the sink": 'Water under the sink: empty th',
    'the washing machine drain overflows': "A washer's standpipe overflowi",
    'the pipes are sweating in the basement': 'Sweating pipes: cold water pip',
    'the gurgling sound in the drain': 'A gurgling drain: air being pu',
    'the hose bib leaks when the hose is on': 'A leaking outside faucet: drip',
    'the dishwasher drain is backing into the sink': 'A dishwasher draining into the',
    "there's water under the bathroom sink": 'Water under the sink: empty th',
    'the spigot is dripping': 'A leaking outside faucet: drip',
    'the dishwasher drains into the sink': 'A dishwasher draining into the',
}

# plain statements, other machines' water and his own records, none routed here
NEARBY = ["my pipes are in the basement", "the hose is leaking", "there's water under the fridge",
          "there's water under the dishwasher", "when was the septic last pumped", "the sink is new"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_plumbing_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("house_fix", True)
    assert house_fix(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_plain_statements_and_records_questions_are_never_given_a_plumbing_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "house_fix"


def test_a_spigot_and_an_outside_faucet_get_the_one_same_answer():
    assert house_fix(None, "the spigot is dripping") == house_fix(None, "the outside faucet leaks")


def test_a_gurgle_said_before_the_drain_gets_the_older_gurgling_answer():
    assert house_fix(None, "the gurgling sound in the drain") == house_fix(None, "my drain is gurgling")
