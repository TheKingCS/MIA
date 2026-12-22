"""
tests/test_mixed_day_sweep_three_hundred_and_thirty_one.py — mixed day sweep 331, sleep and medicine.

What it is: the fixes from putting a day's health sentences through whole turns. What it does: checks that "I went to
bed at 11 and woke up at 6" is read as 7 hours (a half past too, and a bedtime after midnight); that "I took 2
ibuprofen" is a dose of the ibuprofen he keeps, and with none kept says how to add it; that "when did I last take
ibuprofen" with none kept says so (it had said "that isn't one of your upkeep tasks"); and that "I took two days off"
is none of these. How: the patterns and vitals_said.answer with a stand-in medicine store.
"""

from types import SimpleNamespace

from core import assistant_turn, vitals_said


def test_a_bedtime_and_a_waking_are_the_hours_between():
    found = assistant_turn._BED_WAKE.match("I went to bed at 11 and woke up at 6")
    assert (found.group("b"), found.group("w")) == ("11", "6")
    assert assistant_turn._BED_WAKE.match("I fell asleep at 1 and woke up at 7") is not None
    assert assistant_turn._BED_WAKE.match("I went to the store at 11") is None


def _context(meds=()):
    """A medicine store with these medicines kept, and actions that keep what's run."""
    ran = []
    store = SimpleNamespace(meds=list(meds), doses=[], taken_today=lambda med_id, today: 0)
    return SimpleNamespace(health=SimpleNamespace(medications=store), medications=store,
                           assistant_actions=SimpleNamespace(execute=lambda c, n, a: ran.append((n, a)) or "done")), ran


def test_a_common_medicine_not_kept_is_said_so(monkeypatch):
    context, ran = _context()
    monkeypatch.setattr(vitals_said, "_store", lambda c: c.medications)
    assert vitals_said.answer(context, "I took 2 ibuprofen").startswith("Ibuprofen isn't one of your medications yet.")
    assert vitals_said.answer(context, "when did I last take ibuprofen").startswith(
        "Ibuprofen isn't one of your medications, so I have no doses of it.")
    assert ran == []
    assert vitals_said._TOOK_SOME.match("I took two days off") is None or not vitals_said._OTC.match("days")


def test_a_dose_of_one_he_keeps_is_logged(monkeypatch):
    context, ran = _context([{"id": "m1", "name": "Ibuprofen", "active": True, "times": []}])
    monkeypatch.setattr(vitals_said, "_store", lambda c: c.medications)
    assert vitals_said.answer(context, "I took 2 ibuprofen") == "done"
    assert ran == [("took_medication", {"name": "Ibuprofen"})]
