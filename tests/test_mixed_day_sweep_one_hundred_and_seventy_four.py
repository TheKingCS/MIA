"""A hundred-and-seventy-fourth mixed day (2026-12-18): the flock, asked about.

What it is: "one of my hens is broody", "how do I tell if an egg is fertile", "how do I keep a rooster from attacking
me", "what's the best bedding for chickens" and "a raccoon killed two of my hens" went to the model (four had a row;
the bedding is a new core/animal_facts row, a named predator widened in core/animal_care). What it does: checks each
is routed and answered, that deep litter keeps its own answer, and, since this sweep's first route named a tool that
doesn't exist ("care_rule", silently passed over), that every route names a registered tool. How: through
`_own_tool_for`, `animal_facts.say`, `animal_care.care_rule` and the whole app's registry (tests/live_model_check's context).
"""

from types import SimpleNamespace

import pytest

from core import animal_care, animal_facts
from core.assistant_turn import _OWN_TOOLS, _own_tool_for


@pytest.mark.parametrize("said, tool, start", [
    ("one of my hens is broody", "animal_facts", "A broody hen"),
    ("how do I tell if an egg is fertile", "animal_facts", "Telling a fertile egg"),
    ("how do I keep a rooster from attacking me", "animal_facts", "A rooster that attacks people"),
    ("what's the best bedding for chickens", "animal_facts", "Bedding for chickens"),
    ("a raccoon killed two of my hens", "animal_care", "Reading what got the birds")])
def test_each_flock_question_is_routed_and_answered(said, tool, start):
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    answer = animal_facts.say(None, said) if tool == "animal_facts" else animal_care.care_rule(None, said)
    assert answer.startswith(start)


def test_deep_litter_keeps_its_own_answer():
    assert animal_facts.say(None, "how do I do deep litter in the coop").startswith("Two ways, both fine")


def test_every_route_names_a_registered_tool():
    from tests import live_model_check  # the whole app's tools on temporary data (the engine world registers fewer)

    context = live_model_check._build_context()
    registered = set(context.assistant_actions._actions)
    assert {name for name, _pattern, _words in _OWN_TOOLS} - registered == set()
