"""
tests.test_eighty_seventh_sweep
=================================

A money sweep (2026-12-02): after she prices something in code (a structure's build cost, or the cost of what one of
her answers sized: the hay, the rabbits), "save up for that" starts a savings goal for it (core/follow_on.savings_args
through core/assistant_turn._then_reply and add_savings_goal): the figure with its contingency, else the top of the
total, never a unit's price ("$8 to $15 each"), with the date he adds ("by June"); never after a price the model said,
nor after what he'd charge or sell for. And its fresh review's cases: only a figure the answer marks as the whole
(a build's with contingency, never one only part priced; installed; to start; a total after a unit's price; a
generator with its transfer switch), the goal named from what she priced, and said where the figure came from.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, follow_on


def _convo(*turns):
    """A conversation of alternating user and assistant turns, the last his."""
    roles = ["user", "assistant"]
    return E(messages=[E(role=roles[i % 2], content=t) for i, t in enumerate(turns)])


class _Actions:
    """The add_savings_goal tool and the routes the turns use (the hay, the rabbits, a generator, solar, fruit
    trees), recorded."""

    _actions = {"add_savings_goal": 1, "hay_needed": 1, "meat_animals": 1, "generator_size": 1, "size_solar": 1,
                "fruit_trees": 1}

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
    """The coop at its figure with contingency, named as she priced it and said where its figure came from; the hay
    at the top of its total, never the bale's price, with "by june" kept."""
    said, ran = _then("how much would a 10 by 12 chicken coop cost to build?", "save up for that")
    assert ran == [("add_savings_goal", {"name": "10 x 12 ft chicken coop for 30 hens", "amount": 2900.0})]
    assert said.startswith("From the price I worked out ($2,900 for 10 x 12 ft chicken coop for 30 hens): Started")
    said, ran = _then("how much hay do I need for 2 goats for the winter?", "save up for that by june")
    assert ran == [("add_savings_goal", {"name": "hay for 2 goats for the winter", "amount": 420.0, "by": "by june"})]


def test_never_a_model_price_nor_what_he_would_charge():
    """A generator's price the model said, a lawn he'd mow for pay, or an answer with no price: no goal made; the
    hay's total read past its bale price."""
    for question in ("how much does a 7000 watt generator cost?", "what should I charge to mow a lawn?",
                     "how big a coop for 6 hens?"):
        said, ran = _then(question, "save up for that")
        assert said is None and not ran, question
    assert follow_on.savings_args("how much should I charge to build a shed?", ["$1,200 to $2,000"], "save") is None
    assert follow_on.priced_total("28 small squares at about $8 to $15 each is $224 to $420") == (420.0, "")


def test_the_review_of_the_savings_round():
    """The fresh review's cases (2026-12-02): the rabbits' start-up total, never a cage's; a generator with its
    transfer switch; solar installed; a build only part priced, or a fence misread, asks how much; "make a raised
    bed" is spending; more ways of saying it, "over 6 months" read as in 6 months; "I'll save for that" is his."""
    for question, name, amount in (
            ("how many rabbits do I need to feed a family of 4?", "rabbits to feed a family of 4", 1100.0),
            ("what size generator do I need for my house?", "a portable generator (2,000 W) and its transfer switch",
             1600.0),
            ("how much solar do I need for 900 kwh a month?", "9.87 kW of solar panels, installed", 34545.0),
            ("how many fruit trees for a family of 4?", "fruit trees for a family of 4", 240.0),
            ("I want to build a 10x12 shed", "10 x 12 ft gable shed", 2300.0)):
        said, ran = _then(question, "save up for that")
        assert ran == [("add_savings_goal", {"name": name, "amount": amount})], question
    for question in ("how much would a 12x20 greenhouse cost?", "how much would it cost to fence 2 acres?"):
        said, ran = _then(question, "save up for that")
        assert said.startswith("I didn't work out a whole price") and not ran, question
    assert follow_on.savings_args("how much would it cost to make a 4x8 raised bed?",
                                  ["Materials for the 4 x 8 ft raised bed: about $90, or $100 with a 10% contingency."],
                                  "save for it") == {"name": "4 x 8 ft raised bed", "amount": 100.0}
    for words in ("can you save up for that?", "start a savings goal for that", "save for that by 6/1",
                  "save up for that, by june"):
        assert follow_on.kind(words) == "save", words
    assert follow_on.kind("I'll save for that") != "save"
    got = follow_on.savings_args("how many fruit trees for a family of 4?", ["4 fruit trees bare-root at about $35 to "
                                 "$60 each: $140 to $240"], "save for it over 6 months")
    assert got["by"] == "in 6 months"
