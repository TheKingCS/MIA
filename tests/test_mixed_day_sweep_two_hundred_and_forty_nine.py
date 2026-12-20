"""Mixed day sweep two hundred and forty-nine (2026-12-20), health: "did I take my meds today" with none listed said
"None of your medications or supplements is called meds"; "add ibuprofen 400mg as needed" and "what was my blood
pressure last time" went to the model. "My meds" with none listed says there are none yet, a medication can be kept
as needed (no reminder times), and the last blood pressure readings are read back from his records.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_forty_nine.py
"""
from types import SimpleNamespace

from core import vitals_said
from core.health_manager import HealthStore


def _context(tmp_path):
    """A context with only a throwaway health store."""
    return SimpleNamespace(health=HealthStore(data_dir=tmp_path))


def test_my_meds_with_none_listed_says_there_are_none_yet(tmp_path):
    said = vitals_said.answer(_context(tmp_path), "did I take my meds today?")
    assert said.startswith("You don't have any medications or supplements listed yet")
    said = vitals_said.answer(_context(tmp_path), "I took my meds")
    assert said.startswith("You don't have any medications or supplements listed yet")


def test_a_medication_taken_as_needed_is_read_with_its_dose():
    found = vitals_said._ADD_AS_NEEDED.match("add ibuprofen 400mg as needed")
    assert found.group("what") == "ibuprofen" and found.group("dose") == "400mg"
    assert vitals_said._ADD_AS_NEEDED.match("add my allergy pill, as needed").group("what") == "allergy pill"


def test_the_last_blood_pressure_readings_are_read_back(tmp_path):
    context = _context(tmp_path)
    assert vitals_said._BP_ASK.match("what was my blood pressure last time?")
    assert vitals_said._BP_ASK.match("what's my blood pressure been lately")
    assert vitals_said._bp_last(context).startswith("No blood pressure readings logged yet.")
    context.health.add_record("Test result", "Blood pressure", "2026-12-01", "131/85 mmHg")
    context.health.add_record("Test result", "Blood pressure", "2026-12-15", "124/80 mmHg")
    assert vitals_said._bp_last(context) == ("Your last blood pressure: 124/80 mmHg on December 15. Before that: "
                                            "131/85 mmHg on December 1.")
