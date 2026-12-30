"""
Home's one line (core/day_line.py, Zac's video of 2026-12-30): what a typed day is read as, that keeping it is one
change with one undo, that checking an event off is for that day only, and the board Home draws from the real stores.
"""

from datetime import date, datetime, timedelta

import pytest

from core.actions import ActionCenter
from core.day_line import board, read, split, streak
from tests.engine_world import build_world

EVENING = datetime(2026, 12, 28, 18, 5)  # a Monday
MORNING = datetime(2026, 12, 28, 7, 30)


@pytest.fixture
def world(tmp_path, monkeypatch):
    """Robin's world with the action center."""
    context = build_world(tmp_path, monkeypatch)
    context.actions = ActionCenter()
    return context


def _short(text, now=EVENING, flip=()):
    """(title, date, time, guessed) for each thing read."""
    return [(t["title"], t["date"], t["time"], t["guessed"]) for t in read(text, now, flip)]


def test_the_videos_own_line_reads_as_three_things():
    assert _short("call Mike at 6:30, gym at 8, send proposal") == [
        ("Call Mike", "2026-12-28", "18:30", True), ("Gym", "2026-12-28", "20:00", True), ("Send proposal", "", "", False)]
    assert [t["chips"] for t in read("call Mike at 6:30, send proposal", EVENING)] == [["Today", "6:30 PM?"], ["Mission"]]


def test_a_guessed_time_flips_when_tapped_and_a_said_one_never_does():
    assert _short("gym at 8", MORNING)[0][2] == "08:00"
    assert _short("gym at 8", MORNING, [0])[0][2] == "20:00"
    assert _short("gym at 8 am", MORNING, [0])[0][2:] == ("08:00", False)


@pytest.mark.parametrize("said, day, time", [
    ("dentist Jan 14 at 2pm for 45 min", "2027-01-14", "14:00"),
    ("dentist tomorrow at 9:15", "2026-12-29", "09:15"),
    ("feed store on friday", "2027-01-01", ""),
    ("walk the fence in 3 days", "2026-12-31", ""),
    ("lunch with Sam at noon tomorrow", "2026-12-29", "12:00"),
    ("movie tonight at 9", "2026-12-28", "21:00"),
    ("chores at 6 am", "2026-12-29", "06:00"),  # gone by today: the next one
])
def test_days_and_times_are_read_as_said(said, day, time):
    (one,) = read(said, EVENING)
    assert (one["date"], one["time"]) == (day, time)
    assert not any(w in one["title"].lower() for w in (" at", "tomorrow", "jan", "friday", "days", "noon", "min"))


def test_numbers_that_are_not_times_stay_in_the_title():
    assert _short("buy 12 eggs and milk") == [("Buy 12 eggs and milk", "", "", False)]
    assert _short("read 20 pages every day")[0][0] == "Read 20 pages"
    assert _short("order 2 x 4 boards") == [("Order 2 x 4 boards", "", "", False)]


def test_and_splits_only_after_something_with_its_time():
    assert split("call Mike at 6 and gym at 8") == ["call Mike at 6", "gym at 8"]
    assert split("milk and eggs, then feed the hens") == ["milk and eggs", "feed the hens"]


def test_a_day_ahead_of_a_colon_is_for_all_of_them():
    assert {d for _t, d, _c, _g in _short("tomorrow: dentist at 2, gym at 8, call Sam")} == {"2026-12-29"}


def test_odd_and_empty_lines_never_break_it():
    for text in ("", "   ", ",,,", "at 8", "at 99", "at 13pm", "@", "in 3", "every", "tomorrow", "feb 30 taxes", "é" * 700):
        read(text, EVENING)
    assert read("at 8", EVENING) == [] and read(",,", EVENING) == []


def test_keeping_the_line_is_one_change_with_one_undo(world):
    params = {"text": "call Mike at 6:30, gym at 8, send proposal", "said_at": EVENING.isoformat()}
    card = world.actions.propose(world, "day.add", params)
    assert "Call Mike (Today, 6:30 PM)" in card.summary
    before = len(world.missions.all_missions())
    done = world.actions.approve(world, card.proposal_id)
    assert done.result == "Added 3 things."
    assert [(e.title, e.time) for e in world.calendar.all_events()] == [("Call Mike", "18:30"), ("Gym", "20:00")]
    assert len(world.missions.all_missions()) == before + 1
    world.actions.undo(world, card.proposal_id)
    assert world.calendar.all_events() == [] and len(world.missions.all_missions()) == before


def test_an_event_is_checked_off_for_that_day_only(world):
    today = date.today()
    e = world.calendar.add_event("Stretch", (today - timedelta(days=3)).isoformat(), recurrence="daily")
    for back in (1, 2):
        world.calendar.mark_done(e.event_id, (today - timedelta(days=back)).isoformat())
    habit = board(world)["habits"][0]
    assert (habit["done"], habit["days"]) == (False, 2)
    card = world.actions.propose(world, habit["action"]["kind"], habit["action"]["params"])
    world.actions.approve(world, card.proposal_id)
    habit = board(world)["habits"][0]
    assert (habit["done"], habit["days"]) == (True, 3) and habit["action"]["params"]["done"] == "false"
    world.calendar._load()
    assert len(world.calendar.get_event(e.event_id).done_on) == 3


def test_a_checked_off_event_leaves_what_needs_him_today(world):
    from core.today import today_items

    e = world.calendar.add_event("Dentist", date.today().isoformat(), time="09:00")
    assert "Dentist" in [i.title for i in today_items(world)]
    world.calendar.mark_done(e.event_id, date.today().isoformat())
    assert "Dentist" not in [i.title for i in today_items(world)]
    assert [i["done"] for i in board(world)["today"]] == [True]


def test_the_run_of_days_waits_for_today():
    today = date(2026, 12, 28)
    assert streak(["2026-12-26", "2026-12-27"], today) == 2 and streak(["2026-12-26"], today) == 0


def test_the_board_counts_the_days_ahead_and_survives_a_missing_store(world):
    world.calendar.add_event("Market", (date.today() + timedelta(days=2)).isoformat())
    found = board(world)
    assert len(found["days"]) == 14 and found["days"][0]["label"] == "Today" and found["days"][2]["count"] == 1
    assert found["water"] is None or found["water"]["goal"] == 64
    world.calendar = None
    assert board(world)["today"] == []


def test_by_voice_it_never_checks_off_something_he_did_not_name(world):
    from core.day_line import _tool_add, _tool_done

    assert _tool_add(world, {"text": "gym at 8 tomorrow, dentist today"}) == "Added 2 things."
    assert "nothing was checked off" in _tool_done(world, {"title": "the gym"})
    assert _tool_done(world, {"title": "dentist"}) == "Dentist: done."
