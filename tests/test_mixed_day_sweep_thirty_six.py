"""The thirty-sixth mixed day sweep: 30 plumbing troubles said as they are, each to its answer.

What it is: the tests for a thirty-sixth mixed sweep (2026-12-14), in which 8 of 30 household plumbing troubles
said as statements ("the drain is gurgling", "the pipes are sweating", "the water is backing up in the tub") went to
the model, and two got another's answer: a loose toilet seat the rocking toilet's, an outside faucet the sink's.
What it does: checks each has a route and its answer in core/house_fixes.py: new FIXTURES rows (a loose toilet seat,
a gurgling drain, a loose faucet handle, a dripping shower, a sink sprayer, sweating pipes, a leaking outside
faucet) and water backing up into a tub widened onto the sewage row; and that everyday plumbing sentences, and a
paint or garden sprayer, aren't routed or answered as the sink's.
How: `_own_tool_for` picks the tool and house_fix is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import house_fixes  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of its answer, from the probe after the fix
ROUTED = {
    'the drain is gurgling': 'A gurgling drain: air being pu',
    'the faucet handle is loose': 'A loose faucet handle: pry off',
    'the shower is dripping': 'A dripping shower: a little af',
    'the hot water runs out fast': 'Hot water running out fast: se',
    "the sink sprayer doesn't work": 'A kitchen sink sprayer not wor',
    'the P-trap is leaking': 'A P-trap is the U-shaped bend ',
    'the pipes are sweating': 'Sweating pipes: cold water pip',
    'the water is backing up in the tub': 'Sewage backing up: stop using ',
    'the toilet seat is loose': 'A loose toilet seat: pop open ',
    'the outside faucet is leaking': 'A leaking outside faucet: drip',
}

# everyday sentences near the new routes, none a plumbing trouble
NEARBY = ["the drain is new", "the faucet is brass", "the shower is hot", "the toilet seat is up", "the sink is white",
          "the pipes are copper", "the paint sprayer isn't working", "the garden sprayer won't spray",
          "the water is backing up in the gutter", "the toilet is clean", "the faucet handle is chrome"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_plumbing_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("house_fix", True)
    assert house_fixes.house_fix(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_plumbing_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("house_fix", True)


@pytest.mark.parametrize("said", ["the paint sprayer isn't working", "the garden sprayer won't spray"])
def test_a_paint_or_garden_sprayer_never_gets_the_sink_sprayers_answer(said):
    assert not (house_fixes.house_fix(None, said) or "").startswith("A kitchen sink sprayer")


def test_no_thirty_sixth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in house_fixes.house_fix(None, said)
