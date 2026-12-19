"""A two-hundred-and-eighth mixed day (2026-12-19): medications and the doctor.

What it is: sweep 208 found "when is my next checkup" answered with the PC's check-up ("Is the PC ready for MIA?"),
and "add my blood pressure pill, taken at 8 am" going to the model, though her own reply tells him to say exactly
that.
What it does: checks a checkup said without the PC or MIA is never the PC's, and that a medication said with one or
two times is added with them (a vitamin as a supplement). How: core/diagnostics.reply, and core/vitals_said.answer on
a context whose tools only record.
"""

from types import SimpleNamespace

from core import diagnostics, vitals_said


def test_his_checkup_is_never_the_pc_s():
    assert diagnostics.reply(None, "when is my next checkup") is None
    assert diagnostics.reply(None, "I need to schedule a check-up") is None


def test_a_medication_said_with_its_times_is_added(monkeypatch):
    ran = []
    monkeypatch.setattr(vitals_said, "_store", lambda c: object())
    context = SimpleNamespace(assistant_actions=SimpleNamespace(execute=lambda c, n, a: ran.append((n, a)) or "ok"))
    assert vitals_said.answer(context, "add my blood pressure pill, taken at 8 am") == "ok"
    assert ran[-1] == ("add_medication", {"name": "blood pressure pill", "times": "08:00", "kind": "Medication"})
    vitals_said.answer(context, "add my vitamin D, taken at 8 am and 8:30 pm")
    assert ran[-1][1] == {"name": "vitamin D", "times": "08:00, 20:30", "kind": "Supplement"}


def test_a_time_of_day_is_read():
    assert vitals_said._clock("8 am") == "08:00" and vitals_said._clock("12 am") == "00:00"
    assert vitals_said._clock("7:15 p.m.") == "19:15" and vitals_said._clock("morning") is None
