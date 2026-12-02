"""
tests.test_thirty_third_sweep
===============================

A sweep (2026-12-01): chicken feed, cold and chick heat to the Backyard chickens course's lessons (core/lesson_answer;
the feed lesson now says how much a hen eats), a crop's spacing from the Planner's plants a square foot
(core/garden_facts.spacing), when to prune a fruit tree dated from his frost (core/orchard.prune_when; the verb
"prune" never read as prunes), and a firewood's heat and weight (core/firewood.say_species). Typical figures only.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, firewood, garden_facts, lesson_answer, orchard


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_chicken_questions_reach_their_lessons():
    assert lesson_answer.find("how much should I feed my chickens?") == ("chickens", "feed")
    assert lesson_answer.find("what temperature is too cold for chickens?") == ("chickens", "space")
    assert lesson_answer.find("when do chicks need heat?") == ("chickens", "brooder")
    assert lesson_answer.find("how much should I feed my dog?") is None


def test_spacing_pruning_and_firewood():
    assert garden_facts.spacing(None, "how far apart should I plant carrots?").startswith(
        "Carrots: about 3 inches apart in a bed (16 a square foot)")
    context = E(config=E(get=lambda key, default=None: "04-20" if key == "garden.last_frost" else default),
                maintenance=None)
    assert orchard.prune_when(context, "when should I prune my peach trees?", date(2026, 12, 1)).startswith(
        "Peach trees: prune near bloom in dry weather, about Apr 6 to May 4 from your last frost")
    assert orchard.kind_in(orchard.without_prune("when should I prune my roses?")) is None
    assert orchard.kind_in(orchard.without_prune("when should I prune my prune trees?")).name == "plum"
    assert firewood.say_species(None, "how much does a cord of white oak weigh?").startswith(
        "A seasoned cord of white oak: about 29.1 million BTU, 18% more than red oak, and about 4,200 lb")
    assert firewood.say_species(None, "what's the best firewood?").startswith("The hottest firewood, seasoned: osage")


def test_each_route_takes_its_own_question():
    for words, name in (("how far apart should I plant tomatoes?", "crop_spacing"),
                        ("when should I prune my apple trees?", "prune_when"),
                        ("how many BTUs in a cord of oak?", "firewood_species"),
                        ("is pine good firewood?", "firewood_species")):
        assert _route(words) == name, words
