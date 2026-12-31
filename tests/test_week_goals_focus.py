"""
The Calendar's week, goals in one line and the focus timer (DEC-0318, core/calendar_week.py, core/goals.py,
core/focus_timer.py): blocks that never cover each other, an event moved with one undo, a goal read as he says it and
kept as a mission, and focus time that counts pauses out and survives the page being closed.
"""

from datetime import date, datetime, timedelta

import pytest

from core.actions import ActionCenter, ActionError
from core.calendar_week import lay_out, monday_of, week_page
from core.focus_timer import FocusBook, _tool, focus_page
from core.goals import read_goal
from tests.engine_world import build_world

NOW = datetime(2026, 12, 30, 18, 5)  # a Wednesday
TODAY = date.today()


@pytest.fixture
def world(tmp_path, monkeypatch):
    """Robin's world with the action center and a focus book of their own."""
    context = build_world(tmp_path, monkeypatch)
    context.actions = ActionCenter()
    context.focus = FocusBook(context, data_dir=tmp_path / "focus")
    return context


def _do(world, kind, **params):
    """Proposes and approves one action, returning (the card's sentence, what it said)."""
    card = world.actions.propose(world, kind, params)
    return card.summary, world.actions.approve(world, card.proposal_id).result


# ---------------------------------------------------------------- the week
def _block(title, time, minutes=60):
    """A timed item as the calendar gives it."""
    return {"title": title, "time": time, "minutes": minutes}


def test_blocks_that_overlap_sit_side_by_side_and_others_take_the_whole_day():
    got = {b["title"]: (b["column"], b["columns"]) for b in lay_out(
        [_block("A", "09:00", 90), _block("B", "09:30"), _block("C", "10:30"), _block("D", "14:00"), _block("late", "23:45")])}
    assert got == {"A": (0, 2), "B": (1, 2), "C": (0, 1), "D": (0, 1), "late": (0, 1)}
    assert lay_out([_block("late", "23:45")])[0]["length"] == 15 and lay_out([_block("x", "soon")]) == []


def test_the_week_holds_its_own_days_only_and_leaves_untimed_habits_to_home(world):
    world.calendar.add_event("Dentist", "2026-12-31", "05:30", minutes=45)
    world.calendar.add_event("Renew passport", "2026-12-29")
    world.calendar.add_event("Stretch", "2026-12-01", recurrence="daily")
    world.calendar.add_event("Next week's", "2027-01-05", "10:00")
    page = week_page(world, "", NOW)
    assert (page["title"], page["start"], page["this_week"]) == ("Dec 28 – Jan 3, 2027", "2026-12-28", True)
    assert page["from_hour"] == 5 and page["to_hour"] == 21 and page["now"]["clock"] == "6:05 PM"
    thu = page["days"][3]
    assert [(b["title"], b["start"], b["length"], b["movable"]) for b in thu["blocks"]] == [("Dentist", 330, 45, True)]
    titles = [i["title"] for d in page["days"] for i in d["anytime"] + d["blocks"]]
    assert sorted(titles) == ["Dentist", "Renew passport"]
    assert week_page(world, page["next"], NOW)["days"][1]["blocks"][0]["title"] == "Next week's"
    assert week_page(world, "nonsense", NOW)["start"] == monday_of(NOW.date()).isoformat()


def test_moving_an_event_keeps_its_time_unless_one_is_given_and_undoes(world):
    e = world.calendar.add_event("Vet", TODAY.isoformat(), "14:30")
    there = TODAY + timedelta(days=2)
    card = world.actions.propose(world, "event.move", {"event_id": e.event_id, "date": there.isoformat()})
    assert card.summary.startswith("Move Vet to ") and card.summary.endswith("at 2:30 PM")
    world.actions.approve(world, card.proposal_id)
    moved = world.calendar.get_event(e.event_id)
    assert (moved.date, moved.time) == (there.isoformat(), "14:30")
    world.actions.undo(world, card.proposal_id)
    assert world.calendar.get_event(e.event_id).date == TODAY.isoformat()
    _do(world, "event.move", event_id=e.event_id, date=TODAY.isoformat(), time="anytime")
    assert world.calendar.get_event(e.event_id).time is None
    with pytest.raises(ActionError, match="already then"):
        world.actions.propose(world, "event.move", {"event_id": e.event_id, "date": TODAY.isoformat()})
    with pytest.raises(ActionError):
        world.actions.propose(world, "event.move", {"event_id": e.event_id, "date": "someday"})


def test_a_repeating_event_says_its_whole_series_moves_and_cant_be_dragged(world):
    e = world.calendar.add_event("Trash day", TODAY.isoformat(), "07:00", recurrence="weekly")
    card = world.actions.propose(world, "event.move", {"event_id": e.event_id, "date": TODAY.isoformat(), "time": "08:00"})
    assert "every repeat" in card.summary
    page = week_page(world, TODAY.isoformat())
    assert not next(b for d in page["days"] for b in d["blocks"] if b["title"] == "Trash day")["movable"]


def test_a_length_said_on_home_is_the_blocks_height(world):
    _do(world, "day.add", text="dentist tomorrow at 2pm for 45 min")
    (e,) = world.calendar.all_events()
    assert (e.minutes, e.notes) == (45, "")
    world.calendar._load()
    assert world.calendar.all_events()[0].minutes == 45


