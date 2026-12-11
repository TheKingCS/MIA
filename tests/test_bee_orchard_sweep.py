"""A sweep of bee and orchard questions (2026-12-11): forty went through whole turns with a stubbed model; 30 had gone
to the model (19 of the 20 about bees). Each now reaches code: keeping bees in core/animal_facts (`bee_answer`:
starting, mites and a mite count, a queenless hive, syrup, honey without an extractor, wax, plants, how far they fly,
hives an acre, bears, Langstroth against top-bar, a split; a swarm and the winter stay BEES_SWARM's and BEES_WINTER's)
and the orchard's care in core/land_rules (a tree that won't fruit, spraying, deer, thinning, a cold zone's fruit,
pollinators, a bare-root tree, fire blight, brown rot, sweet cider, grape cuttings). Look-alikes stay away.
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts, assistant_turn as at, land_rules  # noqa: E402

BEES = [
    "how do I start beekeeping?", "how much honey should I leave for winter?", "how do I treat for varroa mites?",
    "how do I do a mite count?", "why are my bees swarming?", "how do I catch a swarm?",
    "how do I know if my hive is queenless?", "how do I feed bees sugar water?", "what ratio of sugar water for bees?",
    "how do I winterize a beehive?", "how do I extract honey without an extractor?", "how do I render beeswax?",
    "what plants are good for bees?", "how far do bees fly for food?", "how many hives can I have on an acre?",
    "how do I keep bears away from my hives?", "what's the difference between a langstroth and a top bar hive?",
    "how do I make a split?",
]
ORCHARD = [
    "why is my apple tree not producing fruit?", "when do I spray fruit trees?", "how do I protect fruit trees from deer?",
    "how do I thin apples?", "what fruit trees grow in zone 6?", "do apple trees need a pollinator?",
    "how do I plant a bare root tree?", "how do I fix fire blight?", "why are my peaches rotting on the tree?",
    "how do I make apple cider?", "how do I propagate grapes?",
]
AWAY = ["how do I split the bill?", "how do I make apple cider vinegar?", "why is my phone not producing sound?",
        "how do I feed my chickens?", "how do I thin paint?", "what plants are good for shade?"]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_bee_question_from_the_sweep_reaches_the_animal_facts_and_its_own_answer():
    for said in BEES:
        assert _routed(said) == "animal_facts", said
        assert not animal_facts.say(None, said).startswith("Which animal"), said


def test_each_orchard_question_from_the_sweep_reaches_the_land_rules_and_gets_an_answer():
    for said in ORCHARD:
        assert _routed(said) == "land_rule", said
        assert land_rules.land_rule(None, said), said


def test_questions_that_only_sound_like_them_stay_away_from_both():
    for said in AWAY:
        assert _routed(said) not in ("land_rule", "animal_facts"), said
    assert not land_rules.land_rule(None, "how do I make apple cider vinegar?")


def test_the_answers_carry_their_safety_lines():
    bee = lambda said: animal_facts.say(None, said)  # noqa: E731
    assert "epinephrine" in bee("how do I start beekeeping?")
    assert "the label" in bee("how do I treat for varroa mites?")
    assert "never the queen" in bee("how do I do a mite count?")
    assert "never leave it" in bee("how do I render beeswax?")
    assert "Never feed or approach a bear" in bee("how do I keep bears away from my hives?")
    assert "Never with honey supers" in bee("how do I feed bees sugar water?")
    land = lambda said: land_rules.land_rule(None, said)  # noqa: E731
    assert "nothing while it's in bloom" in land("when do I spray fruit trees?")
    assert "pasteurize" in land("how do I make apple cider?")
    assert "between every cut" in land("how do I fix fire blight?")
