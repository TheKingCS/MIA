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
        ("Call Mike", "2026-12-28", "18:30", True), ("Gym", "2026-12-28", "20:00", True), ("Send Proposal", "", "", False)]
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
    assert _short("buy 12 eggs and milk") == [("Buy 12 Eggs and Milk", "", "", False)]
    assert _short("read 20 pages every day")[0][0] == "Read 20 Pages"
    assert _short("order 2 x 4 boards") == [("Order 2 x 4 Boards", "", "", False)]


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


def test_whole_sentences_become_separate_things_with_short_names():
    now = datetime(2026, 12, 30, 10, 0)
    assert [(t, d) for t, d, _c, _g in _short("I have a seed sale and tool swap on January 9th . Also add that I start "
                                              "my welding class that day", now)] == [
        ("Seed Sale and Tool Swap", "2027-01-09"), ("Start Welding Class", "2027-01-09")]
    assert _short("Add work on MIA to my plan for today", now) == [("Work on MIA", "2026-12-30", "", False)]
    assert _short("I am getting new gutters on my shed tomorrow", now) == [
        ("New Gutters for Shed", "2026-12-31", "", False)]


@pytest.mark.parametrize("said, titles", [
    ("I need to call the vet and I have a haircut tomorrow", ["Call the Vet", "Haircut"]),
    ("Sam and I are going to lunch tomorrow", ["Sam and I Are Going to Lunch"]),
    ("Can you add mow the lawn to my to-do list", ["Mow the Lawn"]),
    ("Add work on MIA to today's plan", ["Work on MIA"]),
    ("add oil to the truck", ["Add Oil to the Truck"]),
    ("schedule a vet visit", ["Schedule a Vet Visit"]),
    ("I also need to water the plants", ["Water the Plants"]),
    ("I'm going to the feed store tomorrow", ["Go to the Feed Store"]),
    ("my dentist appointment is tomorrow at 2", ["Dentist Appointment"]),
    ("I got paid today", ["Got Paid"]),
    ("call Dr. Smith. email bob@site.com", ["Call Dr. Smith", "Email bob@site.com"]),
    ("meeting at 8 a.m. Monday", ["Meeting"]),
    ("dentist on Jan. 14 at 2 p.m. Also feed the hens", ["Dentist", "Feed the Hens"]),
])
def test_a_thing_is_named_for_what_it_is(said, titles):
    assert [t["title"] for t in read(said, MORNING)] == titles


def test_a_day_ahead_of_a_comma_is_for_the_next_thing_and_that_day_follows_it():
    assert _short("On January 9th, I have a fitting at 9am. I start my welding class that afternoon at 1", MORNING) == [
        ("Fitting", "2027-01-09", "09:00", False), ("Start Welding Class", "2027-01-09", "13:00", False)]


@pytest.mark.parametrize("said, title, minutes", [
    ("Add Work on MIA for 30 minutes to my habits", "Work on MIA", 30),  # Zac's own words, 2026-12-30: it was a mission
    ("add work on MIA to my habits for 30 minutes", "Work on MIA", 30),
    ("can you add stretching to my daily habits?", "Stretching", 0),
    ("I want to make reading a habit", "Reading", 0),
    ("new habit: drink water", "Drink Water", 0),
    ("add a habit to walk the dog", "Walk the Dog", 0),
    ("make it a habit to floss", "Floss", 0),
    ("hey mia, add push ups to my habits please", "Push Ups", 0),
    ("add read 20 pages every day to my habits", "Read 20 Pages", 0),
])
def test_what_he_adds_to_his_habits_is_daily_without_saying_every_day(said, title, minutes):
    (one,) = read(said, MORNING)
    assert (one["title"], one["minutes"], one["repeats"], one["kind"]) == (title, minutes, "daily", "event")
    assert one["chips"][0] == "Every Day" and one["date"] == "2026-12-28"


