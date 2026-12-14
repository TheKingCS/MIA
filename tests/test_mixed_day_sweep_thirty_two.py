"""The thirty-second mixed day sweep: 30 livestock and poultry troubles said as they are, each to its answer.

What it is: the tests for a thirty-second mixed sweep (2026-12-14), in which 17 of 30 troubles with goats, sheep,
cattle, pigs, horses, rabbits and birds said as statements ("the goat is limping", "the calf won't nurse", "my
turkey is sneezing") went to the model, and a cow's mastitis got the goat's answer.
What it does: checks each has a route and its answer: core/animal_facts.py's new STOCK_THREE rows (a lame goat or
sheep, a cow's let-down and mastitis, a calf not nursing, a coughing pig, pigs fighting, a horse off its feed, pale
eyelids, a weak lamb, a pale comb, a sneezing bird), fly strike, lice, bumblefoot and a goat's cough widened; and
that everyday animal sentences, and children ("the kids are coughing"), aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_care, animal_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"animal_facts": lambda w: animal_facts.say(None, w), "animal_care": lambda w: animal_care.care_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the goat is limping': ('animal_facts', 'A lame goat or sheep: catch it'),
    'the sheep has maggots': ('animal_facts', 'Fly strike: blowflies lay eggs'),
    "the cow won't let down her milk": ('animal_facts', "A cow that won't let her milk "),
    'the cow has mastitis': ('animal_facts', 'Mastitis in a cow: a hot, hard'),
    "the calf won't nurse": ('animal_facts', "A calf that won't nurse: the f"),
    'the pig is coughing': ('animal_facts', 'A coughing pig: a few coughs a'),
    'my pigs are fighting': ('animal_facts', 'Pigs fighting: some shoving so'),
    'my chicken has a swollen foot': ('animal_facts', 'Bumblefoot is a staph infectio'),
    'the chicken has mites': ('animal_facts', 'Mites or lice on chickens: che'),
    'the goat has lice': ('animal_facts', 'A goat losing hair: often lice'),
    "the horse won't eat": ('animal_facts', 'A horse off its feed can be co'),
    'the rabbit has sore hocks': ('animal_facts', 'Sore hocks: sores and lost fur'),
    "the goat's eyes are pale": ('animal_facts', 'Pale eyelids in a goat or shee'),
    'the lamb is weak': ('animal_facts', 'A weak lamb or kid: feel insid'),
    'the goat kid has scours': ('animal_care', 'Diarrhea (scours) in a goat: c'),
    "the chicken's comb is pale": ('animal_facts', "A pale comb: a hen that's stop"),
    'my turkey is sneezing': ('animal_facts', 'A sneezing bird: a sneeze now '),
}

# everyday sentences near the new routes, none an animal's trouble; children are never a goat's kids
NEARBY = ["the goat is cute", "the cow is pregnant", "the calf is born", "the pig is big", "my pigs are happy",
          "the horse ate", "the lamb is playing", "my turkey is huge", "the chicken's comb is red",
          "the kids are coughing", "the kids are fighting", "my kid is weak", "the sheep is sheared"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_livestock_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_livestock_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


@pytest.mark.parametrize("said", ["the kids are weak", "the kids are coughing", "why does my horse go lame"])
def test_a_child_or_a_horse_never_gets_a_goats_or_lambs_answer(said):
    answer = animal_facts.say(None, said)
    assert not answer.startswith(("A weak lamb", "A coughing goat", "A lame goat"))


def test_a_cows_mastitis_gets_the_cows_answer_not_the_goats():
    assert animal_facts.say(None, "the cow has mastitis").startswith("Mastitis in a cow")


def test_no_thirty_second_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
