"""
tests.test_eighty_seventh_sweep
=================================

A money sweep (2026-12-02): after she prices something in code (a structure's build cost, or the cost of what one of
her answers sized: the hay, the rabbits), "save up for that" starts a savings goal for it (core/follow_on.savings_args
through core/assistant_turn._then_reply and add_savings_goal): the figure with its contingency, else the top of the
total, never a unit's price ("$8 to $15 each"), with the date he adds ("by June"); never after a price the model said,
nor after what he'd charge or sell for.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, follow_on


def _convo(*turns):
    """A conversation of alternating user and assistant turns, the last his."""
    roles = ["user", "assistant"]
    return E(messages=[E(role=roles[i % 2], content=t) for i, t in enumerate(turns)])


class _Actions:
    """The add_savings_goal tool and the routes the turns use, recorded."""

    _actions = {"add_savings_goal": 1, "hay_needed": 1, "meat_animals": 1}

    def __init__(self):
        """Nothing run yet."""
        self.ran = []

    def execute(self, context, name, args):
        """Records the call and says it."""
        self.ran.append((name, args))
        return f"Started a savings goal: {args['name']}."


def _then(question, follow):
    """Her follow-on reply and the tool calls it made, after `question` was answered."""
    context = E(assistant_actions=_Actions())
    said = assistant_turn._then_reply(context, _convo(question, "...", follow), follow)
    return said, context.assistant_actions.ran


def test_the_words_that_ask_for_it():
    """Each way he says it, a date kept with it."""
    for words in ("save up for that", "make that a savings goal", "let's start saving for it by next summer",
                  "I want to save for that", "ok, save for it in 6 months"):
        assert follow_on.kind(words) == "save", words


def test_a_build_and_the_hay_become_goals():
    """The coop at its figure with contingency; the hay at the top of its total, never the bale's price, with "by
    june" kept."""
    said, ran = _then("how much would a 10 by 12 chicken coop cost to build?", "save up for that")
    assert ran == [("add_savings_goal", {"name": "10 by 12 chicken coop", "amount": 2900.0})]
    said, ran = _then("how much hay do I need for 2 goats for the winter?", "save up for that by june")
    assert ran == [("add_savings_goal", {"name": "hay for 2 goats for the winter", "amount": 420.0, "by": "by june"})]


def test_never_a_model_price_nor_what_he_would_charge():
    """A generator's price the model said, a lawn he'd mow for pay, or an answer with no price: no goal made."""
    for question in ("how much does a 7000 watt generator cost?", "what should I charge to mow a lawn?",
                     "how big a coop for 6 hens?"):
        said, ran = _then(question, "save up for that")
        assert said is None and not ran, question
    assert follow_on.savings_args("how much should I charge to build a shed?", ["$1,200 to $2,000"], "save") is None
    assert follow_on._total_price("28 small squares at about $8 to $15 each is $224 to $420").group("high") == "420"
