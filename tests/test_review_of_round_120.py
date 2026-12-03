"""
tests.test_review_of_round_120
================================

A fresh review of commit ae5682d1 (2026-12-03) found: "mineral wool batts" given fiberglass's R, EPS and polyiso
"foam board" given XPS's, "blown-in fiberglass" given batts', and spray foam of no kind said with no answer; the
cure's narrowed plain-salt branch dropping "a 5 lb ham", "a whole ham", "bacon and ham" and "the brine for corned
beef"; a frost date saved "April 20th" or years ahead never counted right; and "how many days left until my last
frost?" and "how many days until frost?" missing the route. Each fixed here.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, garden_facts, house_sums


def _routes(said):
    """The routes whose words match, in order."""
    return [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]


def test_each_insulation_its_own_r():
    """The most exact material first."""
    for said, start in (("6 inches of mineral wool batts", "6 inches of mineral wool is about R-18 to R-24"),
                        ("2 inches of polyiso foam board", "2 inches of polyiso board is about R-11 to R-13"),
                        ("2 inches of eps foam board", "2 inches of EPS foam board is about R-7 to R-8"),
                        ("10 inches of blown-in fiberglass", "10 inches of blown fiberglass is about R-22 to R-29"),
                        ("2 inches of foam board", "2 inches of XPS foam board is about R-10"),
                        ("3 inches of spray foam", "3 inches of spray foam (open-cell")):
        assert house_sums.house_rule(f"what's the r value of {said}?").startswith(start), said


def test_the_cures_salt_for_a_cured_meat_said_more_ways():
    """Its size, its kind, two of them or its brine; a dish still isn't."""
    for said in ("how much salt for a 5 lb ham?", "how much salt for a 5 pound pork belly?",
                 "how much salt for a whole ham?", "how much salt for bacon and ham?",
                 "how much salt for the brine for corned beef?"):
        assert "meat_cure" in _routes(said), said
    for said in ("how much salt for ham and bean soup?", "how much salt for a ham sandwich?",
                 "how much salt for corned beef hash?"):
        assert "meat_cure" not in _routes(said), said


def _context(**dates):
    """His frost dates as saved."""
    settings = {f"garden.{k}": v for k, v in dates.items()}
    return E(config=E(get=lambda key, default=None: settings.get(key, default)))


def test_frost_dates_in_other_forms():
    """"April 20th" reads; a date saved years ahead is the coming one."""
    assert garden_facts._frost_in(_context(last_frost="April 20th"), "last", "April 20th", date(2026, 12, 3)).startswith(
        "Your last frost is about April 20, 2027: 138 days from today")
    assert garden_facts._frost_in(_context(last_frost="2028-02-29"), "last", "2028-02-29", date(2026, 12, 3)).startswith(
        "Your last frost is about February 28, 2027: 87 days from today")


def test_frost_asked_more_ways():
    """"days left until" and a bare "frost" reach the route; a bare frost is the sooner of his two."""
    for said in ("how many days left until my last frost?", "how many days until frost?"):
        assert "garden_numbers" in _routes(said), said
    said = garden_facts.garden_numbers(_context(last_frost="April 20", first_frost="October 15"),
                                       "how many days until frost?")
    assert said.startswith("Your ") and " frost is about " in said
