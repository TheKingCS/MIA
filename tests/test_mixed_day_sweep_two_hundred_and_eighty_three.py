"""Mixed day sweep two hundred and eighty-three (2026-12-21), health: "log my blood pressure 128 over 82" and "what's
my average sleep this week?" went to the model, and two blood pressure readings on the same day said the earlier one
as the last. Now a reading said with "log" or "record" is kept, the average sleep asked is the week's sleep, and the
reading kept later comes first.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_eighty_three.py
"""
from types import SimpleNamespace

from core import assistant_turn, vitals_said


def test_a_reading_said_with_log_is_kept():
    for said in ("log my blood pressure 128 over 82", "record a bp reading of 135/88", "my blood pressure is 120 over 80"):
        assert vitals_said._READING.match(said), said
    assert not vitals_said._READING.match("log my workout")


def test_the_later_reading_on_a_day_is_the_last(monkeypatch):
    records = [{"name": "Blood pressure", "value": "128/82 mmHg", "when": "2026-12-21"},
               {"name": "Blood pressure", "value": "135/88 mmHg", "when": "2026-12-21"},
               {"name": "Blood pressure", "value": "122/79 mmHg", "when": "2026-12-19"}]
    monkeypatch.setattr(vitals_said, "_store", lambda context: SimpleNamespace(records=records))
    said = vitals_said._bp_last(None)
    assert said.startswith("Your last blood pressure: 135/88 mmHg on December 21.")
    assert said.endswith("Before that: 128/82 mmHg on December 21; 122/79 mmHg on December 19.")


def test_the_average_sleep_is_the_week_s_sleep():
    assert assistant_turn._SLEEP_ASK.match("what's my average sleep this week")
    assert assistant_turn._SLEEP_ASK.match("what is my avg hours of sleep lately")
