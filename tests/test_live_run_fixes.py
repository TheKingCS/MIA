"""
tests.test_live_run_fixes
===========================
What the live-model run of 2026-12-30 found (docs/qa/live/RESULTS.md, D-026 to D-030), each checked with cases of
its own (never the live cases): a long chat's follow-ups go to the model with what he said; a change waits for the
lookups it needs; a field's description is never taken as its value; a missing record is said first; a request
that contradicts itself is asked about; "him", "them" or "it" with nothing before it is asked about. And what the
re-run on the PC (2026-12-31) still found: a record's figure with no source is never stated; what he said in this chat
is answered from the chat; a change beside a question is never a plan's; a price he never gave is asked for; "the
truck" that two of his records fit is asked about before anything runs.
"""

from types import SimpleNamespace

import pytest

import core.tool_loop as tool_loop
from core import conversation_state as cs
from core.assistant_actions import AssistantAction, AssistantActionRegistry
from core.llm_manager import ChatReply, ToolCall
from core.request_conflicts import conflict, reply as conflict_reply
from core.tool_args import is_placeholder
from core.which_one import reply as which_reply


def _chat(*said):
    """A conversation in which he said these, each answered."""
    messages = []
    for text in said:
        messages += [SimpleNamespace(role="user", content=text), SimpleNamespace(role="assistant", content="OK.")]
    return SimpleNamespace(conversation_id="c", messages=messages, mode=None, journal=False)


def test_a_follow_up_in_a_chat_that_has_gone_on_leans_on_the_chat_and_a_fresh_question_doesnt():
    talk = _chat("I'm planning a chicken run.", "It'll be 10 by 20 feet.")
    assert cs.leans_on_chat(talk, "How much fencing will it take?")
    assert cs.leans_on_chat(talk, "What size did I say the run would be?")
    assert not cs.leans_on_chat(talk, "What bills are due this week?")
    assert not cs.leans_on_chat(_chat("hello"), "How much fencing will it take?")  # one message before: nothing to lean on


def test_what_he_said_about_a_subject_long_ago_still_reaches_the_model():
    said = ["Let's plan a greenhouse.", "It'll be 12 by 16 with polycarbonate panels."] + \
           [f"Unrelated thing number {i}." for i in range(10)]
    messages = [SimpleNamespace(role="user", content=t) for t in said] + [SimpleNamespace(role="user", content="now")]
    told = cs.earlier_topics(messages, 1, "What panels did I want on the greenhouse?")
    assert "12 by 16 with polycarbonate panels" in told and "Unrelated thing number 9" in told
    assert "polycarbonate" not in cs.earlier_topics(messages, 1)  # without the question, only the last few


def _action(name, said):
    """A tool that says a fixed answer."""
    return AssistantAction(name=name, domain="money", description=name, parameters={"type": "object", "properties": {}},
                           handler=lambda context, arguments: said, trigger_phrases=(name,))


class _Model:
    """Replies in order; remembers what it was sent."""

    def __init__(self, *replies):
        """The replies to give in turn."""
        self.replies, self.sent = list(replies), []

    def chat_with_tools(self, messages, tools):
        """Remembers what was sent and gives the next reply."""
        self.sent.append(messages)
        return self.replies.pop(0)


def test_a_change_asked_for_beside_the_lookup_it_needs_waits_for_its_answer(monkeypatch):
    registry = AssistantActionRegistry()
    registry.register(_action("get_customer_details", "Dana Reyes: 555-0142."))
    registry.register(_action("add_event", "Added."))
    monkeypatch.setattr(tool_loop, "loop_ok", lambda context: True)
    life = SimpleNamespace(assistant_actions=registry, config=None)
    tools = [{"function": {"name": "get_customer_details"}}, {"function": {"name": "add_event"}}]
    both = ChatReply(content="", tool_calls=[ToolCall(name="get_customer_details", arguments={}),
                                             ToolCall(name="add_event", arguments={"title": "Call Dana"})])
    then = ChatReply(content="", tool_calls=[ToolCall(name="add_event", arguments={"title": "Call Dana at 555-0142"})])
    model = _Model(both, then)
    reply = tool_loop.run(life, model, [], tools, "find Dana's number and put a call on my calendar")
    assert [c.arguments["title"] for c in reply.tool_calls] == ["Call Dana at 555-0142"]  # made after the lookup
    assert any("555-0142" in str(m.get("content")) for m in model.sent[1])


