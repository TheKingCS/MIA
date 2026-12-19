"""Mixed day sweep two hundred and thirty (2026-12-19): a calendar event renamed by voice and on the Calendar page.

What it is: checks of the new `event.rename` action, the `rename_calendar_event` tool and the turn route for it.
What it does: checks "rename the quillhair to quillbarber", "change the name of ..." and "call the ... instead" rename
the event and keep its day and time, the reply names the old title, a chat or an event not on his calendar is left
to other routes, an empty name is refused, and the Calendar page has the "Rename" control.
How: `live_model_check._build_context()`, events added through the context's own calendar.
"""
from datetime import date, timedelta
from pathlib import Path

from tests import live_model_check
from core import assistant_turn
from core.actions import ACTION_TYPES


def _ctx(title):
    """A throwaway context with an event of this title eight days ahead at 10:00."""
    ctx = live_model_check._build_context()
    ctx.calendar.add_event(title=title, date=(date.today() + timedelta(days=8)).isoformat(), time="10:00")
    return ctx


def _titled(ctx, title):
    """The event with this title, or None."""
    return next((e for e in ctx.calendar.all_events() if e.title == title), None)


def test_rename_keeps_the_day_and_says_the_old_name():
    """"rename the quillhair appointment to quillbarber" renames it, its day and time kept."""
    ctx = _ctx("Quillhair appointment")
    reply = assistant_turn._event_rename_said(ctx, "rename the quillhair appointment to quillbarber")
    assert reply == "Renamed 'Quillhair appointment' to 'Quillbarber'."
    event = _titled(ctx, "Quillbarber")
    assert event is not None and event.time == "10:00"


def test_change_the_name_of_and_call_instead_rename_too():
    """"change the name of the quilltrim to quillshave" and "call the quillshave quillbuzz instead"."""
    ctx = _ctx("Quilltrim")
    assistant_turn._event_rename_said(ctx, "change the name of the quilltrim to quillshave")
    assert _titled(ctx, "Quillshave") is not None
    assistant_turn._event_rename_said(ctx, "call the quillshave quillbuzz instead")
    assert _titled(ctx, "Quillbuzz") is not None


def test_a_chat_or_an_event_not_on_the_calendar_is_left_alone():
    """A chat renamed and an unknown event aren't this route's."""
    ctx = _ctx("Quillnap")
    assert assistant_turn._event_rename_said(ctx, "rename the chat to garden plans") is None
    assert assistant_turn._event_rename_said(ctx, "rename the quillboat trip to fishing") is None


def test_an_empty_new_name_is_refused():
    """The action asks for a name rather than blanking the title."""
    ctx = _ctx("Quillblank")
    event = _titled(ctx, "Quillblank")
    try:
        ACTION_TYPES["event.rename"].describe(ctx, {"event_id": event.event_id, "title": "  "})
        assert False, "an empty name was taken"
    except Exception as problem:  # noqa: BLE001  ActionError
        assert "called" in str(problem)
    assert _titled(ctx, "Quillblank") is not None


def test_the_calendar_page_has_the_rename_control():
    """web/calendar.js proposes event.rename."""
    page = Path(__file__).resolve().parent.parent / "web" / "calendar.js"
    assert "event.rename" in page.read_text(encoding="utf-8")
