"""
tests.test_sixty_sixth_sweep
==============================

A garden troubles sweep (2026-12-02): the common pests and problems (aphids, squash bugs, hornworms, Japanese beetles,
cabbage worms, flea beetles, slugs, powdery mildew, blossom end rot, splitting and yellowing tomatoes, deer, rabbits,
groundhogs), each answered the least harmful way first as the Gardening course teaches (core/garden_trouble), where
the model had answered; a pet rabbit, deer meat and procrastinating never these; and a fresh review's cases (a pet
rabbit not eating, tomato sauce, aquarium snails, peppers' black bottoms).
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
    """Each to garden_trouble; a pet rabbit's sneeze the animals' care, and deer meat, procrastinating and the hens'
    laying never the garden's."""
    for words in ("how do I get rid of aphids?", "why are my tomato leaves turning yellow?",
                  "how do I keep deer out of my garden?", "what causes blossom end rot?"):
        assert _route(words) == ("garden_trouble", True), words
    # a pet rabbit's sneeze is the animals' care now (core/animal_care, 2026-12-02), never the garden's
    assert _route("why is my rabbit sneezing?") == ("animal_care", True)
    for words in ("how do I keep deer meat fresh?", "how do I stop procrastinating?"):
        assert _route(words) is None, words
    assert (_route("why are my chickens not laying?") or ("",))[0] != "garden_trouble"


def test_the_review_s_cases():
    """A pet rabbit not eating, tomato sauce or cages, yellow jackets, aquarium snails, slugs for the hens, deer by a car
    and cooking a groundhog never these; peppers' black bottoms and a squash rotting on the end are blossom end rot;
    Bt said as killing only caterpillars, iron phosphate as safer, sulfur's two-week oil gap (the review, 2026-12-02)."""
    for words in ("why are my rabbits not eating", "why is my rabbit not eating", "how do I keep my rabbits fed while I'm "
                  "away", "why is my tomato sauce splitting", "how do I prevent cracking in my tomato cages",
                  "how do I get rid of yellow jackets near my tomatoes", "why are my tomatoes yellow inside",
                  "why is my aquarium full of snails", "why do my chickens eat slugs", "how do I keep deer away from my "
                  "car", "how do I cook groundhog", "aphids on my roses inside how do I get rid of them"):
        assert garden_trouble.trouble(words) is None, words
    for words in ("why are the bottoms of my peppers black", "why is my squash rotting on the end"):
        assert garden_trouble.trouble(words).startswith("Blossom end rot"), words
    for words in ("how do I stop deer from eating my apple trees", "how do I keep rabbits from eating my hostas"):
        assert garden_trouble.trouble(words), words
    answers = " ".join(a for _p, a in garden_trouble.TROUBLES)
    assert "Bt kills only caterpillars" in answers and "far safer than the old metaldehyde" in answers
    assert "within two weeks of an oil spray" in answers
