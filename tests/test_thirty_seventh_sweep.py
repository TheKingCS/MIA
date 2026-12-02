"""
tests.test_thirty_seventh_sweep
=================================

A sweep of a run's wire and a bed's mulch (2026-12-01): a free-standing chicken run worked out by its own calculator
(core/build_calcs.chicken_run), "for 12 hens" read as the count (core/assistant_plan_actions.sizes_for), and straw,
wood chips or leaves for the beds (core/more_sums._mulch_said, on the compost tool).
"""

from __future__ import annotations

from core import assistant_turn, build_calcs, more_sums
from core.assistant_plan_actions import materials_reply, structure_for


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_a_chicken_run_s_list_from_its_size_or_its_hens():
    """10 square feet a hen, posts every 6 ft, hardware cloth walls and apron, netting over the top, the 811 call."""
    run = build_calcs.chicken_run(10, 20)
    names = [item.name for item in run.items]
    assert run.title == "10 x 20 ft chicken run for 20 hens"
    assert "1/2 in hardware cloth, 3 x 25 ft roll" in names and any(n.startswith("aviary netting") for n in names)
    assert any("811" in note for note in run.notes) and build_calcs.CODE_NOTE in run.notes
    assert build_calcs.chicken_run(hens=12).title == "8 x 16 ft chicken run for 12 hens"
    assert not any(n.startswith("aviary") for n in (i.name for i in build_calcs.chicken_run(6, 10, roof=False).items))


def test_a_run_s_wire_asked_in_his_words():
    """"For 12 chickens" is the count; no size asks for one or the hens; a run for his health is never a run."""
    assert materials_reply(None, "how much hardware cloth for a run for 12 chickens?").startswith(
        "8 x 16 ft chicken run for 12 hens")
    assert materials_reply(None, "what do I need to build a coop for 12 hens?").startswith(
        "6 x 8 ft chicken coop for 12 hens")
    assert materials_reply(None, "how much wire for a chicken run?").startswith("Tell me its size or how many hens")
    assert structure_for("I went for a run for my health") == ""
    assert materials_reply(None, "how much wire do I need for my garden?") is None


def test_straw_chips_and_leaves_for_the_beds():
    """Straw in bales, chips in cubic yards, leaves by depth, for the size said; compost stays compost."""
    assert more_sums.compost_needed(None, "how much straw for a 4x8 bed?").startswith(
        "For those 32 square feet: about 1 small square bale of straw")
    assert more_sums.compost_needed(None, "how much wood chips for 200 square feet?").startswith(
        "For those 200 square feet, 3 inches deep: about 1.9 cubic yards of wood chips")
    assert "compost" not in more_sums.compost_needed(None, "how much straw do I need for my garden?").split("Like")[0]
    assert more_sums.compost_needed(None, "how much compost for a 20 by 30 garden?").startswith(
        "For those 600 square feet, an inch to two a year")
    for words in ("how much straw for a 4x8 bed?", "how many bales of straw for 3 beds of 4x8?",
                  "how much wood chips for 200 square feet?"):
        assert _route(words) == "compost_needed", words
    assert _route("how much straw for my chickens?") != "compost_needed"
