"""A hundred-and-eighty-seventh mixed day (2026-12-18): the car and truck.

What it is: of thirty car and truck sentences, eleven went to the model. Among them were "remind me to renew the
truck registration next month" (no reminder pattern read a stretch from today), "how many miles is it to the next
oil change" (his own upkeep had the answer), "how do I put chains on my tires" (the row was there, but only for
"put on chains") and "how much antifreeze do I need" (no row). What it does: checks the stretch reminders
(`_REMIND_LATER`, `_later_day`: next week is next Monday, next month its 1st, "in 3 days", "in two weeks", "in a
month" the same day), the next service by miles (`_DUE_ANY`'s third way), and the chains and antifreeze answers
(core/truck_facts' `TRUCK_HOW`), a truck's tire pressure and a coolant leak's smell (rows there, never routed), and
their route. How: through the turn's own replies on the probe's seeded context (tests/live_model_check), and
`_later_day` on fixed days.
"""

from datetime import date

import pytest

from core import assistant_turn as turn


@pytest.fixture()
def context():
    """The whole app's context with its sample records (a truck among his assets)."""
    from tests import live_model_check

    ctx = live_model_check._build_context()
    live_model_check._seed_fixtures(ctx)
    return ctx


def _later(said, today):
    """The day `_later_day` gives for a reminder said `said` on `today`."""
    return turn._later_day(turn._REMIND_LATER.match(said), today)


def test_a_stretch_from_today_gives_the_right_day():
    thursday = date(2026, 12, 17)
    assert _later("remind me to order seeds next week", thursday) == date(2026, 12, 21)
    assert _later("remind me to renew the registration next month", thursday) == date(2027, 1, 1)
    assert _later("remind me to file taxes next year", thursday) == date(2027, 1, 1)
    assert _later("remind me to call the vet in 3 days", thursday) == date(2026, 12, 20)
    assert _later("remind me to check the bees in two weeks", thursday) == date(2026, 12, 31)
    assert _later("remind me to rotate the tires in a month", date(2027, 1, 31)) == date(2027, 2, 28)
    assert _later("remind me to test the water in 6 months", date(2026, 8, 15)) == date(2027, 2, 15)


def test_a_reminder_for_next_month_goes_on_his_calendar(context):
    reply = turn._reminder_reply(context, "remind me to renew the truck registration next month")
    assert reply.startswith("Added \"Renew the truck registration\" to your calendar for ")
    assert turn._reminder_reply(context, "remind me to pay rent before next month") is None


def test_the_next_oil_change_by_miles_is_his_own_upkeep(context):
    reply = turn._upkeep_reply(context, "how many miles is it to the next oil change")
    assert reply and "Oil Change" in reply


def test_tire_chains_and_antifreeze_are_answered_in_code(context):
    chains = turn._own_tool_reply(context, "how do I put chains on my tires")
    assert chains.startswith("Putting on tire chains")
    for said in ("how much antifreeze do I need", "how much coolant does my truck take"):
        assert turn._own_tool_reply(context, said).startswith("Antifreeze:")


def test_tire_pressure_and_a_coolant_leaks_smell_reach_their_rows(context):
    assert turn._own_tool_reply(context, "what tire pressure should my truck be at").startswith("Tire pressure:")
    assert turn._own_tool_reply(context, "what does a coolant leak smell like").startswith("A radiator leaking")
