"""A two-hundred-and-eighty-ninth mixed day (2026-12-21): errands.

What it is: sweep 289 found "I spent 45 at the feed store" going to the model, where "$45 at the feed store" and "45
at Walmart" were already kept.
What it does: checks a bare amount at a kind of store is kept the same way, and a time ("at the end of the month") is
still never taken for a store. How: `_SPENT_AT_THE`.
"""

from core import assistant_turn


def test_a_bare_amount_at_a_kind_of_store_is_spending():
    found = assistant_turn._SPENT_AT_THE.match("I spent 45 at the feed store")
    assert found and found.group("b") == "45" and found.group("store") == "feed store"
    found = assistant_turn._SPENT_AT_THE.match("I spent 30 at the hardware store on hinges")
    assert found and found.group("b") == "30" and found.group("what") == "hinges"
    found = assistant_turn._SPENT_AT_THE.match("I spent $42 at the feed store")
    assert found and found.group("d") == "42"


def test_a_time_is_never_a_store():
    assert assistant_turn._SPENT_AT_THE.match("I spent 45 at the end of the month") is None
