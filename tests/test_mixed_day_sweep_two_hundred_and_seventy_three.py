"""Mixed day sweep two hundred and seventy-three (2026-12-21), health: "when did I last take ibuprofen?" got an upkeep
answer, "how much ibuprofen have I taken today?" and "I'm out of ibuprofen" went to the model, and the next
appointment was said "on 2027-01-05 at 10:00". Now the doses are read from his log, a medication run out goes on the
grocery list, and the next appointment's day and time are in words. ("I have a doctor appointment on January 5" stays
her reply and then the offer to put it on the calendar, core/plan_mentions.)
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_seventy_three.py
"""
from datetime import date, datetime

from tests import live_model_check
from core import vitals_said
from core.health_manager import HealthStore


def test_a_medication_s_doses_are_read_from_his_log_in_words(tmp_path):
    context = live_model_check._build_context()
    context.health = HealthStore(context, data_dir=tmp_path)
    med = context.health.add_med("Quillbalm", "1 drop")
    today = date.today()
    said = vitals_said._doses_said(context, "when did I last take quillbalm?", today)
    assert said.startswith("No dose of Quillbalm logged yet.")
    context.health.take(med["id"], datetime.combine(today, datetime.min.time()).replace(hour=14, minute=5))
    assert vitals_said._doses_said(context, "when did I last take quillbalm", today) == "Your last Quillbalm: today at 2:05 PM."
    assert vitals_said._doses_said(context, "how much quillbalm have I taken today", today) == \
        "Quillbalm: 1 dose logged today, the last at 2:05 PM."
    assert vitals_said._doses_said(context, "when did I last take a break", today) is None


def test_running_out_of_a_medication_puts_it_on_the_grocery_list(tmp_path):
    context = live_model_check._build_context()
    context.health = HealthStore(context, data_dir=tmp_path)
    context.health.add_med("Quilldrops")
    said = vitals_said._doses_said(context, "I'm out of quilldrops", date.today())
    assert said is not None and "Quilldrops" in said
    assert any(g.name == "Quilldrops" for g in context.kitchen.all_grocery_items())
