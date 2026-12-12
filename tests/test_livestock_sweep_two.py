"""A livestock sweep two (2026-12-11): forty herd, hive and small-stock questions put through whole turns.

What it does: checks that the fourteen that went to the model (milking goats, a pregnant doe, goat fencing, a lone
goat, meat rabbits and weaning kits, a pig to butcher, bees in winter, a bottle calf, a horse's feed and hooves,
worming goats, quail) are routed to animal_facts and get their own answer, never the table's default gestation. How:
`_own_tool_for` for the route, `animal_facts.say` for the answer.
"""
from types import SimpleNamespace

import pytest

from core import animal_facts
from core.assistant_turn import _own_tool_for

ROUTED = {
    "how often do goats need to be milked?": "Milking goats",
    "how do I know if my goat is pregnant?": "Telling if she's pregnant",
    "what fencing do goats need?": "Fencing for goats",
    "can goats live alone?": "Goats can't live alone",
    "how do I raise meat rabbits?": "Raising meat rabbits",
    "when can baby rabbits leave their mom?": "Baby rabbits leave",
    "how long does it take to raise a pig to butcher?": "A pig takes about 6 months",
    "how do I keep bees alive in winter?": "Getting bees ready for winter",
    "what do I feed bees in winter?": "Syrup is for spring",  # winter is fondant, not syrup (a bee sweep three, 2026-12-12)
    "how do I bottle feed a calf?": "Bottle feeding a calf",
    "how much does a horse eat?": "A horse eats about 2%",
    "how often should a horse's hooves be trimmed?": "A horse's hooves",
    "how do I deworm goats?": "Worm goats by need",
    "how do I raise quail?": "Raising quail"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_herd_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert animal_facts.say(None, said).startswith(ROUTED[said])


def test_a_goat_question_that_is_not_about_carrying_never_gets_a_gestation():
    for said in ("how often do goats need to be milked?", "what fencing do goats need?", "can goats live alone?"):
        assert "carries about" not in animal_facts.say(None, said)


def test_a_rabbit_doe_is_never_told_about_a_goat_pregnancy():
    assert "goat" not in animal_facts.say(None, "when can baby rabbits leave their mom?").lower()
