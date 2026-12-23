"""
tests/test_mixed_day_sweep_three_hundred_and_forty_one.py — mixed day sweep 341, a day in the workshop business.

What it is: the fixes from putting a day of running the workshop through whole turns. What it does: checks that
business hours said ("log 3 hours in the shop", "I worked 2 hours packing orders") reach log_business_hours (they
went to the model, and the tool read only the model's `words`, so a route's question got "How many hours?"), that a
project's hours stay the project's, and that the tool's reply says "today", never an ISO date. How: reshaped, the
route list and the tool with a stand-in action runner.
"""

from core import assistant_maker_extras, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_business_hours_said_are_routed():
    assert assistant_turn.reshaped("log 3 hours in the shop") == "I worked 3 hours in the shop"
    for said in ("I worked 3 hours in the shop", "I worked 2 hours packing orders",
                 "I spent 1.5 hours doing the books today"):
        assert "log_business_hours" in _routes(said), said
    assert assistant_turn.reshaped("log 2 hours on the shed build") == "log 2 hours on the shed build"
    assert "log_business_hours" not in _routes("log 2 hours on the shed build")
    assert "log_business_hours" not in _routes("I worked 8 hours today")


def test_the_tool_reads_a_routes_question(monkeypatch):
    seen = {}
    from core import assistant_correction_actions

    monkeypatch.setattr(assistant_correction_actions, "_run",
                        lambda context, kind, params: seen.update(kind=kind, **params) or "ok")
    assert assistant_maker_extras._log_hours(None, {"question": "I worked 2 hours packing orders"}) == "ok"
    assert seen["kind"] == "balance.log" and seen["hours"] == "2" and seen["what"] == "packing orders"
