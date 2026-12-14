"""The fourteenth mixed day sweep: 30 minor injuries said as they are, each to its first aid, none kept as done.

What it is: the tests for a fourteenth mixed sweep (2026-12-14), in which 24 of 30 minor injuries said as
statements went to the model, and "I got a nosebleed that won't stop", "I got into poison ivy", "I got a bad sunburn"
and "I got mosquito bites everywhere" were kept as something done ("Noted": core/did_it.py), while "I got stung by
a bee" reached only the maker's commands, since a sentence starting "I got" was taken as a command.
What it does: checks each injury has a route and the first aid recorded; that did_it keeps none of them and still
keeps "I got groceries"; and that the command check lets a hurt go on to its first aid. New rows: a bump on the
head (with its warning signs), something in the eye (never metal: that stays the emergency floor's), a bitten
tongue, a rash from hay, a small burn from a hot pipe; widened: a tick said as on you, a scraped knee, a stubbed
toe, a cut from fence wire (tetanus). Nearby questions keep the answers they had.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question;
`did_it.activities` is called directly; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import did_it  # noqa: E402
from core.assistant_turn import _COMMAND_FIRST, _own_tool_for  # noqa: E402
from core.body_sums import body_rule  # noqa: E402
from core.fix_rules import fix_rule  # noqa: E402

TOOLS = {"fix_rule": fix_rule, "body_rule": lambda _context, words: body_rule(words)}

# injury -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'I have a tick on my leg': ('body_rule', "Removing a tick (the CDC's way)"),
    'I got stung by a bee': ('fix_rule', 'A bee or wasp sting: scrape a b'),
    'I got into poison ivy': ('fix_rule', 'Poison ivy: wash the skin with '),
    'I have a splinter in my finger': ('fix_rule', 'A splinter: wash your hands and'),
    'I got a bad sunburn': ('fix_rule', 'Sunburn: cool showers or cool, '),
    'I twisted my ankle': ('fix_rule', 'A sprain: rest it, ice it 15 to'),
    'I have a blister on my heel': ('fix_rule', 'A blister: leave it whole if yo'),
    'I smashed my thumb with a hammer': ('fix_rule', 'A smashed finger: ice it (in a '),
    'I got a fish hook in my finger': ('fix_rule', 'A fish hook in the skin: if onl'),
    "I got a nosebleed that won't stop": ('fix_rule', 'A nosebleed: sit up and lean fo'),
    'I have a bump on my head from the cabinet': ('fix_rule', 'A bump on the head: a cold pack'),
    'I got sawdust in my eye': ('fix_rule', "Something in your eye: don't ru"),
    'I got bit by a spider': ('fix_rule', 'A spider bite: most are harmles'),
    'I have a bad headache': ('body_rule', 'A headache: water, food if you '),
    'I pulled a muscle in my back': ('fix_rule', 'A pulled back muscle: keep movi'),
    'I got a rash from the hay': ('fix_rule', 'A rash from hay or plants: wash'),
    'I have a cut on my hand from the fence wire': ('fix_rule', 'A nail or rusty metal wound: le'),
    'I scraped my knee': ('fix_rule', 'A small cut or scrape: wash you'),
    'I have chigger bites all over': ('fix_rule', 'Chigger bites: shower and scrub'),
    'I got pepper in my eye': ('fix_rule', "Something in your eye: don't ru"),
    'I bit my tongue': ('fix_rule', 'A bitten tongue or lip: press a'),
    "I stubbed my toe and it's purple": ('fix_rule', 'A smashed finger: ice it (in a '),
    'I have a sore throat': ('body_rule', 'A sore throat: warm salt-water '),
    'I got mosquito bites everywhere': ('fix_rule', 'Mosquito and bug bites: wash th'),
    'I got burned by the exhaust pipe': ('fix_rule', 'A small burn: hold it under coo'),
    'I think I sprained my wrist': ('fix_rule', 'A sprain: rest it, ice it 15 to'),
    'I have a wasp sting and my arm is swelling': ('fix_rule', 'A bee or wasp sting: scrape a b'),
}

# nearby questions and the answers they had before this sweep
BEFORE = {
    'how do I remove a tick?': 'Taking a tick off: fine-tipped',
    'how do I prevent ticks?': None,
    'how do I treat a cut?': None,
    'how do I clean a scrape?': 'A small cut or scrape: wash yo',
    'I hit my thumb': 'A smashed finger: ice it (in a',
    'how do I treat a smashed finger?': 'A smashed finger: ice it (in a',
    'do I need a tetanus shot?': 'A nail or rusty metal wound: l',
    'how do I wire a fence?': None,
    'how do I get rid of a rash?': None,
    'how do I treat a burn?': None,
    'how do I fix my exhaust pipe?': None,
    'how do I clean my eyes?': None,
    'how do I get dust out of the shop?': None,
    'I bit into an apple': None,
    'how do I treat a bitten tongue?': None,
    'what helps a headache?': 'A headache: water, food if you',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_minor_injury_said_as_it_is_gets_its_first_aid(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


@pytest.mark.parametrize("said", sorted(BEFORE))
def test_the_fourteenth_sweeps_rows_leave_nearby_questions_alone(said):
    answer, head = fix_rule(SimpleNamespace(), said) or body_rule(said), BEFORE[said]
    assert answer is None if head is None else answer.startswith(head)


@pytest.mark.parametrize("said", ["i got a nosebleed that won't stop", "i got into poison ivy", "i got a bad sunburn",
                                  "i got mosquito bites everywhere", "i got stung by a bee"])
def test_a_hurt_said_with_i_got_is_never_kept_as_done(said):
    assert did_it.activities(said)[0] == []


@pytest.mark.parametrize("said", ["i got groceries", "i got the mail", "i got the hay in", "i got a cold drink"])
def test_everyday_things_got_are_still_kept_as_done(said):
    assert did_it.activities(said)[0] != []


def test_a_hurt_said_with_i_got_passes_the_command_check():
    said = "I got stung by a bee"
    assert _COMMAND_FIRST.match(said) and did_it._HURT.search(said.lower())


def test_metal_in_the_eye_is_not_the_eye_flush_answer():
    assert not (fix_rule(SimpleNamespace(), "I got a sliver of metal in my eye") or "").startswith("Something in your eye")


def test_no_fourteenth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](SimpleNamespace(), said)
