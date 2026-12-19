"""A two-hundred-and-sixteenth mixed day (2026-12-19): the animals on an ordinary day.

What it is: sweep 216 found "I sold 3 dozen eggs for 15 dollars" going to the model ("$15" was read, "15 dollars"
wasn't), "one of my hens is limping" going to the model though "my hen is limping" had its answer, and "the hens
aren't laying" going to the model though "why aren't my hens laying" was answered.
What it does: checks a sale takes "15 dollars" and "20 bucks", "one of my hens" reaches the flock's answers, and
"the hens aren't laying" reaches why_hens_not_laying while laying somewhere else doesn't. How: `_SOLD_ONE`,
`_SOLD_EGGS_SOME` and the animal_facts and why_hens_not_laying routes in core/assistant_turn.
"""

from core import assistant_turn as turn


def _routes(words):
    """The own-tool routes whose patterns find these words."""
    return [n for n, p, _w in turn._OWN_TOOLS if p.search(words)]


def test_a_sale_said_in_dollars_is_read():
    found = turn._SOLD_ONE.match("I sold 3 dozen eggs for 15 dollars")
    assert found.group("n") == "dozen eggs" and found.group("a") == "15"
    assert turn._SOLD_EGGS_SOME.match("I sold eggs for 20 bucks").group("a") == "20"
    assert turn._SOLD_ONE.match("I sold a table for $80").group("a") == "80"


def test_one_of_my_hens_reaches_the_flocks_answers():
    assert "animal_facts" in _routes("one of my hens is limping")
    assert "animal_facts" in _routes("one of the chickens is sneezing")


def test_the_hens_not_laying_reaches_its_tool():
    for words in ("the hens aren't laying", "my chickens haven't been laying", "my hens stopped laying"):
        assert "why_hens_not_laying" in _routes(words), words
    assert "why_hens_not_laying" not in _routes("the hens aren't laying in the nest box")
