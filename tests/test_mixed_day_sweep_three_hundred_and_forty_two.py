"""
tests/test_mixed_day_sweep_three_hundred_and_forty_two.py — mixed day sweep 342, showing MIA to a visitor.

What it is: the fixes from putting the questions a visitor asks through whole turns. What it does: checks that "tell
me about yourself" and "introduce yourself to my brother" reach her own introduction (they aren't questions, so the
lookup never took them and the model answered), and that "what needs doing in the garden" reaches this week's
garden, while "how's the garden doing?" stays a conversation for the model. How: the route list.
"""

from core import assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_her_introduction_is_routed():
    for said in ("tell me about yourself", "Tell me a bit about yourself.", "introduce yourself to my brother",
                 "describe yourself"):
        assert "get_introduction" in _routes(said), said
    assert "get_introduction" not in _routes("tell me about your specialists")


def test_what_needs_doing_in_the_garden_is_routed():
    for said in ("what needs doing in the garden", "What needs done in the garden this week?"):
        assert "garden_this_week" in _routes(said), said
    assert "garden_this_week" not in _routes("how's the garden doing?")  # a conversation, the model's
