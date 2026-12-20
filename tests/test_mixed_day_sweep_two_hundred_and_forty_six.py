"""Mixed day sweep two hundred and forty-six (2026-12-20), the garden: "how many days until my tomatoes are ready"
was read as a calendar countdown and answered "I don't see your tomatoes are ready on your calendar"; "what needs
doing in the garden" and "what's growing in the tomato bed" went to the model. A crop's readiness is never a
calendar countdown, the garden's jobs are read from his beds' and plants' upkeep, and what's growing in a named bed
reaches the growing answer. Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_forty_six.py
"""
from tests import live_model_check
from core import assistant_turn, harvest_log


def _routes(said):
    """The names of the code routes whose pattern reads `said`."""
    return [name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(said)]


def test_a_crops_readiness_is_never_a_calendar_countdown():
    assert "list_calendar_events" not in _routes("how many days until my tomatoes are ready")
    assert "list_calendar_events" not in _routes("how many days till our peppers are ripe?")
    assert "list_calendar_events" in _routes("how many days until my dentist appointment")


def test_the_gardens_jobs_are_read_from_his_beds_and_plants():
    context = live_model_check._build_context()
    bed = context.maintenance.add_asset("Quillbean Bed", category="Garden/Plant")
    context.maintenance.add_task(bed.asset_id, "Quillweed", interval_days=7)
    truck = context.maintenance.add_asset("Quillflatbed", category="Vehicle")
    context.maintenance.add_task(truck.asset_id, "Quillgrease", interval_days=30)
    assert assistant_turn._GARDEN_DUE.match("what needs doing in the garden?")
    assert assistant_turn._GARDEN_DUE.match("what's due in the garden this week")
    said = assistant_turn._garden_due(context)
    assert "Quillweed (Quillbean Bed)" in said and "Quillgrease" not in said


def test_whats_growing_in_a_named_bed_reaches_the_growing_answer():
    assert harvest_log.GROWING_ASK.match("what's growing in the tomato bed?")
    assert harvest_log.GROWING_ASK.match("what's planted in the pepper patch")
    assert not harvest_log.GROWING_ASK.match("what's growing in the stock market")
