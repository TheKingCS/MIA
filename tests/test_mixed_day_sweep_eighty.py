"""The eightieth mixed day sweep: wool and fiber said as they are.

What it is: the tests for an eightieth mixed sweep (2026-12-15), in which 29 of 30 wool and fiber troubles said as
statements ("the fleece felted in the wash", "the drive band keeps slipping", "the llama spit on me") went to the
model, four with an answer MIA already had (shearing, hand cards, clothes moths, knitting too tight).
What it does: checks that each has a route and its answer (new MEND_TWO rows in core/craft_rules.py for hay in a
fleece, felting, greasy wool, second cuts, a break, yarn breaking, a squeaking wheel, a slipping drive band,
overspun and lumpy yarn, dye that bled or won't take, dusty alpaca fleece, compacted roving, a clogged carder, a
falling drop spindle, a tangled skein, lanolin and a cotted fleece; new GOATS_TWO rows in core/animal_facts.py for a
shearing nick, a llama spitting, alpaca toenails, wool blindness and a matted angora, the old angora row stepping
aside for it); that a felted sweater, a too-thick pattern yarn and dye bleeding onto a shirt get none of these
answers; and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts, craft_rules, house_fixes  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "craft_rule": lambda said: craft_rules.craft_rule(None, said),
    "animal_facts": lambda said: animal_facts.say(None, said),
    "house_fix": lambda said: house_fixes.house_fix(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the fleece is full of hay': ('craft_rule', 'Hay and seeds in a fleece (veg'),
    'the fleece felted in the wash': ('craft_rule', 'A fleece that felted in the wa'),
    'the wool is greasy after washing': ('craft_rule', 'Wool still greasy or sticky af'),
    'the fleece has second cuts': ('craft_rule', 'Second cuts are short bits mad'),
    'the sheep needs shearing': ('animal_facts', 'Sheep with wool are shorn abou'),
    'the sheep got nicked while shearing': ('animal_facts', 'A nick at shearing: small cuts'),
    'the fleece has a break in it': ('craft_rule', 'A break in a fleece is a weak '),
    'the yarn keeps breaking on the wheel': ('craft_rule', 'Yarn breaking while spinning: '),
    'the spinning wheel squeaks': ('craft_rule', 'A squeaking spinning wheel nee'),
    'the drive band keeps slipping': ('craft_rule', 'A drive band slipping is too l'),
    'the yarn is overspun': ('craft_rule', 'Overspun yarn kinks back on it'),
    'the yarn is too thick and lumpy': ('craft_rule', 'Thick, lumpy yarn is normal wh'),
    'the dye bled in the wash': ('craft_rule', "Dye bleeding in the wash wasn'"),
    "the wool won't take the dye": ('craft_rule', "Wool that won't take dye: usua"),
    'the alpaca fleece is dusty': ('craft_rule', 'Alpaca fleece is dusty because'),
    'the angora rabbit is matted': ('animal_facts', 'A matted angora rabbit: work t'),
    'the roving is compacted': ('craft_rule', 'Compacted roving: hold it at e'),
    'the carder is clogged': ('craft_rule', 'A clogged carder: pull the fib'),
    'the drop spindle keeps falling': ('craft_rule', 'A drop spindle falling means t'),
    'the skein is tangled': ('craft_rule', "A tangled skein: don't pull on"),
    'the knitting is too tight': ('craft_rule', "Knitting that's too tight: kni"),
    'the hand cards are pulling the wool': ('craft_rule', 'Carding wool: wash it first. W'),
    'the moths got into the wool': ('house_fix', 'Clothes moths: empty the close'),
    'the llama spit on me': ('animal_facts', 'Llamas and alpacas mostly spit'),
    'the alpacas need their toenails trimmed': ('animal_facts', 'Alpaca and llama toenails need'),
    'the sheep has wool blindness': ('animal_facts', 'Wool blindness is wool grown o'),
    'the fleece is cotted': ('craft_rule', 'A cotted fleece felted on the '),
    'the lanolin is all over my hands': ('craft_rule', 'Lanolin on your hands is harml'),
}

# everyday sentences near the new routes, none a wool or fiber trouble
NEARBY = [
    'the wool sweater felted in the wash',
    'the yarn is too thick for the pattern',
    'the color ran in the wash',
    'the dye bled onto my white shirt',
    'the spinning class is tonight',
    'the fleece jacket is warm',
    'the sheep are in the barn',
    'the llama is cute',
    'the alpacas are in the field',
    'the skein is wound',
    'the carder is new',
    'the spindle is on the shelf',
    'the roving is soft',
    'the drive to town is long',
    'the band is playing',
    'the yarn is on sale',
    'the wool socks are warm',
    'the hay is in the barn',
    'the shearing is next week',
    'the rabbit is fluffy',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_wool_or_fiber_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_wool_or_fiber_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


def test_the_old_angora_row_no_longer_takes_a_matted_angora():
    assert animal_facts.say(None, "the angora rabbit is matted").startswith("A matted angora rabbit")


@pytest.mark.parametrize("said, head", [
    ("the wool sweater felted in the wash", "A fleece that felted"),
    ("the yarn is too thick for the pattern", "Thick, lumpy yarn"),
    ("the dye bled onto my white shirt", "Dye bleeding in the wash"),
])
def test_lookalike_sentences_get_none_of_the_new_fiber_answers(said, head):
    assert not (craft_rules.craft_rule(None, said) or "").startswith(head)


def test_no_eightieth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
