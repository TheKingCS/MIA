"""The hundred-and-thirty-first mixed day sweep: laundry and mending, said as they are.

What it is: the tests for a hundred-and-thirty-first mixed sweep (2026-12-17), in which 18 of 30 laundry and mending
sentences went to the model ("I lost a button on my shirt", "the zipper broke", "there's mud on my jeans", "the
laundry is piling up") and "my work boots are falling apart" got the "just listen" menu meant for a person.
What it does: checks that each reaches core/craft_rules' mending answer or core/house_fixes' laundry answer through
the two new statement routes (each gated on its table having an answer), the new rows (`MEND_THREE`,
`LAUNDRY_THREE`), that a manure smell and a broken overalls strap get their own answers rather than the mildew and
backpack ones, that boots falling apart aren't heavy news (core/support_choice), and that plain statements about
clothes ("my boots are by the door", "the laundry is done") get no fix.
How: `_own_tool_for` picks the tool and the tables are called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import support_choice  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.craft_rules import craft_rule  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
MENDED = {
    'my jeans ripped at the knee': 'Patching clothes: trim loose t',
    'I lost a button on my shirt': 'Sewing on a button: doubled th',
    'the zipper on my coat is stuck': 'A zipper: stuck, rub graphite ',
    'the zipper broke': 'A broken zipper: if the teeth ',
    'my socks have holes': 'Darning a sock or sweater: woo',
    'my sweater shrank': 'Unshrinking a wool sweater: so',
    'my work boots are falling apart': 'Boots coming apart: a sole pee',
    "there's a hole in my work gloves": 'A hole in work gloves: leather',
    'the seam on my pants split': 'A seam coming apart: turn the ',
    'the hem came down on my pants': 'Hemming pants: put them on wit',
    'my flannel is pilling': 'Pilling (the little balls of f',
    'my overalls strap broke': 'An overalls strap or buckle: t',
}

LAUNDERED = {
    "the washer won't drain": "A washer that won't drain: unp",
    'the clothes smell musty': 'Musty, sour towels and clothes',
    "there's a grease stain on my shirt": 'Grease or oil out of clothes: ',
    'the whites turned gray': 'Keeping whites white: wash the',  # gray is buildup, not a dye run: sweep 486
    'the dryer takes forever': 'A dryer slow to dry is nearly ',
    "there's blood on my shirt": 'Blood out of fabric: cold wate',
    'the clothes have static': 'Static in the laundry: it come',
    'my hat smells': 'A smelly or sweat-stained cap:',
    'the washer is leaking': 'A washing machine leaking: unp',
    "there's mud on my jeans": 'Mud out of jeans and clothes: ',
    'my coat lost its waterproofing': "A coat that's stopped shedding",
    "there's ink on my shirt": 'Ink on fabric: lay the stain f',
    'the laundry is piling up': 'Laundry piling up: a load a da',
    "there's rust stains on my clothes": 'Rust stains on clothes: never ',
    'the line-dried towels are stiff': 'Stiff line-dried laundry: shak',
    'my boots are wet inside': 'Wet boots inside: pull the ins',
    "there's mildew on the tent": 'Mildew on a tent or canvas: br',
    'the clothes have a manure smell': 'Barn and manure smell in cloth',
}

# plain statements about clothes and laundry, none of them a trouble
NEARBY = ["my boots are by the door", "the washer is done", "my coat is in the truck", "the laundry is done",
          "my hat is blue", "the tent is up", "my jeans are in the wash", "my shirt is on the line",
          "the dryer is running", "there's mud in the driveway", "my gloves are in the barn"]


@pytest.mark.parametrize("said", sorted(MENDED))
def test_each_mending_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("craft_rule", True)
    assert craft_rule(None, said).startswith(MENDED[said])


@pytest.mark.parametrize("said", sorted(LAUNDERED))
def test_each_laundry_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("house_fix", True)
    assert house_fix(None, said).startswith(LAUNDERED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_plain_statements_about_clothes_are_never_given_a_fix(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] not in ("craft_rule", "house_fix")


def test_a_manure_smell_gets_the_barn_answer_not_the_mildew_one():
    answer = house_fix(None, "the clothes have a manure smell")
    assert answer.startswith("Barn and manure smell") and "never with bleach" in answer


def test_a_broken_overalls_strap_gets_the_buckle_answer_not_the_backpack_one():
    assert craft_rule(None, "my overalls strap broke").startswith("An overalls strap or buckle")


def test_boots_falling_apart_are_never_heavy_news():
    assert not support_choice.sounds_heavy("my work boots are falling apart")


def test_no_hundred_and_thirty_first_sweep_answer_carries_a_dated_sweep_note():
    for said in MENDED:
        assert "sweep, 20" not in craft_rule(None, said)
    for said in LAUNDERED:
        assert "sweep, 20" not in house_fix(None, said)
