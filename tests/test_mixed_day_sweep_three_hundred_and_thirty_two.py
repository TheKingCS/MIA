"""
tests/test_mixed_day_sweep_three_hundred_and_thirty_two.py — mixed day sweep 332, the weather and the cold.

What it is: the fix from putting a cold week's sentences through whole turns. What it does: checks that "it's 15
degrees out" is what to do at that cold (pipes and the animals' water below 20 F), "it's 28 degrees outside" the
freezing steps, a minus temperature read as below zero, and that "it's 45 degrees", "it's 2 o'clock" and any degrees
said where they're Celsius are left alone. How: core/winter_house.cold_now.
"""

from core import winter_house


def test_the_cold_said_is_what_to_do_at_it():
    assert winter_house.cold_now("it's 15 degrees out").startswith("At 15 F, pipes in unheated places can freeze")
    assert winter_house.cold_now("it's 28 degrees outside").startswith("At 28 F it's freezing")
    assert winter_house.cold_now("it's minus 5 out there").startswith("At -5 F")
    for said in ("it's 45 degrees", "it's 2 o'clock", "its 15 minutes late"):
        assert winter_house.cold_now(said) is None, said
    assert winter_house.cold_now("it's 15 degrees out", country="GB") is None
