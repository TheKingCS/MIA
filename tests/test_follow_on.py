"""
tests.test_follow_on
======================

What comes after one of her code answers, from that answer (core/follow_on.py and core/assistant_turn._then_reply, an
eleventh live sweep in one conversation, 2026-12-01): "how much would that cost?" after the hay, the rabbits, the
fruit trees or the hives is its cost; "make it a project" after a structure's cost starts its project at his size;
"add those materials to my list" then says they're on its needs list already, never the grocery list. And a
twelfth's: a generator's cost, what to preserve from the food plan, a part's price, "remind me to do that Saturday".
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, follow_on


def _convo(*said):
    """A conversation of his messages."""
    return E(messages=[E(role="user", content=s) for s in said])


def test_his_follow_on_words_are_read():
    assert follow_on.kind("how much would that cost?") == "cost"
    assert follow_on.kind("what would that cost to set up?") == "cost"
    assert follow_on.kind("make it a project") == "project"
    assert follow_on.kind("add those materials to my shopping list") == "list"
    assert follow_on.kind("how much would a shed cost?") == ""


def test_the_hay_and_the_rabbits_are_priced_from_the_question_they_follow():
    hay = assistant_turn._then_reply(E(assistant_actions=None), _convo(
        "how much hay do I need for 2 goats for the winter?", "how much would that cost?"), "how much would that cost?")
    assert hay.startswith("The 1,380 lb of hay: 28 small squares at about $8 to $15 each is $224 to $420")
    rabbits = assistant_turn._then_reply(E(assistant_actions=None), _convo(
        "how many rabbits for meat for a family of 4?", "what would that cost to set up?"),
        "what would that cost to set up?")
    assert rabbits.startswith("Setting up 4 does (one spare) and 1 buck")


def test_make_it_a_project_then_the_list_never_goes_to_groceries():
    ran = []

    class Actions:
        _actions = {"start_plan_project": 1}

        def execute(self, context, name, args):
            ran.append((name, args))
            return 'Started the project "10 x 12 ft chicken coop".'

    context = E(assistant_actions=Actions())
    ask = "how much would a 10 by 12 chicken coop cost to build?"
    said = assistant_turn._then_reply(context, _convo(ask, "make it a project"), "make it a project")
    assert said.startswith("Started the project") and ran[0][0] == "start_plan_project"
    assert ran[0][1]["name"] == "chicken coop" and ran[0][1]["size"] == ask
    convo = E(messages=[E(role="user", content=ask), E(role="assistant", content="Materials for..."),
                        E(role="user", content="make it a project"),
                        E(role="assistant", content='Started the project "10 x 12 ft chicken coop".'),
                        E(role="user", content="add those materials to my list")])
    said = assistant_turn._then_reply(context, convo, "add those materials to my list")
    assert said.startswith("That's started already as 10 x 12 ft chicken coop") and len(ran) == 1


def test_a_project_only_follows_a_build_she_priced():
    """The review (2026-12-01): an iPad's cost, a recipe's or a repair's is never a project."""
    class Actions:
        _actions = {"start_plan_project": 1}

        def execute(self, context, name, args):
            raise AssertionError("never started")

    for ask in ("what would an ipad cost?", "how much would it cost to make pad thai for 4?",
                "how much would it cost to repair a 10x12 deck?"):
        assert assistant_turn._then_reply(E(assistant_actions=Actions()), _convo(ask, "make it a project"),
                                          "make it a project") is None, ask


def test_a_cost_after_a_chat_is_never_hers():
    assert assistant_turn._then_reply(E(assistant_actions=None), _convo("I had a rough day", "how much would that cost?"),
                                      "how much would that cost?") is None


def test_the_twelfth_sweeps_follow_ons(monkeypatch):
    """A generator's cost from its sized answer, what to preserve from the food plan, a part's price from what she
    just made, and "remind me to do that Saturday" titled from the question it follows."""
    context = E(assistant_actions=None)
    said = assistant_turn._then_reply(context, _convo("what size generator do I need?", "how much would that cost?"),
                                      "how much would that cost?")
    assert said.startswith("A portable generator around 2,000 running watts: about $400 to $1,100")
    said = assistant_turn._then_reply(context, _convo("how much should I plant to feed my family of 4?",
                                                      "what should I preserve from that?"),
                                      "what should I preserve from that?")
    assert said.startswith("To put by a year's worth for 4 people")
    made = E(messages=[E(role="user", content="make me a seed starting pot"),
                       E(role="assistant", content="Made seed-starting-pot.stl: about 36m to print and about 19 g of "
                                                   "filament (6.5 m)."),
                       E(role="user", content="how much should I sell it for?")])
    said = assistant_turn._then_reply(context, made, "how much should I sell it for?")
    assert said.startswith("It costs about $1.06 to make: $0.38 of plastic (a typical spool price), $0.18 of "
                           "printer time")
    ran = []

    class Actions:
        _actions = {"add_calendar_event": 1}

        def execute(self, c, name, args):
            ran.append((name, args))
            return "added"

    assistant_turn._then_reply(E(assistant_actions=Actions()), _convo("what should I plant this month?",
                                                                     "remind me to do that saturday"),
                               "remind me to do that saturday")
    assert ran[0][1]["title"] == "Follow up on: what should I plant this month" and ran[0][1]["date"]
    assert assistant_turn._reminder_reply(E(), "remind me to do that saturday") is None


def test_a_reminder_about_that_keeps_its_time_and_follows_a_real_question():
    """The review (2026-12-01): "Saturday at 3pm" keeps its time, "ok thanks" is never what "that" is."""
    ran = []

    class Actions:
        _actions = {"add_calendar_event": 1}

        def execute(self, c, name, args):
            ran.append(args)
            return "added"

    context = E(assistant_actions=Actions())
    assistant_turn._then_reply(context, _convo("what should I plant this month?", "ok thanks",
                                               "remind me to do that saturday at 3pm"),
                               "remind me to do that saturday at 3pm")
    assert ran[0]["title"] == "Follow up on: what should I plant this month" and ran[0]["time"] == "15:00"
    assert assistant_turn._then_reply(context, _convo("ok thanks", "remind me to do that saturday"),
                                      "remind me to do that saturday") is None
