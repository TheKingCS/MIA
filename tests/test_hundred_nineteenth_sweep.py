"""
tests.test_hundred_nineteenth_sweep
=====================================

His own records asked plainly, through a whole turn (a sweep, 2026-12-03): "how much is my electric bill usually?",
"how many chickens do I have?", "what's on my calendar tomorrow?" and "how many cords will I need this winter?" went
to the model. Now core/utility_bills.usual says his bill's average and range, `_everyday_reply` counts his flock, the
calendar route reads a day (core/calendar_move.listing) and the firewood check takes the winter's need; "a electric
bill" is "an electric bill", in his currency.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, utility_bills


def _routes(said):
    """The routes whose words match, in order."""
    return [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]


def _bills(*months):
    """A budget whose electric expenses are these (month, amount)."""
    expenses = [E(description="Electric Co-op", payee="", category="Utilities", notes="", date=f"{m}-05", amount=a)
                for m, a in months]
    return E(budget=E(all_expenses=lambda: expenses))


def test_what_his_bill_usually_runs():
    """The average over his months, lowest and highest; one month said as the only one; none, the ask."""
    context = _bills(("2026-09", 120), ("2026-10", 150), ("2026-11", 180))
    assert utility_bills._tool(context, {"question": "how much is my electric bill usually?"}) == (
        "Your electric bill averages $150.00 over your last 3 months, from $120.00 (September 2026) to $180.00 "
        "(November 2026).")
    assert utility_bills.usual(_bills(("2026-11", 180)), "electric").startswith(
        "Your electric bill was $180.00 for November 2026, the only month I have")
    assert utility_bills.usual(_bills(), "propane").startswith("I don't see a propane bill")
    assert utility_bills.say(_bills(), "electric").startswith("I don't see an electric bill")
    for said in ("how much is my electric bill usually?", "what's my average electric bill?",
                 "what does my power bill usually run?"):
        assert "why_bill_high" in _routes(said), said


def test_his_flocks_head_count():
    """Hens and roosters from his Chickens records; roosters asked, theirs first; no flock, the model's."""
    context = E(flock=E(flocks=[E(name="Layers", hens=12, roosters=1, breed="Buff Orpington")]),
                assistant_actions=E(_actions={}))
    assert assistant_turn._everyday_reply(context, "how many chickens do I have?") == (
        "12 hens and 1 rooster, from your Chickens records: Layers: 12 hens, 1 rooster (Buff Orpington). Meat birds "
        "in a batch are counted on their own.")
    assert assistant_turn._everyday_reply(context, "how many roosters do we have?").startswith(
        "1 rooster (and 12 hens)")
    assert assistant_turn._everyday_reply(E(flock=E(flocks=[]), assistant_actions=E(_actions={})),
                                          "how many chickens do I have?") is None


def test_a_days_calendar_and_the_winters_wood():
    """A day's calendar and the winter's cords reach their routes; "what do I have to do today?" stays the plan's."""
    for said in ("what's on my calendar tomorrow?", "do I have anything tomorrow?", "what do I have saturday?"):
        assert "list_calendar_events" in _routes(said), said
    assert "list_calendar_events" not in _routes("what do I have to do today?")
    assert "list_calendar_events" not in _routes("what do I have in the freezer?")
    for said in ("how many cords will I need this winter?", "how much firewood do we need for the winter?"):
        assert "firewood_check" in _routes(said), said
