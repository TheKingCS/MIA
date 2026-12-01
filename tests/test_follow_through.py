"""
tests.test_follow_through
===========================

A short follow-up to a code answer, made whole (core/follow_through.py, the live sweep 2026-11-26): a period for a
period, a thing for a thing, answered by the same code; "my card" is his one credit card. A count, people or how
often for its own (the fifteenth sweep).
"""

from types import SimpleNamespace

from core import assistant_turn, follow_through


def test_the_follow_up_is_joined_to_his_last_question():
    assert follow_through.follow_on("What about this month?") == "this month"
    assert follow_through.follow_on("And the card?") == "the card"
    assert follow_through.follow_on("thanks, that's helpful") is None
    assert follow_through.merged("How much did I spend last month?", "this month") == "How much did I spend this month?"
    assert follow_through.merged("How much is my truck loan?", "the card") == "How much is my card?"
    assert follow_through.merged("How many cutting boards do I have?", "the bowls") == "How many bowls do I have?"
    assert follow_through.merged("What's the weather tomorrow?", "the garden") is None
    assert follow_through.merged("cancel the dentist reminder", "today") is None, "never a command re-run"
    assert follow_through.merged("How much is my truck loan?", "the mortgage") == "How much do I owe on my mortgage?"
    assert follow_through.merged("How much feed do I have left?", "water") == "How much water do I have left?"
    assert follow_through.merged("How many days until Christmas?", "until New Year's") == \
        "How many days until New Year's?"
    assert follow_through.merged("What's the square footage of a 12 by 16 shed?", "a 10 by 12") == \
        "What's the square footage of a 10 by 12 shed?"


def test_thinking_of_building_offers_what_she_can_work_out():
    said = assistant_turn._own_tool_reply(SimpleNamespace(), "I'm thinking about building a chicken coop")
    assert said.startswith("Good project. I can work out the materials and cuts for a chicken coop")
    assert 'Say "materials for a 4 by 8 chicken coop" and I\'ll do it' in said
    assert assistant_turn._own_tool_reply(SimpleNamespace(), "I'm thinking about building a business") is None
    for words in ("I'm thinking about building a pitch deck", "I'm going to build a wall between us",
                  "we're planning to build a shelter for the homeless", "I'm going to build a 10 by 12 shed"):
        assert assistant_turn._own_tool_reply(SimpleNamespace(), words) is None, words
    stairs = assistant_turn._own_tool_reply(SimpleNamespace(), "I'm planning to build stairs this spring")
    assert "a set of stairs's" not in stairs and "set of stairs" in stairs


def test_the_size_swap_takes_the_things_size_and_until_only_for_days():
    assert follow_through.merged("How many 2 by 4 studs do I need for a 10 by 12 shed?", "a 12 by 16") == \
        "How many 2 by 4 studs do I need for a 12 by 16 shed?"
    assert follow_through.merged("How much is my truck loan?", "before interest") is None
    assert follow_through.merged("Did I pay the electric bill?", "before that") is None
    assert follow_through.merged("How many days to Christmas?", "New Year's") == "How many days to New Year's?"


def test_and_the_card_after_the_truck_loan_reads_his_card():
    card = SimpleNamespace(name="Chase Freedom", balance=4200.0, interest_rate=24.99, minimum_payment=95.0,
                           debt_type="Credit Card")
    truck = SimpleNamespace(name="Truck Loan", balance=18250.0, interest_rate=6.9, minimum_payment=455.0,
                            debt_type="Auto Loan")
    context = SimpleNamespace(budget=SimpleNamespace(all_debts=lambda: [card, truck]))
    conversation = SimpleNamespace(messages=[SimpleNamespace(role="user", content="How much is my truck loan?"),
                                             SimpleNamespace(role="assistant", content="Truck Loan: ..."),
                                             SimpleNamespace(role="user", content="And the card?")])
    said = assistant_turn._follow_through_reply(context, conversation, "And the card?")
    assert said == "Chase Freedom: $4,200.00 left at 24.99%, $95.00 a month minimum."


def test_a_count_people_or_how_often_is_swapped_for_its_own():
    """The fifteenth live sweep (2026-12-01): "what about 4 goats?" after the hay for 2 goats had the model count six;
    "for 6 people", "twice a week" and "12 by 16" each take their own place, or are added when the question had none."""
    from core.follow_through import merged

    assert merged("how much hay do I need for 2 goats for the winter?", "4 goats") == \
        "how much hay do I need for 4 goats for the winter?"
    assert merged("how many rabbits for meat for a family of 4?", "twice a week") == \
        "how many rabbits for meat for a family of 4, twice a week?"
    assert merged("how much water should I store?", "for 4 people") == "how much water should I store for 4 people?"
    assert merged("how many rabbits for meat for a family of 4?", "for 6 people") == \
        "how many rabbits for meat for 6 people?"
    assert merged("how much would a 10 by 12 shed cost to build?", "12 by 16") == \
        "how much would a 12 by 16 shed cost to build?"


def test_a_size_is_never_a_count_and_people_only_where_a_household_sizes_it():
    """The review (2026-12-01): "2 sheds" never becomes a 12 by 2 shed; "for 4 people" is never tacked onto spending
    or the days of water on hand; "twice a week" never beside the question's own period."""
    from core.follow_through import merged

    assert merged("how much would it cost to build a 12 by 16 shed?", "2 sheds") is None
    assert merged("how much did I spend on groceries?", "for 4 people") is None
    assert merged("how many days of water do I have?", "6 people") is None
    assert merged("how many eggs did I get this week?", "twice a week") is None
    assert merged("how much hay for 4 goats for the winter?", "2 goats for the winter") is None
