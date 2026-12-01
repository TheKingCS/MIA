"""
tests.test_unusual
====================

Noticing what's unusual (core/unusual.py, brainstorm 2.3): the hens' laying against their own normal, judged only
on days he logged before today (today's count is still coming in), said once a week through the gate with the
causes worth checking; a spending category already far past its usual whole month, said once a month; and a
monthly bill that hasn't come this month, a week past the latest day it usually does; and a mission he ticks by
hand untouched three weeks, with its next step.
"""

from datetime import date, datetime, timedelta
from types import SimpleNamespace

from core import unusual


def _log(per_day: dict, flock="f1", birds_on=None):
    out = [SimpleNamespace(flock_id=flock, kind="eggs", date=d.isoformat(), count=n) for d, n in per_day.items()]
    if birds_on:
        out.append(SimpleNamespace(flock_id=flock, kind="birds", date=birds_on.isoformat(), count=-1))
    return out


TODAY = date(2026, 11, 23)


def _days(values_oldest_first):
    """Egg counts by day, oldest first, ending yesterday (None: a day not logged)."""
    start = TODAY - timedelta(days=len(values_oldest_first))
    return {start + timedelta(days=i): v for i, v in enumerate(values_oldest_first) if v is not None}


def test_a_real_fall_in_laying_is_found():
    found = unusual.egg_drop(_log(_days([6] * 14 + [2, 3, 2])), "f1", TODAY)
    assert found == {"recent": 2.3, "usual": 6.0, "fall": 0.61, "birds_changed": False}


def test_an_ordinary_dip_is_not():
    assert unusual.egg_drop(_log(_days([6] * 14 + [5, 4, 5])), "f1", TODAY) is None


def test_days_he_did_not_log_are_not_days_of_zero_eggs():
    # he didn't log the last two days but today: read as zeros, that would be a fall of two thirds
    assert unusual.egg_drop(_log(_days([6] * 14 + [None, None, 6])), "f1", TODAY) is None


def test_too_little_history_or_an_old_log_says_nothing():
    assert unusual.egg_drop(_log(_days([6, 6, 6, 1, 1, 1])), "f1", TODAY) is None  # under five usual days
    stale = _days([6] * 14 + [1, 1, 1])
    old = {d - timedelta(days=10): n for d, n in stale.items()}
    assert unusual.egg_drop(_log(old), "f1", TODAY) is None  # the low days aren't recent


def test_a_bird_lost_lately_is_named_first():
    found = unusual.egg_drop(_log(_days([6] * 14 + [2, 2, 2]), birds_on=TODAY - timedelta(days=4)), "f1", TODAY)
    assert found["birds_changed"] is True
    said = unusual._egg_words("The girls", found)
    assert said.index("birds lost or added") < said.index("shorter days")


def test_it_is_said_once_a_week_through_the_gate():
    book = SimpleNamespace(flocks=[SimpleNamespace(flock_id="f1", name="The girls", hens=6, roosters=0)],
                           entries=_log(_days([6] * 14 + [2, 3, 2])))
    ctx = SimpleNamespace(flock=book)
    [said] = unusual.offer(ctx, datetime(2026, 11, 23, 8))
    assert said.topic == "unusual" and said.urgency == "ambient" and said.title == "The girls: fewer eggs"
    assert said.fingerprint == "eggs-f1-2026-W48"
    assert "6 eggs a day" not in said.message and "usual 6" in said.message


def test_a_flock_with_no_hens_or_no_flock_says_nothing():
    assert unusual.findings(SimpleNamespace(flock=None), TODAY) == []
    book = SimpleNamespace(flocks=[SimpleNamespace(flock_id="f1", name="Roos", hens=0, roosters=2)], entries=[])
    assert unusual.findings(SimpleNamespace(flock=book), TODAY) == []
    assert "Nothing in your records" in unusual.say(SimpleNamespace(flock=None))


def test_todays_unfinished_count_never_makes_a_drop():
    log = _days([6] * 17)
    log[TODAY] = 1  # a morning's first log
    assert unusual.egg_drop(_log(log), "f1", TODAY) is None


def test_spending_already_past_its_usual_month_is_found():
    past = [{"Feed": 120, "Fuel": 200}, {"Feed": 100, "Fuel": 220}, {"Feed": 110}]
    found = unusual.spending_over(past, {"Feed": 260, "Fuel": 230})
    assert found == [{"category": "Feed", "so_far": 260, "usual": 110.0}]


def test_spending_with_too_little_history_or_a_small_overrun_is_not():
    assert unusual.spending_over([{"Feed": 100}, {}], {"Feed": 500}) == []  # one month of history
    assert unusual.spending_over([{"Gum": 10}, {"Gum": 10}], {"Gum": 40}) == []  # under the money margin


def test_month_bounds_cross_the_year():
    assert unusual._month_bounds(date(2026, 1, 15), 1) == (date(2025, 12, 1), date(2025, 12, 31))
    assert unusual._month_bounds(date(2026, 3, 31), 1) == (date(2026, 2, 1), date(2026, 2, 28))