# ---------------------------------------------------------------- goals
@pytest.mark.parametrize("said, name, count, by", [
    ("read 12 books by October", "Read 12 books", 12, "2027-10-31"),
    ("I want to run a half marathon by oct 2027", "Run a half marathon", 0, "2027-10-31"),
    ("walk 1,000 miles in 2027", "Walk 1,000 miles", 1000, "2027-12-31"),
    ("build the coop by the end of the year", "Build the coop", 0, "2026-12-31"),
    ("finish the fence by friday", "Finish the fence", 0, "2027-01-01"),
    ("save $5,000 by june", "Save $5,000", 0, "2027-06-30"),
    ("run a 5k", "Run a 5k", 0, ""),
    ("wake up by 6 am", "Wake up by 6 am", 0, ""),
    ("stand by me", "Stand by me", 0, ""),
])
def test_a_goal_is_read_as_he_says_it(said, name, count, by):
    g = read_goal(said, NOW.date())
    assert (g["name"], g["count"], g["by"]) == (name, count, by)


def test_lines_with_no_goal_in_them_are_nothing():
    for said in ("", "  ", "12", "by october", "!!", ","):
        assert read_goal(said, NOW.date()) is None, said


def test_a_goal_is_kept_as_his_own_mission_with_its_count_and_day(world):
    year = TODAY.year + 1
    summary, said = _do(world, "goal.add", text=f"read 12 books by June {year}")
    assert summary == f"Add the goal Read 12 books (12 books, by Jun 30, {year})" and said == "Added the goal Read 12 books."
    m = world.missions.all_missions()[-1]
    assert m.target_date == f"{year}-06-30" and m.profile_id == world.me.profile_id
    assert [(o.description, o.target) for o in m.objectives] == [("Books", 12.0)]
    from core.web_progress import missions_page

    card = next(c for c in missions_page(world)["active"] if c["id"] == m.mission_id)
    assert card["by"] == f"by Jun 30, {year}" and not card["by_passed"]
    world.missions._load()
    assert world.missions.get_mission(m.mission_id).target_date == f"{year}-06-30"
    with pytest.raises(ActionError, match="gone by"):
        world.actions.propose(world, "goal.add", {"text": "read 3 books in 2020"})


def test_a_step_ticked_by_mistake_can_be_unticked(world):
    m = world.missions.add_mission("Half marathon", profile_id=world.me.profile_id)
    world.missions.add_objective(m.mission_id, "Buy shoes", "tally", 1)
    _do(world, "objective.tick", mission_id=m.mission_id, index=0)
    assert world.missions.is_objective_complete(m.mission_id, 0)
    _do(world, "objective.tick", mission_id=m.mission_id, index=0, amount="-1")
    assert not world.missions.is_objective_complete(m.mission_id, 0)


# ---------------------------------------------------------------- focus
def test_focus_time_leaves_the_pauses_out(tmp_path):
    book, t = FocusBook(data_dir=tmp_path), NOW
    book.start(25, "Write", t)
    book.pause(t + timedelta(minutes=10))
    assert book.elapsed(t + timedelta(hours=3)) == 600
    book.resume(t + timedelta(minutes=30))
    assert book.elapsed(t + timedelta(minutes=35)) == 900
    again = FocusBook(data_dir=tmp_path)  # MIA restarted meanwhile
    kept = again.finish(t + timedelta(minutes=35, seconds=40))
    assert (kept["minutes"], kept["what"], again.running) == (15, "Write", None)


def test_a_timer_that_ran_out_with_no_page_open_is_kept_on_its_own_day(tmp_path, world):
    world.focus.start(25, "Read", datetime(2026, 12, 29, 23, 30))
    page = focus_page(world, NOW)
    assert page["running"] is None and page["ended"]["minutes"] == 25 and page["ended"]["day"] == "2026-12-29"
    assert page["today"] == 0 and page["week_minutes"] == 25 and len(page["week"]) == 7
    assert focus_page(world, NOW)["ended"] is None  # told once


def test_under_a_minute_keeps_nothing_and_drop_keeps_nothing(tmp_path):
    book = FocusBook(data_dir=tmp_path)
    book.start(25, "", NOW)
    assert book.finish(NOW + timedelta(seconds=40)) is None and book.sessions == []
    book.start(25, "", NOW)
    book.drop()
    assert book.sessions == [] and book.running is None


def test_the_focus_actions_refuse_what_makes_no_sense(world):
    assert _do(world, "focus.start", what="Write")[0] == "Focus for 25 minutes on Write"
    for kind, params in (("focus.start", {}), ("focus.resume", {})):
        with pytest.raises(ActionError):
            world.actions.propose(world, kind, params)
    assert _do(world, "focus.pause")[1] == "Paused." and _do(world, "focus.resume")[1] == "Going again."
    assert _do(world, "focus.drop")[1] == "Stopped. Nothing was kept."
    for bad in ("0", "999", "lots"):
        with pytest.raises(ActionError):
            world.actions.propose(world, "focus.start", {"minutes": bad})


def test_focus_by_voice_starts_and_says_how_long_is_left(world):
    assert "started" in _tool(world, {"do": "start", "minutes": 45, "what": "the quote"})
    assert _tool(world, {"do": "status"}).startswith("45 minutes left on the quote")
    assert "nothing was kept" in _tool(world, {"do": "finish"}) and "No focus time" in _tool(world, {})
