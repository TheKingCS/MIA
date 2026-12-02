"""
tests.test_cut_yield
======================

How many pieces a board gives (core/cut_yield.py; a sweep, 2026-12-01: "how many cutting boards can I make from an 8
foot board?" went to the model): the board's length and real width from his words, an inch trimmed off the ends, a
saw kerf between pieces, rips across the width, and a question back without a piece size.
"""

from __future__ import annotations

from core import assistant_turn, cut_yield


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_a_nominal_board_s_real_width_and_length_are_read():
    assert cut_yield.sizes("how many 12 by 8 inch cutting boards from a 1x10x8?") == \
        {"board_in": 96.0, "board_width_in": 9.25, "piece_in": 12.0, "piece_width_in": 8.0}
    assert cut_yield.sizes("how many 18 inch pieces from an 8 foot board?")["piece_in"] == 18.0
    assert cut_yield.fit(96, 12, 1) == (7, 10.25)


def test_pieces_along_and_across_and_a_board_too_narrow():
    said = cut_yield.say(None, "how many 12 by 8 inch cutting boards from a 1x10x8?")
    assert said.startswith("From an 8 foot board, 1 inch trimmed off the ends: 7 pieces 12 inches long")
    assert "1 across its 9.25 inch real width: 7 pieces 12 by 8; about 10.25 inches left over" in said
    assert "can't give 10 inch wide pieces: glue up two boards" in cut_yield.say(
        None, "how many 12 by 10 inch cutting boards from a 1x8x8?")
    assert cut_yield.say(None, "how many cutting boards can I make from an 8 foot board?").startswith(
        "What size are the pieces?")


def test_the_route_takes_a_board_s_pieces_and_leaves_what_a_build_needs():
    assert _route("how many cutting boards can I make from an 8 foot board?") == "cut_yield"
    assert _route("how many 18 inch pieces from an 8 foot board?") == "cut_yield"
    for words in ("how many boards do I need for a fence?", "how many 2x4s do I need for a shed?",
                  "how many board feet in a 16 inch log 10 feet long?"):
        assert _route(words) != "cut_yield", words
