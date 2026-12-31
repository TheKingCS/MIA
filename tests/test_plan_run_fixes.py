"""
tests.test_plan_run_fixes
===========================
What the live-model run of 2026-12-30 found in planning (C01-T02, D-031) and in turning an objective into tasks
(C04-T01, D-032), each checked with cases of its own (never the live cases): a how-to with nothing in his records is
the model's; a lookup that found nothing never stands in for the plan; a tool's name narrated is asked again; a
business already chosen gets no list of other starts; a plan asked for is given whole, nothing saved unasked; changes
that came to nothing leave the model's plan as the answer, said once; and getting ready for fire season is planning,
while a fire happening now still gets the floor. And what the PC run of 2026-12-31 (run 3) still found: a plan with
nothing to save runs no change but its own draft and is asked for again; the plan written beside the first lookups is
the answer; a lookup promised is asked for again; a job's steps are the model's, not a records sheet's; what he said
is found in code; an answer naming her tools is asked for in plain words.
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


def test_a_plan_or_a_breakdown_is_asked_for_but_her_own_week_and_garden_plans_and_a_plan_he_tells_are_not():
    for said in ("Plan a weekend to replace the water heater.", "Break it down into tasks with priorities.",
                 "Turn this into tasks: fence the goat pen by April.", "Split it into tasks and rank them."):
        assert asks_for_plan(said), said
    for said in ("plan my week", "Plan my garden for spring.", "What's on my calendar tomorrow?",
                 "I'm planning to use cedar for the siding."):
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


def test_saves_he_asked_for_that_came_to_nothing_leave_the_models_plan_as_the_answer_said_once(ctx):  # noqa: F811
    calls = [ToolCall(name="add_maintenance_task", arguments={"asset_name": "Chicken Coop", "title": t,
                                                              "interval_days": 7}) for t in ("Clean", "Patch", "Paint")]
    ctx.llm = SimpleNamespace(chat_with_tools=lambda m, t: ChatReply(content=PLAN, tool_calls=calls))
    turn = run_assistant_turn(ctx, ctx.conversations.create_conversation(),
                              "Plan getting the coop ready for winter, and add the upkeep tasks for the coop to my list.")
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


# ---- the PC run of 2026-12-31 (run 3): what still missed, checked with cases of its own


class _Seq:
    """A model that gives these replies in turn and remembers what it was offered."""

    def __init__(self, *replies):
        """The replies, in order."""
        self.replies, self.offered = list(replies), []

    def chat_with_tools(self, messages, tools):
        """The next reply."""
        self.offered.append([t.get("function", {}).get("name") for t in tools])
        return self.replies.pop(0)


def test_a_plan_with_nothing_to_save_is_told_apart_from_one_that_asks_for_a_save():
    from core.assistant_chat import plan_only

    assert plan_only("Plan the first month of selling goat milk soap.")
    assert plan_only("Objective: fence the orchard by May. Break it into tasks with priorities.")
    assert not plan_only("Plan the fence job and add the steps as tasks.")
    assert not plan_only("Plan the move and put the first step on my calendar for Monday.")
    assert not plan_only("What's on my calendar tomorrow?")


def test_a_plan_with_nothing_to_save_is_offered_no_change_but_its_own_draft(ctx):  # noqa: F811
    from core.assistant_chat import PLAN_DRAFT_TOOLS, build_chat_request
    from core.main_thread import changes_records

    _m, tools = build_chat_request(ctx, ctx.conversations.create_conversation(),
                                   "Plan the first month of selling goat milk soap, and break it into tasks.")
    names = [t["function"]["name"] for t in tools]
    assert all(not changes_records(n) or n in PLAN_DRAFT_TOOLS for n in names)


def test_saves_nobody_asked_for_in_a_plans_turn_never_run_and_the_plan_is_asked_for_again(ctx):  # noqa: F811
    def notes():
        """The mower's notes as they stand."""
        return [str(getattr(x, "notes", "")) for x in ctx.maintenance.all_assets() if x.name == "Riding Mower"]

    before = notes()
    calls = [ToolCall(name="add_asset_note", arguments={"asset_name": "Riding Mower", "note": n})
             for n in ("Soap stall", "Lye order", "Molds")]
    ctx.llm = _Seq(ChatReply(content="", tool_calls=calls), ChatReply(content=PLAN, tool_calls=[]))
    turn = run_assistant_turn(ctx, ctx.conversations.create_conversation(),
                              "Plan the first month of selling goat milk soap at the market.")
    assert turn.replies[0].startswith("Here's how I'd go about it") and len(turn.replies) == 1
    assert notes() == before  # nothing he didn't ask for was saved
    assert ctx.llm.offered[-1] == []  # asked again with no tools


