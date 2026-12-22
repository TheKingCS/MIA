"""
tests/test_mixed_day_sweep_three_hundred_and_fifteen.py — mixed day sweep 315, the greenhouse.

What it is: the fix from putting everyday greenhouse sentences through whole turns. What it does: checks that "the
pH is 7.6" logs the reading for his one tank (a Greenhouse asset of his) through grow.reading, said with the page's
own line and range, that with two places he's sent to the page to pick, and that a sentence that isn't a reading is left alone.
How: _grow_reading_said on the grow lab's own test world, with the action center.
"""

from core import assistant_turn
from tests.test_grow_lab import lab  # noqa: F401  (the fixture)


def _tank(w, name):
    """A Greenhouse asset of his (Garden/Plant), as the Greenhouse page adds one; its id."""
    return w.maintenance.add_asset(name=name, category="Garden/Plant").asset_id


def test_a_reading_said_is_logged_for_his_one_tank(lab):  # noqa: F811
    _tank(lab, "Quilltank")
    assert assistant_turn._grow_reading_said(lab, "the pH is 7.6") == \
        "Logged: Quilltank: pH 7.6 (that's high: your range is 6.8 to 7.2)."
    assert assistant_turn._grow_reading_said(lab, "nitrates are 40") == "Logged: Quilltank: Nitrate 40 ppm."
    assert assistant_turn._grow_reading_said(lab, "the dog is 7") is None


def test_two_places_send_him_to_the_page(lab):  # noqa: F811
    _tank(lab, "Quilltank")
    _tank(lab, "Quillbed")
    said = assistant_turn._grow_reading_said(lab, "ammonia is 0.5 ppm")
    assert said.startswith("You have more than one tank or bed (Quillbed and Quilltank)")
