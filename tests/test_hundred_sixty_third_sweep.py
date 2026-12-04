"""
tests.test_hundred_sixty_third_sweep
======================================

"How many books have I read this year?" (a whole-turn sweep, 2026-12-04: it went to the model) is the books he said
he finished ("I finished reading ...", kept in his `did` history), in the period asked, each once, titled as titles
are (core/did_it.books_said); "how many books are in the library?" isn't this.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import did_it

TODAY = date(2026, 12, 4)


def _events(rows):
    """A stand-in for life_events.events_for: the `did` lines in (at, summary) form, filtered by since and until."""
    def events_for(context, since=None, until=None, types=None, **kw):
        return [E(at=at, summary=summary) for at, summary in rows
                if (since is None or at[:10] >= since) and (until is None or at[:10] <= until)]
    return events_for


def test_the_books_he_finished_by_the_period_asked(monkeypatch):
    """This year by default, this month and a year named each their own; a book said twice counts once; a "did"
    that isn't a book never counts."""
    import core.life_events as life_events

    rows = [("2026-12-01T20:00", "Did: finished reading the encyclopedia of country living"),
            ("2026-03-02T20:00", "Did: finished reading Gaia's Garden"),
            ("2026-03-05T20:00", "Did: finished reading gaia's garden"),
            ("2026-06-05T08:00", "Did: fed the chickens"),
            ("2025-07-01T20:00", "Did: read the book the omnivore's dilemma")]
    monkeypatch.setattr(life_events, "events_for", _events(rows))
    year = did_it.books_said(E(), "how many books have I read this year?", TODAY)
    assert year == ("2 books finished this year: The Encyclopedia of Country Living (Dec 1); Gaia's Garden (Mar 5).")
    assert did_it.books_said(E(), "what books did I read this month?", TODAY).startswith("1 book finished this month")
    assert "The Omnivore's Dilemma" in did_it.books_said(E(), "what books did I finish in 2025?", TODAY)
    monkeypatch.setattr(life_events, "events_for", _events([]))
    assert did_it.books_said(E(), "how many books have I read?", TODAY).startswith(
        "No books finished this year that you've told me about.")
    assert did_it.books_said(E(), "how many books are in the library?", TODAY) is None


def test_a_title_is_capitalized_as_titles_are():
    """Small words stay small past the first; what he capitalized himself stays."""
    assert did_it._title("the encyclopedia of country living") == "The Encyclopedia of Country Living"
    assert did_it._title("a guide to the McCoy method") == "A Guide to the McCoy Method"
