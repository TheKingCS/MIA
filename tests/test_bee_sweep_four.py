"""The fourth bee sweep (2026-12-13): everyday beekeeping questions answered in code.

11 of 40 went to the model before (ordering bees, what an inspection looks for, capped brood, the syrup's ratio,
wintering, extracting honey, a bee smoker's fuel, the gear). Each question here must reach animal_facts through its
route and start with the answer core/animal_facts gives; a plain smoker stays unclaimed, since it may be for meat.
"""

from types import SimpleNamespace

import pytest

from core import animal_facts
from core.assistant_turn import _own_tool_for

ANSWERS = {
    'how do I start beekeeping?': 'Starting with bees: join a loca',
    'what hive should I start with?': 'Langstroth and top-bar hives: a',
    'where should I put my beehive?': 'Siting a beehive: morning sun (',
    'when should I order bees?': 'Ordering bees: order packages o',
    'how do I install a package of bees?': 'Installing a package: on a calm',
    'what is a nuc?': 'A nuc (nucleus colony) is a sma',
    'how often should I inspect my hive?': 'Hive inspections: every 7 to 10',
    'what do I look for in a hive inspection?': 'A hive inspection looks for: eg',
    'how do I find the queen?': "Finding the queen: she's longer",
    'what does capped brood look like?': 'Capped brood: tan or light brow',
    'how do I know if my hive is queenless?': 'Signs a hive is queenless: no e',
    'how do I requeen a hive?': 'Requeening: find and remove the',
    'why are my bees swarming?': 'A swarm is the old queen and ha',
    'how do I prevent swarming?': 'Preventing swarms: they swarm w',
    'how do I catch a swarm?': 'A swarm is the old queen and ha',
    'how do I treat for varroa mites?': 'Varroa mites kill more colonies',
    'how do I do a mite count?': 'A mite count (an alcohol wash, ',
    'what is an alcohol wash?': 'A mite count (an alcohol wash, ',
    'when should I treat for mites?': 'When to treat for varroa: test ',
    'how do I feed my bees sugar water?': 'Feeding bees sugar syrup: plain',
    'what ratio of sugar syrup should I use?': 'Sugar syrup for bees: 1:1 (suga',
    'when should I feed my bees?': 'Feeding bees sugar syrup: plain',
    'how do I winter my bees?': 'Getting bees ready for winter, ',
    'how much honey should I leave for winter?': 'Getting bees ready for winter, ',
    'how do I extract honey?': 'Extracting honey: capped frames',
    'how do I harvest honey without an extractor?': 'Harvesting honey: take only cap',
    'how do I render beeswax?': 'Rendering beeswax: melt the com',
    'how do I keep bees from robbing?': 'Robbing: bees from other hives ',
    'how do I keep ants out of my hive?': 'Ants and a beehive: set the hiv',
    'what is small hive beetle?': 'Small hive beetle: a small dark',
    'how do I use a smoker?': 'Using a smoker: light a little ',
    'what should I burn in my bee smoker?': 'Bee smoker fuel: anything that ',
    'what protective gear do I need for bees?': 'Beekeeping gear: a veil at the ',
    'what do I do if I get stung?': 'A bee sting: scrape the stinger',
    'how do I split a hive?': 'Making a split (a walk-away spl',
    'why did my bees die?': 'Why a hive dies, most often: va',
}


@pytest.mark.parametrize("question", sorted(ANSWERS))
def test_each_beekeeping_question_is_answered_in_code(question):
    """Each sweep question routes to animal_facts and gets its own answer, never the model's."""
    assert _own_tool_for(SimpleNamespace(), question) == ("animal_facts", True)
    assert animal_facts.say(None, question).startswith(ANSWERS[question])


def test_harvesting_without_an_extractor_is_not_extracting():
    """Harvesting honey without an extractor keeps the crush-and-strain answer, not the extractor's steps."""
    assert animal_facts.say(None, "how do I harvest honey without an extractor?").startswith("Harvesting honey")


def test_a_plain_smoker_is_not_taken_for_the_bees():
    """A smoker with no bees in the question is never routed as a bee smoker (it may smoke meat)."""
    assert _own_tool_for(SimpleNamespace(), "what should I burn in my smoker?") != ("animal_facts", True)
    assert not animal_facts.bee_answer("what wood should I use in my smoker for brisket?")
