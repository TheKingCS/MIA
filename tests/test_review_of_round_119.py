"""
tests.test_review_of_round_119
================================

A fresh review of commit ad5966bf (2026-12-03) found: a curing-salt recipe given for "how much salt for ham and bean
soup?" or "a ham sandwich" (the plain-salt branch took a cured meat anywhere in a dish), "how much wood do I need?"
after a shed's cost taken as firewood, and "1 week for 4 people" no longer swapped for "a month" (the exclusion for a
thing's size, "my 2 week vacation", caught a span before "for"). Each fixed here.
"""

from __future__ import annotations

from core import assistant_turn, follow_through


def _routes(said):
    """The routes whose words match, in order."""
    return [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]


def test_plain_salt_is_the_cures_only_for_a_cured_meat_itself():
    """A dish with ham or bacon in it is never a cure; the meat itself, or a cure word, is."""
    for said in ("how much salt do I need for ham sandwiches?", "how much salt for ham and bean soup?",
                 "how much salt for corned beef hash?", "how much salt for pastrami seasoning?",
                 "how much salt for a pound of bacon bits?"):
        assert "meat_cure" not in _routes(said), said
    for said in ("how much salt for bacon?", "how much salt for 10 lb of pork belly?", "how much salt to cure bacon?",
                 "how much pink salt for 10 lb of sausage?"):
        assert "meat_cure" in _routes(said), said


def test_wood_without_the_winter_is_never_firewood():
    """"how much wood do I need?" is a build's; firewood, cords or the winter said are the woodpile's."""
    assert "firewood_check" not in _routes("how much wood do I need?")
    for said in ("how much wood will I need this winter?", "how many cords will I need?",
                 "how much firewood do we need?"):
        assert "firewood_check" in _routes(said), said


def test_a_span_before_for_or_of_is_still_a_length():
    """"1 week for 4 people" swaps; "my 2 week vacation" and "a 6 month old pig" don't."""
    assert follow_through._span_swap("how much water should I store for 1 week for 4 people?", "a month") == (
        "how much water should I store for a month for 4 people?")
    assert follow_through._span_swap("how much feed for 1 year for 20 hens?", "6 months") == (
        "how much feed for 6 months for 20 hens?")
    assert follow_through._span_swap("how much food for 1 week of camping?", "2 weeks") == (
        "how much food for 2 weeks of camping?")
    assert follow_through._span_swap("how many days until my 2 week vacation?", "a month") is None
