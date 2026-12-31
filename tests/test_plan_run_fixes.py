"""
tests.test_plan_run_fixes
===========================
What the live-model run of 2026-12-30 found in planning (C01-T02, D-031) and in turning an objective into tasks
(C04-T01, D-032), each checked with cases of its own (never the live cases): a how-to with nothing in his records is
the model's; a lookup that found nothing never stands in for the plan; a tool's name narrated is asked again; a
business already chosen gets no list of other starts; a plan asked for is given whole, nothing saved unasked; changes
that came to nothing leave the model's plan as the answer, said once; and getting ready for fire season is planning,
while a fire happening now still gets the floor.
"""

from types import SimpleNamespace

import pytest

import core.tool_loop as tool_loop
from core.assistant_actions import AssistantAction, AssistantActionRegistry
from core.assistant_chat import PLAN_NOTE, asks_for_plan
from core.assistant_turn import run_assistant_turn
from core.first_aid_floor import detect
from core.llm_manager import ChatReply, ToolCall
from core.question_plans import asks_how
from core.side_start import chosen_business, say
from tests.test_passing_mentions import ctx  # noqa: F401 - the fixture: her stores on temporary files

PLAN = ("Here's how I'd go about it, step by step. First, clear the beds and check every vent and seal. Second, "
        "fix the heater and test it for two nights. Third, get the trays, mix and seed in. Fourth, sow the first "
        "flats a week after the heater's tested, then keep the temperature log every morning. Fifth, harden off.")


def test_a_how_to_or_a_plan_asked_for_is_told_apart_from_a_question_about_his_records():
    for said in ("How should I move the goats to the far pasture?", "Plan the first week of a farmers market stall.",
                 "Walk me through fencing the orchard.", "What's the best way to store seed potatoes?"):
        assert asks_how(said), said
    for said in ("How much do my rentals make?", "Are my tenants paid up?", "Which products sell best?"):
        assert not asks_how(said), said


def test_a_plan_or_a_breakdown_is_asked_for_but_her_own_week_and_garden_plans_are_her_tools():
    for said in ("Plan a weekend to replace the water heater.", "Break it down into tasks with priorities.",
                 "Turn this into tasks: fence the goat pen by April.", "Split it into tasks and rank them."):
        assert asks_for_plan(said), said
    for said in ("plan my week", "Plan my garden for spring.", "What's on my calendar tomorrow?"):
        assert not asks_for_plan(said), said
    assert "never instead of the plan" in PLAN_NOTE and "unless they asked you to" in PLAN_NOTE


def test_a_business_already_chosen_gets_no_list_of_other_starts():
    assert chosen_business("I'd like to sell hand-poured candles as a side business.") == "hand-poured candles"
    assert chosen_business("Thinking about a side hustle selling sourdough.") == "sourdough"
    assert chosen_business("I have $300 to start a side business, what should I do?") is None
    assert chosen_business("What could I sell as a side gig?") is None
    said = say(SimpleNamespace(), "I'd like to sell hand-poured candles as a side business. Plan the first month.")
    assert said.startswith("You've already picked it: hand-poured candles.") and "Seedlings" not in said


def _registry(*actions):
    """A registry with these (name, answer) lookups."""
    registry = AssistantActionRegistry()
    for name, said in actions:
        registry.register(AssistantAction(name=name, domain="money", description=name,
                                          parameters={"type": "object", "properties": {}},
                                          handler=lambda c, a, said=said: said, trigger_phrases=(name,)))
    return registry


class _Model:
    """Replies in order."""

    def __init__(self, *replies):
        """The replies to give in turn."""
        self.replies = list(replies)

    def chat_with_tools(self, messages, tools):
        """The next reply."""
        return self.replies.pop(0)


def test_a_lookup_that_found_nothing_never_stands_in_for_the_plan(monkeypatch):
    monkeypatch.setattr(tool_loop, "loop_ok", lambda context: True)
    life = SimpleNamespace(assistant_actions=_registry(("list_open_goals", "You have no goals tracked yet.")), config=None)
    tools = [{"function": {"name": "list_open_goals"}}]
    plan = "Buy two 300 gallon totes in May, then set the first one under the north downspout by June 15."
    model = _Model(ChatReply(content="", tool_calls=[ToolCall(name="list_open_goals", arguments={})]),
                   ChatReply(content=plan, tool_calls=[]))
    reply = tool_loop.run(life, model, [], tools, "Plan a rain tote setup for the garden by summer.")
    assert "300 gallon" in reply.content and "no goals" not in reply.content