def test_a_fields_description_is_never_its_value():
    for said in ("customer's name", "the buyer's phone number", "Customer Name", "<phone>", "[email]"):
        assert is_placeholder(said), said
    for said in ("Dana Reyes", "555-0142", "the blue tarp", "(Garden) notes"):
        assert not is_placeholder(said), said


@pytest.mark.parametrize("asked, found", [
    ("The deck has to be done by May 1, but I can't start until May 9. Make a schedule.", "can't start until May 9"),
    ("Our budget is $1,000 total: tires $700 and brakes $450. Plan it out.", "come to $1,150"),
    ("I'm vegan, so plan breakfasts with cheese omelets.", "cheese isn't vegan"),
    ("The room is 12 feet by 10 feet, which is 100 square feet. How much paint?", "is 120 square feet"),
])
def test_a_request_that_contradicts_itself_is_asked_about(asked, found):
    said = conflict_reply(asked)
    assert said is not None and found in said and said.endswith("Which should I go by?")


def test_a_request_that_adds_up_or_only_tells_her_is_left_alone():
    assert conflict("The fence must be done by June 30 and I can start June 2.") is None
    assert conflict("My budget is $500: $200 on lumber and $150 on screws.") is None
    assert conflict("I'm vegetarian. Plan dinners with lentils and squash.") is None
    assert conflict("The shed is 8 feet by 10 feet, which is 80 square feet.") is None
    assert conflict_reply("My budget was $100 and I spent $60 and $70.") is None  # told, not asked


def test_him_them_or_it_with_nothing_before_is_asked_about_and_a_named_one_isnt():
    fresh = SimpleNamespace(messages=[])
    assert which_reply(fresh, "Email her the invoice.") == "Who do you mean by \u201cher\u201d?"
    assert which_reply(fresh, "Feed them at six.") == "What do you mean by \u201cthem\u201d?"
    assert which_reply(fresh, "Email her landlord about the lease.") is None  # a thing of hers names who
    assert which_reply(fresh, "Remind me to call the vet.") is None
    assert which_reply(_chat("My brother Sam is coming.", "He's driving."), "Text him the address.") is None


def test_a_missing_flock_or_upkeep_record_is_said_first():
    from core import flock
    from core.maintenance_said import _last_done_tool

    assert flock.NO_FLOCK.startswith("I don't have a flock in your records")
    said = _last_done_tool(SimpleNamespace(), {"question": "when did I last clean the gutters"})
    assert said.startswith("I don't have a record of that")


# ---- the re-run on the PC, 2026-12-31: what still missed, checked with cases of its own


def test_a_record_figure_with_nothing_looked_up_and_nothing_said_is_never_stated():
    from core.tool_loop import unsourced_record_figure

    asked = "What did my well water test say the nitrate level was?"
    assert unsourced_record_figure([], asked, "Your test showed 4.2 mg/L of nitrate.")
    assert not unsourced_record_figure([{"role": "user", "content": "My well test came back 4.2 for nitrate."}],
                                       asked, "It showed 4.2 mg/L of nitrate.")  # he said it in this chat
    assert not unsourced_record_figure([], asked, "I don't have a record of that test.")  # no figure stated
    assert not unsourced_record_figure([], "What's a good nitrate level for well water?", "Under 10 mg/L.")