def test_a_plan_written_beside_the_first_lookups_is_the_answer_not_the_last_rounds_chatter(monkeypatch):
    monkeypatch.setattr(tool_loop, "loop_ok", lambda context: True)
    life = SimpleNamespace(assistant_actions=_registry(("list_open_goals", "No goals yet.")), config=None)
    tools = [{"function": {"name": "list_open_goals"}}]
    model = _Model(ChatReply(content=PLAN, tool_calls=[ToolCall(name="list_open_goals", arguments={})]),
                   ChatReply(content="I found nothing on that.", tool_calls=[]))
    reply = tool_loop.run(life, model, [], tools, "Plan turning the spare room into a pantry.")
    assert reply.content.startswith("Here's how I'd go about it")


def test_an_answer_that_promises_a_lookup_still_to_come_is_asked_for_again(monkeypatch):
    monkeypatch.setattr(tool_loop, "loop_ok", lambda context: True)
    life = SimpleNamespace(assistant_actions=_registry(("list_open_goals", "Fence the goat pen.")), config=None)
    tools = [{"function": {"name": "list_open_goals"}}]
    model = _Model(ChatReply(content="", tool_calls=[ToolCall(name="list_open_goals", arguments={})]),
                   ChatReply(content="Your goal is the goat pen. Next, I'll fetch the fencing guide.", tool_calls=[]),
                   ChatReply(content="Your goal is the goat pen: set the corner posts first.", tool_calls=[]))
    reply = tool_loop.run(life, model, [], tools, "What should I work on this weekend?")
    assert "corner posts" in reply.content and "fetch" not in reply.content
    assert tool_loop.promises_lookup("Next, I'll look it up in the library.")
    assert not tool_loop.promises_lookup("Set the posts, then I'd check them with a level.")


def test_the_steps_of_a_job_he_names_are_the_models_and_what_a_project_touches_is_still_the_sheets(ctx):  # noqa: F811
    from core import question_plans as q

    for said in ("Plan setting up a cold room in the basement.", "Help me plan winterizing the pump house.",
                 "I'm getting two goats in May. What's the plan from now until then?"):
        assert q.wants_steps(said), said
    for said in ("I'm planning to build a greenhouse.", "Plan my week.", "Am I ready for winter?"):
        assert not q.wants_steps(said), said
    talk = ctx.conversations.create_conversation()
    assert q.request(ctx, talk, "Plan setting up a cold room in the basement.") is None
    picture = q.request(ctx, ctx.conversations.create_conversation(), "I'm planning to build a greenhouse.")
    assert picture is None or picture[1].plan == "project picture"


def test_what_he_said_on_the_subject_is_found_in_code_one_word_inside_another_counting():
    from core.conversation_state import said_about

    talk = [SimpleNamespace(role="user", content=t) for t in (
        "First up is a chicken coop.", "It'll be 6 by 8 with a shed roof.", "I'll use cedar siding.",
        "Now the garden: tomatoes this year.", "What size did I say the coop would be?")]
    found = said_about(talk, "What size did I say the coop would be?")
    assert found[:2] == ["First up is a chicken coop.", "It'll be 6 by 8 with a shed roof."]
    assert "Now the garden: tomatoes this year." not in found[:2]


def test_an_answer_that_names_her_tools_is_asked_for_again_in_plain_words(ctx):  # noqa: F811
    named = ChatReply(content="First, use add_product to list the soap, then set_product_price.", tool_calls=[])
    ctx.llm = _Seq(named, ChatReply(content="First list the soap in your shop, then set its price.", tool_calls=[]))
    turn = run_assistant_turn(ctx, ctx.conversations.create_conversation(), "How do I start selling my soap?")
    assert "add_product" not in " ".join(turn.replies) and "list the soap" in turn.replies[-1]
