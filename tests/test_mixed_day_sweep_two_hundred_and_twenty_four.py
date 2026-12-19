"""A two-hundred-and-twenty-fourth mixed day (2026-12-19): learning, goals and the character.

What it is: sweep 224 found "what should I practice on the guitar today" answered with the woodworking path (guitar
wasn't started), "I finished reading the book" kept as a book called "The Book", and "set a focus timer for 25
minutes" and "how much XP do I have" going to the model.
What it does: checks a path named but not started is said as that, a finished book without its title is the one he
last said he started (or left out), a focus timer is a timer, and his XP reaches the character. How: practice_today
(core/assistant_path_actions), core/did_it's books, the turn's `_TIMER` and the get_character route.
"""

from datetime import date
from types import SimpleNamespace

import pytest

from core import assistant_path_actions, did_it
from core import assistant_turn as turn


@pytest.fixture()
def context():
    """The whole app's context."""
    from tests import live_model_check

    return live_model_check._build_context()


def test_a_path_named_but_not_started_is_said_as_that(context):
    said = assistant_path_actions._action_practice_today(context, {
        "question": "what should I practice on the guitar today"})
    if said != "Learning paths aren't on this MIA.":
        assert said.startswith('Say "start Guitar"') and "Woodworking" not in said


def test_a_finished_book_without_its_title_is_the_one_started(monkeypatch):
    events = [SimpleNamespace(at="2026-12-01T09:00:00", summary="Did: finished reading the book"),
              SimpleNamespace(at="2026-12-02T09:00:00", summary="Did: started reading Quill Dune"),
              SimpleNamespace(at="2026-12-09T09:00:00", summary="Did: finished reading the book"),
              SimpleNamespace(at="2026-12-10T09:00:00", summary="Did: finished reading The Quill Hobbit")]
    import core.life_events as life_events

    monkeypatch.setattr(life_events, "events_for", lambda *a, **k: events)
    said = did_it.books_said(SimpleNamespace(), "what books have I read this year", today=date(2026, 12, 19))
    assert said == "2 books finished this year: The Quill Hobbit (Dec 10); Quill Dune (Dec 9)."


def test_a_focus_timer_is_a_timer_and_xp_reaches_the_character():
    assert turn._TIMER.match("set a focus timer for 25 minutes").group("spec") == "25 minutes"
    for words in ("how much XP do I have", "what's my xp"):
        assert "get_character" in [n for n, p, _w in turn._OWN_TOOLS if p.search(words)], words
