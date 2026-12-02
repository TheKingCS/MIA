"""
tests.test_eighty_fifth_sweep
===============================

An interconnection sweep (2026-12-02): after she says when to start or plant a crop from his last frost, "remind me
when it's time" puts that crop's next step on his calendar on its day (core/follow_on.planting_reminder through
core/assistant_turn._then_reply and add_calendar_event); with no frost date she asks for it, a window gone by is
said, a step due now is said as now, and garlic or a crop she has no dates for stays the model's.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, follow_on


def _convo(*turns):
    """A conversation of alternating user and assistant turns, the last his."""
    roles = ["user", "assistant"]
    return E(messages=[E(role=roles[i % 2], content=t) for i, t in enumerate(turns)])


class _Actions:
    """The add_calendar_event tool, recorded."""

    _actions = {"add_calendar_event": 1}

    def __init__(self):
        """Nothing run yet."""
        self.ran = []

    def execute(self, context, name, args):
        """Records the call and says it as the tool would."""
        self.ran.append((name, args))
        return f"On your calendar for {args['date']}: {args['title']}."


def _context(frost="April 20"):
    """A context whose garden keeps this last frost."""
    settings = {"garden.last_frost": frost} if frost else {}
    return E(assistant_actions=_Actions(), config=E(get=lambda key, default="": settings.get(key, default)))


def test_the_words_that_ask_for_it():
    """Each way he says it; a reminder with its own day stays the remind follow-on's."""
    for words in ("remind me when it's time", "remind me then", "let me know when it's time to plant them",
                  "ok, remind me when it's time", "can you tell me when to start them?", "remind me on that day"):
        assert follow_on.kind(words) == "when_time", words
    assert follow_on.kind("remind me to do that Saturday") == "remind"


def test_a_crop_step_goes_on_its_day():
    """Tomatoes from an April 20 frost, asked in January: started indoors on their day, titled by the step."""
    got = follow_on.planting_reminder(_context(), "my tomato seeds", today=date(2027, 1, 5))
    assert got["title"] == "Tomatoes: start indoors" and date.fromisoformat(got["date"]) > date(2027, 1, 5)
    convo = _convo("when should I start my tomato seeds?", "Tomatoes: start indoors ...", "remind me when it's time")
    context = _context()
    out = assistant_turn._then_reply(context, convo, "remind me when it's time")
    name, args = context.assistant_actions.ran[0]
    assert name == "add_calendar_event" and args["title"].startswith("Tomatoes: ") and out.startswith("On your calendar")
    assert date.fromisoformat(args["date"]) > date.today()


def test_no_frost_a_window_gone_now_and_others():
    """No frost date asks for it; a window past or due now is said; garlic, a crop she hasn't got, or after anything
    but a planting date, never hers."""
    assert follow_on.planting_reminder(_context(None), "tomatoes").startswith("When's your last spring frost?")
    late = follow_on.planting_reminder(_context("April 20"), "tomatoes", today=date(2026, 6, 15))
    assert late == "The spring window for tomatoes has passed: it was Apr 27."
    again = follow_on.planting_reminder(_context("April 20"), "radishes", today=date(2026, 7, 20))
    assert again.startswith("It's time now: radishes can still be sown")  # as she said, never next spring
    assert follow_on.planting_reminder(_context(), "garlic") is None
    assert follow_on.planting_reminder(_context(), "my unicorn plants") is None
    context = _context()
    assert assistant_turn._then_reply(context, _convo("how big a coop for 6 hens?", "About 24 square feet.",
                                                      "remind me when it's time"), "remind me when it's time") is None
    assert not context.assistant_actions.ran
