"""
tests.test_desktop_search
===========================

MIA in the start menu's search (D3, core/desktop_search.py): her places and apps by name before records of the same
name, the person's own records from their view, always an "Ask MIA" line last, KRunner's replies ranked with the ask
line lowest, and a chosen result opening only one of her pages or Talk, never anything an id smuggles in.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import desktop_search


class _Store:
    """A stand-in store listing records."""

    def __init__(self, **lists):
        """Keeps each list under its method name."""
        for name, records in lists.items():
            setattr(self, name, (lambda r: (lambda: r))(records))


def _context():
    """A person with a Chicken Coop project and a coop recipe-free kitchen."""
    coop = SimpleNamespace(project_id="p1", name="Chicken Coop", status="Active")
    return SimpleNamespace(projects=_Store(all_projects=[coop]), tasks=_Store(all_tasks=[]))


def test_a_destination_by_name_comes_first_and_the_ask_line_last():
    """"finan" finds Finances (a destination) first; the last result always asks MIA with the words."""
    found = desktop_search.matches(SimpleNamespace(), "finan")
    assert found[0]["text"] == "Finances" and found[0]["what"] == "place"
    assert found[0]["target"] == "hub.html?area=finances"
    assert found[-1] == {"id": "ask:finan", "text": "Ask MIA: finan", "subtext": "Opens Talk with these words",
                         "target": "ask:finan", "what": "ask", "score": 0}


def test_his_own_record_is_found_with_the_page_it_opens():
    """"coop" finds his Chicken Coop project on the Projects page."""
    found = desktop_search.matches(_context(), "coop")
    record = next(r for r in found if r["what"] == "record")
    assert record["text"] == "Chicken Coop" and record["target"] == "projects.html"
    assert record["subtext"].startswith("Project")


def test_too_few_letters_find_nothing_not_even_the_ask_line():
    """One letter isn't a search."""
    assert desktop_search.matches(SimpleNamespace(), "f") == []


def test_krunner_replies_rank_by_score_with_the_ask_line_lowest():
    """The best result is an exact match at the top relevance; the ask line is a possible match at 0.1."""
    replies = desktop_search.as_krunner(desktop_search.matches(SimpleNamespace(), "garage"))
    first, last = replies[0], replies[-1]
    assert first[1] == "Garage" and first[3] == desktop_search.EXACT and first[4] <= 1
    assert last[1] == "Ask MIA: garage" and last[3] == desktop_search.POSSIBLE and last[4] == 0.1
    assert all(r[4] >= last[4] for r in replies)
    assert first[5] == {"subtext": "Destination · Vehicles, tools and the work on them."}


def test_a_chosen_result_opens_only_her_pages_or_talk():
    """An id opens its own page or Talk; an address leaving her pages, or an id that isn't hers, opens nothing."""
    assert desktop_search.target_of("mia:projects.html") == "projects.html"
    assert desktop_search.target_of("ask:what's due") == "ask:what's due"
    for bad in ("mia:https://example.com/x", "mia:/etc/passwd", "mia:../secret", "ask:  ", "other:thing", "", None):
        assert desktop_search.target_of(bad) is None, bad
