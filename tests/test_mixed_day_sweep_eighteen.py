"""The eighteenth mixed day sweep: 30 stock troubles said as they are, each to its answer.

What it is: the tests for an eighteenth mixed sweep (2026-12-14), in which 19 of 30 troubles with the animals said
as statements ("the chickens are eating their eggs", "my goat has diarrhea") went to the
model, and "the sheep have foot rot" got a ewe's gestation (core/animal_facts.say's last answer for an animal named).
What it does: checks each has a route and its answer: new core/animal_care.py rows (a goat's scours, hens
eating eggs, blood on eggs, a hen's bare bottom, chicks pecking, overgrown hooves, a doe in heat, a cow that won't let
her calf nurse, stock that keeps getting out ("the goats got out again" stays news, tests/test_code_routes_corpus.py), a frozen trough, a coughing goat or horse, rabbits fighting, barn cats' litters),
and animal_facts' own answers for foot rot (now "the sheep" too), a broody hen, shearing, pigs rooting, a limping duck and a queenless hive; and that
the rows each name their own animal (a cow's cough or a lamb's scours isn't a goat's).
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_care, animal_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"animal_care": lambda w: animal_care.care_rule(None, w),
         "animal_facts": lambda w: animal_facts.say(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'my goats keep getting out': ('animal_care', 'Animals that keep getting out:'),
    'the chickens are eating their eggs': ('animal_care', 'Hens eating eggs: find the cau'),
    "there's a broody hen": ('animal_facts', 'A broody hen stays on the nest'),
    'my goat has diarrhea': ('animal_care', 'Diarrhea (scours) in a goat: c'),
    'the sheep need shearing': ('animal_facts', 'Sheep with wool are shorn abou'),
    'the pigs keep rooting under the fence': ('animal_facts', "Pigs root: it's what they're b"),
    "the cow's water trough froze": ('animal_care', 'A frozen trough: break the ice'),
    'my duck is limping': ('animal_facts', 'A limping duck: look at the fo'),
    'the goats are coughing': ('animal_care', 'A coughing goat or horse: take'),
    'the rabbits are fighting': ('animal_care', 'Rabbits fighting: separate the'),
    'my hen has a bare bottom': ('animal_care', 'A hen with a bare bottom: look'),
    'the barn cats keep having kittens': ('animal_care', 'Barn cats that keep having kit'),
    "there's blood on the eggs": ('animal_care', 'Blood on the outside of an egg'),
    "the goat's hooves are overgrown": ('animal_care', 'Overgrown hooves: trim them no'),
    'my hive is queenless': ('animal_facts', 'Signs a hive is queenless: no '),
    "the cow won't let the calf nurse": ('animal_care', "A cow that won't let her calf "),
    'the chicks are pecking each other': ('animal_care', 'Chicks pecking each other: usu'),
    'my goat is in heat': ('animal_care', 'A doe in heat: tail flagging, '),
    'the horse has a cough': ('animal_care', 'A coughing goat or horse: take'),
    'there are flies everywhere in the barn': ('animal_care', 'Flies, by their source: clean '),
    'the sheep have foot rot': ('animal_facts', 'Treating foot rot: pull the lam'),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_stock_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", ["the sheep have foot rot", "the goats have foot rot"])
def test_foot_rot_never_gets_a_gestation(said):
    assert "carries about" not in TOOLS[_own_tool_for(SimpleNamespace(), said)[0]](said)


@pytest.mark.parametrize("said, wrong", [("my cow is coughing", "A coughing goat"), ("the lamb has scours", "in a goat"),
                                         ("the ewe won't let the lamb nurse", "A cow that")])
def test_each_new_row_keeps_to_the_animal_it_names(said, wrong):
    assert wrong not in (animal_care.care_rule(None, said) or "")


def test_no_eighteenth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
