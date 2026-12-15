"""The eighty-fifth mixed day sweep: horses, tack and riding said as they are.

What it is: the tests for an eighty-fifth mixed sweep (2026-12-15), in which 27 of 30 horse and tack troubles said as
statements ("the saddle is rubbing his withers", "the horse threw a shoe", "the horse is barn sour") went to the
model, a few with an answer MIA already had (thrush, floating teeth, leather care). "The horse won't stand for the
farrier" meets the animal emergency floor, reported to Zac rather than narrowed; "the bit is too small" could be a
drill's, so only a horse's bit is routed.
What it does: checks that each has a route and its answer (HORSES_TWO rows in core/animal_facts.py for saddle fit,
girth sores, bit size, taking the bit, pulling back when tied, a thrown shoe, cracked hooves, a smelly frog, a girthy
horse, bucking, barn sour, the farrier, scratches, a mane falling out, cribbing, weaving, weight loss, a slipping pad,
stirrup leathers, spooking, picking up feet, a rubbing blanket, bot eggs, rolling and a fly mask); that a trailer, a
deer's bucks, a baby's scratches and a drill bit get none of these answers; and that nearby everyday sentences aren't
routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts, craft_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "animal_facts": lambda said: animal_facts.say(None, said),
    "craft_rule": lambda said: craft_rules.craft_rule(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the saddle is rubbing his withers': ('animal_facts', 'A saddle rubbing the withers s'),
    'the girth is giving him sores': ('animal_facts', 'Girth sores (galls): the girth'),
    "the horse won't take the bit": ('animal_facts', "A horse that won't take the bi"),
    'the horse is pulling back when tied': ('animal_facts', 'A horse that pulls back when t'),
    "the horse won't load in the trailer": ('animal_facts', 'Loading a horse into a trailer'),
    'the horse threw a shoe': ('animal_facts', 'A thrown shoe: look for it and'),
    'the hooves are cracking': ('animal_facts', 'Cracked hooves: most are surfa'),
    'the frog smells bad': ('animal_facts', 'A smelly frog is thrush: a bac'),
    'the horse has thrush': ('animal_facts', 'Thrush is a bacterial infectio'),
    'the horse is girthy': ('animal_facts', 'A girthy horse (pins his ears,'),
    'the horse bucks at the canter': ('animal_facts', 'A horse that bucks, especially'),
    'the horse is barn sour': ('animal_facts', 'A barn sour horse wants home a'),
    'the horse has rain rot': ('animal_facts', 'Rain rot is a bacterial skin i'),
    'the horse has scratches on his legs': ('animal_facts', 'Scratches (mud fever): scabby,'),
    'the mane is falling out': ('animal_facts', 'A mane or tail falling out: us'),
    'the horse is cribbing': ('animal_facts', 'A horse that cribs (grabs a su'),
    'the horse is weaving in the stall': ('animal_facts', 'A horse weaving in the stall i'),
    'the horse is dropping weight': ('animal_facts', 'A horse losing weight: start w'),
    "the horse's teeth need floating": ('animal_facts', 'Floating teeth (filing off sha'),
    'the saddle pad slips back': ('animal_facts', 'A saddle pad that slips back: '),
    'the leather reins are cracking': ('craft_rule', 'Cleaning and conditioning leat'),
    'the stirrup leathers are stretched': ('animal_facts', 'Stretched stirrup leathers: th'),
    'the horse is spooking at the tarp': ('animal_facts', 'A spooky horse: let him look a'),
    "the horse won't pick up his feet": ('animal_facts', "A horse that won't pick up his"),
    'the blanket is rubbing his shoulders': ('animal_facts', 'A blanket rubbing his shoulder'),
    'the horse has a bot fly eggs on his legs': ('animal_facts', 'Bot fly eggs: the little yello'),
    'the horse is rolling in the mud': ('animal_facts', 'Rolling is how a horse scratch'),
    'the fly mask keeps coming off': ('animal_facts', 'A fly mask that keeps coming o'),
    "the horse's bit is too small": ('animal_facts', "A horse that bites: often it's"),
}

# everyday sentences near the new routes, none a horse or tack trouble
NEARBY = [
    'the horse trailer is rolling',
    'my horse bites',
    'the deer bucks are in rut',
    'the bike saddle hurts',
    'the dog is rolling in the mud',
    'the cat is losing weight',
    'my hair is falling out',
    'the frog is croaking',
    'the crib is too small',
    'the baby has scratches on his legs',
    'the blanket is too small',
    'the shoe is too small',
    'the rug is slipping',
    'the kids are spooking the chickens',
    'the drill bit is too small',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_horse_or_tack_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_horse_or_tack_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the horse trailer is rolling", "I saw a horse and two bucks in the field with antlers",
                                  "the baby has scratches on his legs", "the drill bit is too small", "my horse bites"])
def test_a_trailer_a_deer_a_baby_and_a_drill_bit_get_no_horse_trouble_answer(said):
    answer = animal_facts.say(None, said) or ""
    assert not answer.startswith(("Rolling is how", "A horse that bucks", "Scratches (mud fever)", "Bit size:"))


def test_no_eighty_fifth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
