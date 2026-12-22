"""
tests/test_mixed_day_sweep_three_hundred_and_twenty_one.py — mixed day sweep 321, house repairs.

What it is: the fixes from putting a house's everyday repair sentences through whole turns. What it does: checks
that "remind me to test the smoke detectors every 6 months" (a house job, every so many weeks, months or years) is
read as upkeep on his home, never a calendar reminder that can't repeat that way, while "remind me to call grandma
every 2 weeks" stays the calendar's; and that "when was the septic last pumped" is read as "when did I last pump the
septic", while "when was the last time it rained" is left alone. How: assistant_turn.reshaped.
"""

from core.assistant_turn import reshaped


def test_a_house_job_every_few_months_is_upkeep():
    assert reshaped("remind me to test the smoke detectors every 6 months") == \
        "add a reminder to test the smoke detectors every 6 months"
    assert reshaped("remind me to change the furnace filter every three months") == \
        "add a reminder to change the furnace filter every three months"
    assert reshaped("remind me to call grandma every 2 weeks") == "remind me to call grandma every 2 weeks"


def test_when_was_it_last_done_is_asked_as_his_doing_it():
    assert reshaped("when was the septic last pumped") == "when did I last pump the septic"
    assert reshaped("when were the gutters last cleaned") == "when did I last clean the gutters"
    for said in ("when was the last time it rained", "when was the oil last changed on the truck",
                 "when was the party last planned"):
        assert reshaped(said) == said
