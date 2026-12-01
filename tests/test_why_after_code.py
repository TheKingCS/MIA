"""
tests.test_why_after_code
===========================

"Why?" after one of her code answers (core/assistant_turn._why_reply; brainstorm round 19's "the numbers behind it"):
the answer's own module says its reasons (the food plan's figures and the USDA's pounds a quart, the rotation's rule,
what the homestead made counted from its records, the brainstorm's words that picked each block), never a reason the
model makes up; a "why?" after anything else is left to the model.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn


def _talk(*said):
    """A conversation where he said these, in order, and MIA answered each."""
    messages = []
    for words in said:
        messages += [E(role="user", content=words), E(role="assistant", content="(her answer)")]
    return E(messages=messages)


def test_why_after_the_food_plan_the_rotation_and_a_brainstorm_is_their_own_reasons():
    plan = assistant_turn._why_reply(E(), _talk("how big a garden do I need for 4 people"), "why?")
    assert plan.startswith("It's worked out for 4 people (what you said).") and "2 lb of green beans a quart" in plan
    rule = assistant_turn._why_reply(E(), _talk("can I plant tomatoes where they were last year?"), "why is that?")
    assert rule.startswith("Crops in the same family share the same soil-borne pests and diseases")
    idea = assistant_turn._why_reply(E(), _talk("how could I automate the chicken coop door"),
                                     "how did you work that out?")
    assert idea.startswith('Your words picked the blocks: Coop door (12 V linear actuator) because you said "coop door"')
    assert "Daylight (photoresistor) to know dawn from dusk" in idea and "Tank low" not in idea


def test_why_after_anything_else_or_with_no_question_before_is_the_models():
    assert assistant_turn._why_reply(E(), _talk("tell me a joke"), "why?") is None
    assert assistant_turn._why_reply(E(), _talk(), "why?") is None
    assert assistant_turn._why_reply(E(), _talk("how big a garden do I need for 4 people"), "why not corn?") is None