def test_an_answer_that_narrates_one_of_her_tools_is_asked_for_again(monkeypatch):
    monkeypatch.setattr(tool_loop, "loop_ok", lambda context: True)
    life = SimpleNamespace(assistant_actions=_registry(("list_open_goals", "Fence the goat pen.")), config=None)
    tools = [{"function": {"name": "list_open_goals"}}]
    model = _Model(ChatReply(content="", tool_calls=[ToolCall(name="list_open_goals", arguments={})]),
                   ChatReply(content="I'll run the list_open_goals function again to check.", tool_calls=[]),
                   ChatReply(content="Your open goal is fencing the goat pen; start with the corner posts.",
                             tool_calls=[]))
    reply = tool_loop.run(life, model, [], tools, "What should I work on first this weekend?")
    assert "list_open_goals" not in reply.content and "corner posts" in reply.content


def test_changes_that_came_to_nothing_leave_the_models_plan_as_the_answer_said_once(ctx):  # noqa: F811
    calls = [ToolCall(name="add_maintenance_task", arguments={"asset_name": "Chicken Coop", "title": t,
                                                              "interval_days": 7}) for t in ("Clean", "Patch", "Paint")]
    ctx.llm = SimpleNamespace(chat_with_tools=lambda m, t: ChatReply(content=PLAN, tool_calls=calls))
    turn = run_assistant_turn(ctx, ctx.conversations.create_conversation(),
                              "Objective: get the coop ready for winter. Break it into upkeep tasks for the coop with priorities.")
    assert turn.replies[0].startswith("Here's how I'd go about it")
    assert len(turn.replies) == 2 and turn.replies[1].startswith("Not saved: I don't have a tracked item")
    assert sum("Chicken Coop" in r for r in turn.replies) == 1


def test_a_change_that_ran_is_still_said_as_before(ctx):  # noqa: F811
    call = ToolCall(name="add_asset_note", arguments={"asset_name": "Riding Mower", "note": "New belt"})
    ctx.llm = SimpleNamespace(chat_with_tools=lambda m, t: ChatReply(content=PLAN, tool_calls=[call]))
    turn = run_assistant_turn(ctx, ctx.conversations.create_conversation(), "Put a note on the mower: new belt.")
    assert turn.replies == ["Noted on Riding Mower: New belt"]


@pytest.mark.parametrize("said", [
    "Help me get the farm ready for fire season: clear the brush line and fill the stock tank.",
    "Make a wildfire season checklist for the homestead.",
    "We need to prep the house before wildfire season. Rank what to do first.",
])
def test_getting_ready_for_fire_season_is_planning(said):
    assert detect(said) is None


@pytest.mark.parametrize("said", [
    "We were getting the land ready for wildfire season and now there's smoke coming over the hill",
    "Getting ready for fire season, but there's a wildfire three miles away",
    "I was prepping for fire season and the grass fire is spreading to the shed",
    "Ready for fire season? The barn is on fire!",
    "There's a wildfire coming toward the house",
])
def test_a_fire_happening_now_still_gets_the_floor_beside_those_words(said):
    assert detect(said) == "fire"


def test_a_how_to_that_names_a_plans_word_goes_to_the_model_when_his_records_hold_nothing(ctx):  # noqa: F811
    from core import question_plans

    ctx.llm = SimpleNamespace(chat_with_tools=lambda m, t: ChatReply(content=PLAN, tool_calls=[]))
    said = "How should I move six goats to a new pen across the property without spooking them?"
    assert question_plans.request(ctx, ctx.conversations.create_conversation(), said) is None
    asked = question_plans.request(ctx, ctx.conversations.create_conversation(), "How are my rental properties doing?")
    assert asked is None or asked[1].plan == "rentals"  # a question about his records still goes to its plan
