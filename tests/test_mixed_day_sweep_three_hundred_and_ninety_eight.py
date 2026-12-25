"""
tests/test_mixed_day_sweep_three_hundred_and_ninety_eight.py — mixed day sweep 398, butchering day.

What it is: the fixes from putting a hog's butchering day through whole turns. What it does: checks that a pig's
butcher age and weight reach core/animal_facts answers no route reached, and that hanging pork (which got "which
animal?"), the head and butchering in winter reach its new HOG_DAY rows, each of which went to the model. How: the
route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_butchering_day_reaches_its_rows():
    for said, start in (("when is a pig ready to butcher", "A pig takes about 6 months"),
                        ("how much does a pig weigh at butcher", "Pigs, grown"),
                        ("how long should pork hang", "Hanging pork"),
                        ("what do I do with the pig's head", "A pig's head"),
                        ("can I butcher a pig in the winter", "Butchering a hog in winter")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said