def test_a_spending_overrun_is_said_once_a_month():
    budget = SimpleNamespace(total_expenses_by_category=lambda start, end, entity_id=None:
                             {"Feed": 300} if start.startswith("2026-11") else {"Feed": 100})
    [found] = unusual.findings(SimpleNamespace(budget=budget, flock=None), TODAY)
    assert found["key"] == "spend-feed-2026-11"


def _paid(payee, day, amount=90.0, entity=""):
    """One household expense paid to a payee on a day."""
    return SimpleNamespace(payee=payee, description="", date=day, amount=amount, entity_id=entity)


def test_a_monthly_bill_that_hasnt_come_is_said_a_week_past_its_latest_day():
    paid = [_paid("Electric Co-op #4471", d) for d in ("2026-09-12", "2026-10-15", "2026-11-14")]
    paid += [_paid("Hardware store", d, 40.0) for d in ("2026-09-02", "2026-11-20")]  # not every month: no bill
    paid += [_paid("Internet", d, 60.0) for d in ("2026-09-03", "2026-10-03", "2026-11-03", "2026-12-02")]  # came
    assert unusual.missing_bills(paid, date(2026, 12, 21)) == []  # the 15th + 7: not yet
    found = unusual.missing_bills(paid, date(2026, 12, 22))
    assert found == [{"name": "Electric Co-op #4471", "usual_day": 15, "last_amount": 90.0}]
    assert unusual.missing_bills(paid + [_paid("electric co-op", "2026-12-20")], date(2026, 12, 22)) == []


def test_the_missing_bill_is_offered_once_a_month_and_a_businesss_bills_are_its_own():
    paid = [_paid("Electric Co-op", d) for d in ("2026-09-12", "2026-10-15", "2026-11-14")]
    paid += [_paid("Shop rent", d, 500.0, entity="llc1") for d in ("2026-09-01", "2026-10-01", "2026-11-01")]
    context = SimpleNamespace(budget=SimpleNamespace(all_expenses=lambda: paid))
    found = [f for f in unusual.findings(context, date(2026, 12, 23)) if f["kind"] == "bill"]
    assert [f["title"] for f in found] == ["Electric Co-op: no bill this month"]
    assert found[0]["text"].startswith("No Electric Co-op payment yet this month; it's usually in by the 15th")
    assert found[0]["key"] == "bill-electric co op-2026-12"
    assert unusual._nth(1) == "1st" and unusual._nth(12) == "12th" and unusual._nth(22) == "22nd"


def test_two_payments_one_day_never_stop_the_check_groceries_are_no_bill_and_a_late_bill_is_said_at_months_end():
    paid = [_paid("Electric Co-op", d) for d in ("2026-09-12", "2026-09-12", "2026-10-15", "2026-11-14")]
    assert unusual.missing_bills(paid, date(2026, 12, 22))[0]["name"] == "Electric Co-op"  # never a TypeError
    groceries = [SimpleNamespace(payee="", description="Groceries", category="Groceries", date=d, amount=80.0,
                                 entity_id="") for d in ("2026-09-03", "2026-10-02", "2026-11-04")]
    assert unusual.missing_bills(groceries, date(2026, 12, 20)) == []
    rent = [SimpleNamespace(payee="", description="Rent", category="Mortgage/Rent", date=d, amount=900.0,
                            entity_id="") for d in ("2026-09-27", "2026-10-28", "2026-11-27")]
    assert unusual.missing_bills(rent, date(2026, 12, 30)) == []
    assert unusual.missing_bills(rent, date(2026, 12, 31))[0]["usual_day"] == 28  # the month's last day


def test_a_mission_he_ticks_by_hand_untouched_three_weeks_is_said_once_a_fortnight():
    tally = SimpleNamespace(metric_type="tally", description="Order the parts")
    stuck = SimpleNamespace(mission_id="m1", name="Build: Bed waterer", status="active", recurring_kind=None,
                            objectives=[tally, SimpleNamespace(metric_type="tally", description="Wire it")],
                            updated_at="2026-11-01T09:00:00", created_at="")
    counted = SimpleNamespace(mission_id="m2", name="Eggs", status="active", recurring_kind=None,
                              objectives=[SimpleNamespace(metric_type="records", description="100 eggs")],
                              updated_at="2026-10-01T09:00:00", created_at="")
    daily = SimpleNamespace(mission_id="m3", name="Water", status="active", recurring_kind="daily",
                            objectives=[tally], updated_at="2026-10-01T09:00:00", created_at="")
    missions = SimpleNamespace(all_missions=lambda: [stuck, counted, daily],
                               is_objective_complete=lambda mid, i: mid == "m1" and i == 0)
    assert unusual.stalled_missions(missions, date(2026, 11, 21)) == []  # 20 days
    [found] = unusual.stalled_missions(missions, date(2026, 11, 22))
    assert found["next"] == "Wire it" and found["days"] == 21
    [said] = [f for f in unusual.findings(SimpleNamespace(missions=missions), date(2026, 11, 22)) if f["kind"] == "mission"]
    assert said["text"].startswith('"Build: Bed waterer" hasn\'t moved in 3 weeks. The next step is: Wire it.')
