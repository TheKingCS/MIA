"""
tests.test_sixty_sixth_sweep
==============================

A garden troubles sweep (2026-12-02): the common pests and problems (aphids, squash bugs, hornworms, Japanese beetles,
cabbage worms, flea beetles, slugs, powdery mildew, blossom end rot, splitting and yellowing tomatoes, deer, rabbits,
groundhogs), each answered the least harmful way first as the Gardening course teaches (core/garden_trouble), where
the model had answered; a pet rabbit, deer meat and procrastinating never these.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, garden_trouble


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_each_trouble_by_its_name():
    """Each answer by the trouble his words name."""
    for words, start in (("what causes blossom end rot?", "Blossom end rot"),
                         ("why are my tomatoes splitting?", "Tomatoes split"),
                         ("why are my tomato leaves turning yellow?", "Yellowing tomato leaves"),
                         ("what's eating my tomato leaves?", "Big bites gone from tomato leaves"),
                         ("how do I get rid of aphids?", "Aphids:"),
                         ("how do I get rid of squash bugs?", "Squash bugs:"),
                         ("how do I get rid of japanese beetles?", "Japanese beetles:"),
                         ("how do I stop powdery mildew?", "Powdery mildew"),
                         ("how do I keep deer out of my garden?", "Deer: only a fence"),
                         ("how do I keep rabbits out of the garden?", "Rabbits:")):
        assert garden_trouble.trouble(words).startswith(start), words


def test_the_troubles_route_and_their_lookalikes_do_not():
    """Each to garden_trouble; a pet rabbit, deer meat, procrastinating and the hens' laying never."""
    for words in ("how do I get rid of aphids?", "why are my tomato leaves turning yellow?",
                  "how do I keep deer out of my garden?", "what causes blossom end rot?"):
        assert _route(words) == ("garden_trouble", True), words
    for words in ("why is my rabbit sneezing?", "how do I keep deer meat fresh?", "how do I stop procrastinating?"):
        assert _route(words) is None, words
    assert (_route("why are my chickens not laying?") or ("",))[0] != "garden_trouble"