def test_several_habits_in_one_line_and_other_things_beside_them():
    def kinds(said):
        return [(t["title"], t["repeats"]) for t in read(said, MORNING)]

    assert kinds("add read 20 pages, stretch to my habits") == [("Read 20 Pages", "daily"), ("Stretch", "daily")]
    assert kinds("add to my habits: read, stretch") == [("Read", "daily"), ("Stretch", "daily")]
    assert kinds("add stretch to my habits, send proposal") == [("Stretch", "daily"), ("Send Proposal", "")]
    assert kinds("add yoga to my habits every monday") == [("Yoga", "weekly")]  # the repeat he says wins


@pytest.mark.parametrize("said", ["read a book about habits", "break my habit of snacking", "add a habit tracker to the wall",
                                  "add milk to my list", "talk to Sam about my habits"])
def test_a_habit_only_mentioned_is_not_added_as_one(said):
    assert [t["repeats"] for t in read(said, MORNING)] == [""]


def test_a_habit_asked_for_shows_with_the_habits_not_the_missions(world):
    before = len(world.missions.all_missions())
    card = world.actions.propose(world, "day.add", {"text": "Add Work on MIA for 30 minutes to my habits"})
    assert world.actions.approve(world, card.proposal_id).result == "Added to your habits, every day: Work on MIA."
    assert [h["title"] for h in board(world)["habits"]] == ["Work on MIA"]
    assert len(world.missions.all_missions()) == before


def test_a_whole_chat_turn_keeps_the_habit_without_the_model(world):
    from core.assistant_actions import AssistantActionRegistry
    from core.assistant_turn import instant_answer
    from core.day_line import register_day_line_actions

    world.assistant_actions = AssistantActionRegistry()
    register_day_line_actions(world.assistant_actions)
    before = len(world.missions.all_missions())
    said = instant_answer(world, None, "Add Work on MIA for 30 minutes to my habits")
    assert said == "Added to your habits, every day: Work on MIA."
    assert [h["title"] for h in board(world)["habits"]] == ["Work on MIA"]
    assert len(world.missions.all_missions()) == before


def test_the_chat_adds_a_habit_the_same_way_and_leaves_the_rest_to_the_model():
    from types import SimpleNamespace

    from core.assistant_turn import _daily_reminder_reply

    ran = []
    context = SimpleNamespace(assistant_actions=SimpleNamespace(execute=lambda c, n, a: ran.append((n, a)) or "ok"))
    said = "Add Work on MIA for 30 minutes to my habits"
    assert _daily_reminder_reply(context, said) == "ok" and ran == [("add_to_day", {"text": said})]
    for other in ("what are my habits?", "how do I add something to my habits?", "remove reading from my habits",
                  "I had a rough day. Add a walk to my habits", "should I make reading a habit?"):
        assert _daily_reminder_reply(context, other) is None, other
    assert len(ran) == 1


@pytest.mark.parametrize("said, days", [
    ("work at 7am tomorrow and then dinner at 6", ["2026-12-29", "2026-12-29"]),
    ("work at 7am tomorrow, then dinner at 6, then feed the hens", ["2026-12-29"] * 3),
    ("work at 7am tomorrow. After that, dinner at 6", ["2026-12-29", "2026-12-29"]),
    ("On friday, work at 7am and dinner at 6", ["2027-01-01", "2027-01-01"]),
    ("work at 7am tomorrow and then dinner on friday at 6", ["2026-12-29", "2027-01-01"]),
    ("haircut tomorrow and I need to call the vet", ["2026-12-29", ""]),  # a loose job stays one
    ("work at 7am tomorrow, call Sam", ["2026-12-29", ""]),
    ("call Mike at 9:30, then send proposal", ["2026-12-28", ""]),  # no day was said
    ("stretch every day then gym at 8", ["2026-12-28", "2026-12-28"]),
])
def test_a_said_day_carries_on_to_what_follows_it(said, days):
    assert [t["date"] for t in read(said, MORNING)] == days


def test_dinner_after_work_tomorrow_keeps_its_own_time():
    assert _short("work at 7am tomorrow and then dinner at 6", MORNING) == [
        ("Work", "2026-12-29", "07:00", False), ("Dinner", "2026-12-29", "18:00", True)]
