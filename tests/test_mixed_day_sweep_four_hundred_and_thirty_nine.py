"""
tests/test_mixed_day_sweep_four_hundred_and_thirty_nine.py — mixed day sweep 439, kidding.

What it is: the fixes from putting kidding season through whole turns. What it does: checks that a goat about to kid
reaches core/animal_facts' birth signs (widened), and that a CDT shot before kidding (it got the birth signs), dipping
the navel and keeping newborn goat kids warm reach new LAMBING rows, each of which went to the model; "newborn kids"
alone, which may be children, stays off the route. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_kidding_reaches_its_rows():
    for said, start in (("how do I tell when my goat is about to kid", "A goat, ewe or cow giving birth"),
                        ("should I give my goat a CDT shot before kidding", "A CDT booster before kidding"),
                        ("how do I dip the navel", "Dipping a newborn's navel"),
                        ("how do I keep newborn goat kids warm", "Keeping newborn kids or lambs warm")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_newborn_kids_alone_may_be_children():
    assert "animal_facts" not in _routes("how do I keep newborn kids warm")
    assert not animal_facts.say(None, "how do I keep newborn kids warm").startswith("Keeping newborn kids")
