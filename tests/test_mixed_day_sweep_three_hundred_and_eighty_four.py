"""
tests/test_mixed_day_sweep_three_hundred_and_eighty_four.py — mixed day sweep 384, kidding season.

What it is: the fixes from putting the goats' kidding season through whole turns. What it does: checks that a kidding
kit, labor, when to help, a doe that won't let her kid nurse, disbudding and drying off reach core/animal_facts answers
no route reached, that a pregnant doe's feed (it got her gestation), colostrum and a swollen udder reach new STOCK_THREE
rows, and that "the kid isn't nursing" without a goat named stays the model's, since it may be a child. How: the route
list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_kidding_season_reaches_its_rows():
    for said, start in (("what do I need in a kidding kit", "Getting ready for kidding"),
                        ("how do I tell if my goat is in labor", "A goat, ewe or cow giving birth"),
                        ("when should I help a goat kidding", "A goat, ewe or cow giving birth"),
                        ("the doe won't let the kid nurse", "A doe or ewe that won't let her baby nurse"),
                        ("when do I disbud goat kids", "Disbudding goat kids"),
                        ("how do I dry off a milk goat", "Drying off"),
                        ("what should I feed a pregnant goat", "Feeding a pregnant doe or ewe"),
                        ("how much colostrum does a kid need", "Colostrum:"),
                        ("my goat has a swollen udder", "A swollen udder")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_a_kid_without_a_goat_named_stays_the_models():
    for said in ("the kid isn't nursing", "how do I keep newborn kids warm"):
        assert "animal_facts" not in _routes(said), said
