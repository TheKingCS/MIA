"""
tests/test_mixed_day_sweep_three_hundred_and_thirty_six.py — mixed day sweep 336, morning chores with the hens.

What it is: the fixes from putting a winter morning with the chickens through whole turns. What it does: checks that
a sale or purchase said at a price each ("3 dozen eggs for 5 each", "2 bags of layer feed for 18 dollars each") is
read as its total (both went to the model); that "why are my hens laying less" and "should I give the chickens a
heat lamp" are routed (both went to the model; "how many eggs this week?" stays the question plan's, sweep 319); and that with no town in December, short
days are given as the reason north of the equator, never south of it (it had said nothing explains it). How:
reshaped, the route list, animal_facts and hen_laying.causes with stand-ins.
"""

from datetime import date
from types import SimpleNamespace

from core import animal_facts, assistant_turn, hen_laying, weather


def test_a_price_each_is_said_as_the_total():
    assert assistant_turn.reshaped("I sold 3 dozen eggs for 5 each") == "I sold 3 dozen eggs for $15"
    assert assistant_turn.reshaped("I sold 3 dozen eggs for 5 dollars a dozen") == "I sold 3 dozen eggs for $15"
    assert (assistant_turn.reshaped("I bought 2 bags of layer feed for 18.50 each")
            == "I bought 2 bags of layer feed for $37")
    assert assistant_turn.reshaped("I sold 3 dozen eggs for $15") == "I sold 3 dozen eggs for $15"


def test_the_hens_questions_are_routed():
    for said, tool in (("why are my hens laying less", "why_hens_not_laying"),
                       ("the hens laid less this week, why", "why_hens_not_laying"),
                       ("should I give the chickens a heat lamp", "animal_facts")):
        assert any(n == tool and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS), said
    assert animal_facts.hen_answer("should I give the chickens a heat lamp").startswith("Chickens don't need heat")


def test_short_days_explain_a_northern_winter_with_no_town(monkeypatch):
    monkeypatch.setattr(weather, "place", lambda context: None)
    monkeypatch.setattr(weather, "card", lambda context: {})
    flock = SimpleNamespace(flock_id="q", name="Quillhens", hens=6, started="")
    book = SimpleNamespace(entries_for=lambda fid: [])
    from core import region

    monkeypatch.setattr(region, "country_of", lambda context: "US")
    found = hen_laying.causes(SimpleNamespace(flock=book), flock, date(2026, 12, 23))
    assert found and found[0].startswith("Short days: in December"), found
    monkeypatch.setattr(region, "country_of", lambda context: "AU")
    assert not hen_laying.causes(SimpleNamespace(flock=book), flock, date(2026, 12, 23))
    monkeypatch.setattr(region, "country_of", lambda context: "US")
    assert not hen_laying.causes(SimpleNamespace(flock=book), flock, date(2026, 6, 23))
