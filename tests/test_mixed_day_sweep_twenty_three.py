"""The twenty-third mixed day sweep: 30 laundry and mending troubles said as they are, each to its answer.

What it is: the tests for a twenty-third mixed sweep (2026-12-14), in which 28 of 30 laundry and mending troubles
said as statements ("my shirt shrank in the wash", "there's blood on the sheets", "the button fell off my coat") went
to the model, most with an answer in core/house_fixes.py or core/craft_rules.py that only a question reached.
What it does: checks each has a route and its answer: new house_fixes rows (clothes that shrank, whites turned pink,
a felted sweater, lint on everything, a mildewed shower curtain, clothes coming out wrinkled, dryer sheet spots) and
craft_rules rows (worn-out elastic, work gloves worn through), and rows widened to hear the statement (blood, wax and
ink on fabric, static, a hole in a sock, a button off, a jacket no longer waterproof, leaking or cracking boots,
jeans too long, a tangled bobbin); and that everyday sentences near them, blood on a hand among them, aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, house_fixes  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"house_fix": lambda w: house_fixes.house_fix(None, w),
         "craft_rule": lambda w: craft_rules.craft_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'my shirt shrank in the wash': ('house_fix', 'Clothes that shrank: cotton ca'),
    "there's a grease stain on my jeans": ('house_fix', 'Grease or oil out of clothes: '),
    'the zipper is stuck': ('craft_rule', 'A zipper: stuck, rub graphite '),
    'the dryer takes forever': ('house_fix', 'A dryer slow to dry is nearly '),
    'my whites turned pink': ('house_fix', 'Whites that picked up color fr'),
    'the sweater is pilling': ('house_fix', 'Pilling: a fabric shaver (lint'),
    "there's a hole in my sock": ('craft_rule', 'Darning a sock or sweater: woo'),
    'the button fell off my coat': ('craft_rule', 'Sewing on a button: double thr'),
    'the towels smell musty': ('house_fix', 'Smelly towels: wash them hot w'),
    'the sewing machine keeps skipping stitches': ('craft_rule', 'A sewing machine skipping stit'),
    'the thread keeps breaking': ('craft_rule', 'Thread that keeps breaking: re'),
    'the bobbin thread is tangled': ('craft_rule', 'Thread bunching underneath (a '),
    'my boots are leaking': ('craft_rule', 'Repairing boots: a sole coming'),
    'the jacket zipper split open': ('craft_rule', 'A zipper: stuck, rub graphite '),
    "there's blood on the sheets": ('house_fix', 'Blood out of fabric: cold wate'),
    'the clothes come out wrinkled': ('house_fix', 'Clothes coming out wrinkled: t'),
    "there's wax on the tablecloth": ('house_fix', 'Candle wax off fabric: let it '),
    'my wool sweater felted': ('house_fix', 'A wool sweater felted: the fib'),
    'the washer leaves lint on everything': ('house_fix', 'Lint all over the laundry: was'),
    'my leather boots are cracking': ('craft_rule', 'Cleaning and conditioning leat'),
    'the hem came down on my pants': ('craft_rule', 'Hemming pants: put them on wit'),
    "there's mildew on the shower curtain": ('house_fix', 'A mildewed shower curtain or l'),
    'the clothes are full of static': ('house_fix', 'Static in clothes: take things'),
    'my work gloves are worn through': ('craft_rule', 'Work gloves worn through: leat'),
    "there's ink on my shirt": ('house_fix', 'Ink on fabric: lay the stain f'),
    'the jeans are too long': ('craft_rule', 'Hemming pants: put them on wit'),
    "there's sap on my jacket": ('house_fix', 'Sap or pitch on clothes: scrap'),
    "my rain jacket isn't waterproof anymore": ('craft_rule', 'Re-waterproofing a jacket: was'),
    'the elastic is shot on my pants': ('craft_rule', 'Worn-out elastic in a waistban'),
    'the dryer sheets leave spots': ('house_fix', 'Greasy spots from dryer sheets'),
}

# everyday sentences near the new routes, none a laundry or mending trouble
NEARBY = ["my shirt is clean", "the whites are in the wash", "there's blood on my hand", "there's blood in my stool",
          "the button is on the table", "the sewing machine is new", "the thread is red", "my boots are new",
          "the jeans are on sale", "the zipper is on the side", "the clothes are folded", "there's a hole in the fence",
          "the towels are folded", "there's ink in the printer"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_laundry_or_mending_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_laundry_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_no_twenty_third_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
