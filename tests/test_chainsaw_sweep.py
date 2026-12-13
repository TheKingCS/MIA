"""The chainsaw and firewood sweep (2026-12-13): everyday chainsaw, felling and firewood questions answered in code.

20 of 40 went to the model before, and "how do I cut down a leaning tree?" got plain felling, which misses the
barber chair. Each question here must reach craft_rule through its route and start with the answer
core/craft_rules.CHAINSAW (or an older row) gives; the dangerous jobs keep their warnings, and outside meanings stay
away from the chainsaw rows.
"""

from types import SimpleNamespace

import pytest

from core import craft_rules
from core.assistant_turn import _own_tool_for

ANSWERS = {
    'what chainsaw should I buy for firewood?': 'A chainsaw for firewood: a mid-',
    'what file size for my chainsaw chain?': 'The file size for a chainsaw ch',
    'why is my chainsaw cutting crooked?': 'A chainsaw cutting crooked: the',
    'what fuel mix does my chainsaw take?': "A chainsaw's fuel mix: most mod",
    'why is my chainsaw not oiling the chain?': "A chainsaw that isn't oiling th",
    'what is a felling notch?': 'A felling notch (the face cut) ',
    'what are chainsaw chaps?': 'Chainsaw chaps are leg covers w',
    'how do I cut a log that is pinched?': 'A pinched log or stuck bar: sto',
    'how do I limb a fallen tree?': 'Limbing a fallen tree: stand on',
    'how do I clean a chainsaw carburetor?': "Cleaning a chainsaw's carbureto",
    'how long should my chainsaw bar be?': 'Chainsaw bar length: a bar abou',
    'what is the difference between a gas and battery chainsaw?': 'Gas or battery chainsaw: batter',
    'how do I replace a chainsaw chain?': 'Replacing a chainsaw chain: eng',
    'how do I flip my chainsaw bar?': 'Flipping a chainsaw bar: each t',
    'how do I mill lumber with a chainsaw?': 'Milling a log into lumber: a ch',
    'how do I cut firewood to length?': 'Cutting firewood to length: mea',
    'what is the best wood splitting maul?': 'A splitting maul or axe: a 6 to',
    'how do I cut down a leaning tree?': 'A leaning tree is dangerous to ',
    'how do I take down a dead tree?': 'A dead tree is more dangerous t',
    'when should I call an arborist?': 'Call an arborist when a tree is',
}


@pytest.mark.parametrize("question", sorted(ANSWERS))
def test_each_chainsaw_question_is_answered_in_code(question):
    """Each sweep question routes to craft_rule and gets its own answer, never the model's."""
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(ANSWERS[question])


def test_a_leaning_tree_warns_of_the_barber_chair_and_the_arborist():
    """A leaning tree names the barber chair and says when to call an arborist."""
    answer = craft_rules.craft_rule(None, "how do I cut down a leaning tree?")
    assert "barber chair" in answer and "arborist" in answer


def test_the_chainsaw_carburetor_said_the_other_way_round_is_the_engine_answer():
    """Adjusting the carburetor on my chainsaw reaches the older engine answer through equipment_rule."""
    from core import equipment_rules

    question = "how do I adjust the carburetor on my chainsaw?"
    assert _own_tool_for(SimpleNamespace(), question) == ("equipment_rule", True)
    assert equipment_rules.equipment_rule(None, question).startswith("Adjusting a chainsaw carburetor")


def test_power_lines_are_the_utilitys():
    """The arborist answer says never to cut near power lines yourself."""
    assert "power lines" in craft_rules.craft_rule(None, "when should I call an arborist?")


def test_outside_meanings_stay_off_the_chainsaw_rows():
    """A leaning fence, a file on the computer and a dead battery never get chainsaw answers."""
    for question in ("why is my fence leaning?", "what file size can I email?", "how do I replace a dead battery?"):
        assert not (craft_rules.craft_rule(None, question) or "").startswith(("A leaning tree", "The file size", "A dead tree"))
