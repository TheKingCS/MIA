"""
tests.test_agent_activity_folded
==================================

The Dashboard's Agent Activity folded to one line of hers (DEC-0298, Zac 2026-12-01): `core/agent_activity.line`
says the card's counts in her words, each part with its own subject and its plural right, and nothing when there's
nothing.
"""

from __future__ import annotations

from core.agent_activity import line


def test_the_card_s_counts_said_in_one_line_of_hers():
    """What she did and held back, then the team's changes; a single one said as one."""
    assert line({"mine": [1, 2, 3], "held": [1], "team": [1, 1, 1, 1]}) == \
        "I did 3 things on my own and held 1 message back; the team made 4 changes."
    assert line({"held": [1, 2]}) == "I held 2 messages back."
    assert line({"running": [1], "made": [1]}) == "I'm working on 1 thing; I made you 1 screen."


def test_an_empty_card_says_nothing_at_all():
    """No counts, no line (the card itself is hidden then)."""
    assert line({}) == ""
    assert line({"mine": [], "team": []}) == ""
