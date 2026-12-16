"""The hundred-and-ninth mixed day sweep: pigs said as they are.

What it is: the tests for a hundred-and-ninth mixed sweep (2026-12-16), in which 22 of 30 pig troubles said as
statements ("the sow won't let the piglets nurse", "the pig has a swollen ear", "the pigs aren't growing") went to the
model, twelve with an answer MIA already had (a cough, heat stress, cold piglets, a crushed piglet, lice, mange, smell,
heat, panting, flaky skin, tail biting, butcher time) that only took the question form.
What it does: checks that each has a route and its answer (PIGS_TWO rows in core/animal_facts.py, and the older pig
rows widened to take the plain sentence); that guinea pigs, a person's hernia and bacon get none of the pig answers;
and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "animal_facts": lambda said: animal_facts.say(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the pigs are rooting up the pasture': ('animal_facts', "Pigs root: it's what they're b"),
    'the pig has a cough': ('animal_facts', 'A coughing pig: a few coughs a'),
    'the pigs are fighting': ('animal_facts', 'Pigs fighting: some shoving so'),
    'the pig is limping': ('animal_facts', 'A lame pig: look at the feet f'),
    'the pig has diarrhea': ('animal_facts', 'A pig with diarrhea: keep it d'),
    'the pig is sunburned': ('animal_facts', 'A sunburned pig: pigs have lit'),
    'the pigs are too hot': ('animal_facts', 'Heat stress in pigs: fast, ope'),
    'the piglets are cold': ('animal_facts', 'Keeping piglets warm: newborns'),
    'the sow laid on a piglet': ('animal_facts', 'A sow lying on her piglets: mo'),
    "the sow won't let the piglets nurse": ('animal_facts', "A sow that won't let her pigle"),
    'the piglets have diarrhea': ('animal_facts', 'Piglets with diarrhea (scours)'),
    'the pig has lice': ('animal_facts', 'A pig scratching all the time:'),
    'the pig has mange': ('animal_facts', 'A pig scratching all the time:'),
    'the pig keeps tipping over the water': ('animal_facts', 'Pigs tipping their water: they'),
    'the pigs got out': ('animal_facts', 'Pigs out: they follow a feed b'),
    'the pig is biting': ('animal_facts', 'A pig that bites people: pigs '),
    'the pigs smell bad': ('animal_facts', 'Keeping pig smell down: give t'),
    'the pig is losing weight': ('animal_facts', 'A pig losing weight or not gro'),
    'the pig has a hernia': ('animal_facts', 'A hernia on a pig: a soft bulg'),
    'the pig is in heat': ('animal_facts', 'A sow in heat (every 21 days, '),
    'the boar is aggressive': ('animal_facts', 'An aggressive boar is dangerou'),
    'the pigs are eating their bedding': ('animal_facts', 'Pigs eating their bedding or c'),
    'the pig has a swollen ear': ('animal_facts', "A pig's swollen, puffy ear is "),
    'the pig is shaking': ('animal_facts', 'A shaking pig: take its temper'),
    'the pig is panting': ('animal_facts', 'Heat stress in pigs: fast, ope'),
    "the pig's skin is flaky": ('animal_facts', 'A pig scratching all the time:'),
    "the pigs are chewing on each other's tails": ('animal_facts', 'Tail biting in pigs: boredom, '),
    "the pigs aren't growing": ('animal_facts', 'A pig losing weight or not gro'),
    'the pig is ready to butcher': ('animal_facts', 'A pig takes about 6 months fro'),
}

# everyday sentences near the new routes, none a pig trouble
NEARBY = [
    'the guinea pig is shaking',
    'the guinea pigs smell bad',
    'the guinea pig has mites',
    'the kid is biting',
    'the baby is biting',
    'the dog is losing weight',
    "I'm not growing",
    'the baby has a hernia',
    'I have a hernia',
    'my uncle is aggressive',
    'the dog is eating the bedding',
    'the dog has a swollen ear',
    'my ear is swollen',
    'the cat tipped over the water',
    'the dog is panting',
    'the bacon smells bad',
    'the pork chops smell bad',
    'my skin is flaky',
    'the dog is shaking',
    'the piggy bank is full',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_pig_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_pig_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the guinea pig is shaking", "the guinea pigs smell bad", "the guinea pig has mites",
                                  "I have a hernia", "the bacon smells bad", "my uncle is aggressive"])
def test_guinea_pigs_people_and_bacon_get_no_pig_answer(said):
    answer = animal_facts.say(None, said) or ""
    assert not answer.startswith(("A shaking pig", "Keeping pig smell", "A pig scratching", "A hernia on a pig",
                                  "An aggressive boar"))


def test_no_hundred_and_ninth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
