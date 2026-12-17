"""The hundred-and-twenty-sixth mixed day sweep: the yard and outdoor gear, said as they are.

What it is: the tests for a hundred-and-twenty-sixth mixed sweep (2026-12-17), in which 11 of 30 outdoor chore
sentences went to the model: "the chainsaw chain is dull", "the yard has moles", "the fence post is loose", "the log
splitter is leaking", "there's poison ivy along the fence" and others.
What it does: checks that each reaches its answer, the outdoor gear's in core/equipment_rules (a new `EQUIP_TWO`: a dull
or thrown chainsaw chain, a leaking log splitter) and the land's in core/land_rules (a new `LAND_THREE`: moles, gravel
washing out, getting rid of poison ivy), that "I need to clear brush" is answered rather than noted as done
(core/did_it), that a poison ivy rash ("I got poison ivy in the yard") never gets the plant's answer, and that nearby
sentences (a gate's chain, a bike's chain, a dog's moles) aren't routed.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import did_it, equipment_rules, land_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
GEAR = {
    'the chainsaw keeps dying': 'A chainsaw that keeps stalling',
    'the chainsaw chain is dull': 'A dull chainsaw chain: it make',
    'the chain keeps coming off the chainsaw': 'A chainsaw chain that keeps co',
    'the mower leaves strips of uncut grass': 'A mower leaving strips of uncu',
    'the log splitter is leaking': 'A leaking log splitter: shut i',
}
LAND = {
    'the yard has moles': "Moles in the yard: they're aft",
    'the fence post is loose': 'A loose fence post: dig around',
    'I need to clear brush': 'Clearing brush: cut it first (',
    'the gravel is washing out': 'Gravel washing out: the water ',
    "the stump won't rot": 'Removing a stump: grind it (a ',
    "there's poison ivy along the fence": 'Getting rid of poison ivy: lon',
}

# nearby sentences, none of them the yard's or its gear's
NEARBY = [
    "I got poison ivy in the yard",
    "the chain on the gate came off",
    "my chain came off the bike",
    "the dog has moles",
    "the yard has dogs",
    "the hens are dying",
]


@pytest.mark.parametrize("said", sorted(GEAR))
def test_each_outdoor_gear_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("equipment_rule", True)
    assert equipment_rules.equipment_rule(None, said).startswith(GEAR[said])


@pytest.mark.parametrize("said", sorted(LAND))
def test_each_yard_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("land_rule", True)
    assert land_rules.land_rule(None, said).startswith(LAND[said])


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_never_given_a_yard_or_gear_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in (("land_rule", True), ("equipment_rule", True))


def test_needing_to_clear_brush_is_a_trouble_to_answer_never_a_thing_done():
    said = "i need to clear brush"
    assert did_it._TROUBLE_LEAD.match(said) and did_it._TROUBLE.search(said)


def test_a_leaking_splitter_warns_of_oil_through_skin():
    assert "never a hand" in equipment_rules.equipment_rule(None, "the log splitter is leaking")


def test_no_hundred_and_twenty_sixth_sweep_answer_carries_a_dated_sweep_note():
    for said in GEAR:
        assert "sweep, 20" not in equipment_rules.equipment_rule(None, said)
    for said in LAND:
        assert "sweep, 20" not in land_rules.land_rule(None, said)