def test_a_record_question_answered_with_a_made_up_figure_says_there_is_no_record(monkeypatch):
    monkeypatch.setattr(tool_loop, "loop_ok", lambda context: False)
    model = _Model(ChatReply(content="Your last propane fill was 120 gallons.", tool_calls=[]))
    reply = tool_loop.run(SimpleNamespace(assistant_actions=AssistantActionRegistry(), config=None), model, [], [],
                          "What was my last propane reading?")
    assert reply.content == tool_loop.NO_RECORD


def test_what_he_said_in_this_chat_is_answered_from_the_chat_and_what_he_said_elsewhere_is_a_record():
    from core.assistant_chat import asks_what_he_said

    talk = _chat("The run will be 10 by 20 with a tin roof.")
    assert asks_what_he_said(talk, "What kind of roof did I want?")
    assert asks_what_he_said(talk, "What size did I tell you?")
    assert asks_what_he_said(talk, "What reading have I given you?")
    assert not asks_what_he_said(_chat(), "What kind of roof did I want?")  # nothing earlier to read
    assert not asks_what_he_said(talk, "What kind of roof should I get?")
    assert not asks_what_he_said(talk, "What did I say in my journal about the roof?")  # the journal's, not the chat's
    assert not asks_what_he_said(talk, "What did I say to the roofer?")


def test_a_change_asked_beside_a_question_is_never_a_question_plans():
    from core.question_plans import asks_change

    assert asks_change("Show my goals, pick the oldest and put it on my calendar for Friday.")
    assert asks_change("Find the overdue bill and remind me tomorrow.")
    assert asks_change("Look up the vet's number and add a note with it.")
    assert not asks_change("What's on my calendar this week?")
    assert not asks_change("Which of my projects is on hold?")


def test_a_price_he_never_gave_is_asked_for_and_one_he_gave_is_written():
    from core.assistant_turn import _unsaid_amount

    guess = ToolCall(name="set_product_price", arguments={"name": "Peach jam", "price": 5.99})
    assert _unsaid_amount(guess, "Set the price on the peach jam.", _chat()) == "What price should I use?"
    told = ToolCall(name="set_product_price", arguments={"name": "Peach jam", "price": 7})
    assert _unsaid_amount(told, "Set the peach jam to $7.", _chat()) is None
    assert _unsaid_amount(told, "Make it that.", _chat("The peach jam should be 7 dollars.")) is None
    look = ToolCall(name="get_product", arguments={"name": "Peach jam", "price": 5.99})
    assert _unsaid_amount(look, "What's the peach jam's price?", _chat()) is None  # a lookup writes nothing


def _records(assets=(), products=()):
    """A life with these tracked items ((name, category)) and products (names)."""
    return SimpleNamespace(
        maintenance=SimpleNamespace(all_assets=lambda: [SimpleNamespace(name=n, category=c) for n, c in assets]),
        products=SimpleNamespace(all_products=lambda: [SimpleNamespace(name=n) for n in products]))


def test_the_thing_two_of_his_records_fit_is_asked_about_before_anything_runs():
    from core.which_one import which_record

    life = _records(assets=[("Kubota tractor", "Power Equipment"), ("Honda Civic", "Vehicle"),
                            ("Toyota Tacoma", "Vehicle")], products=["Blackberry honey", "Clover honey", "Goat soap"])
    fresh = SimpleNamespace(messages=[])
    assert which_record(life, fresh, "Log a tire rotation for the car.") == "Which car: Honda Civic or Toyota Tacoma?"
    assert which_record(life, fresh, "Sell two jars of the honey.") == "Which honey: Blackberry honey or Clover honey?"
    assert which_record(life, fresh, "Sell two jars of the clover honey.") is None  # one named outright
    assert which_record(life, fresh, "Add an oil change for the tractor.") is None  # only one fits
    assert which_record(life, _chat("The Tacoma's tires are bald."), "Log a tire rotation for the car.") is None
    assert which_record(life, fresh, "What's the honey selling for?") is None  # a question, not a request
