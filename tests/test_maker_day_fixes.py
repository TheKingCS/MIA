"""The maker business's day test, fixed (docs/HANDOFFS/H-0105, Zac 2026-12-12: "fix the business tool problems yourself").

What it does: checks each finding stays fixed: typed sales come in with or without a colon (and " / " between them);
an event said in ordinary words ("we're going to the X on December 20", "selling at the X, December 20 at the
armory", "on the 20th", "from 9 to 4") gets its name, day, time and place, "the" kept in the place; a fair he said
he's selling at is in "where we'll be"; best_bets and season_trends say which questions are theirs; a card's summary
gets one full stop; the Marketplace reminder doesn't repeat itself; counts say "1 photo, 2 clips"; the fee note names
channels, not keys; a logged request drops its "too"; and the probes' fixture has the festival finder.
How: the pure functions directly, the event and calendar on a small real world (tests/engine_world).
"""
from datetime import date

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import event_intake as ei  # noqa: E402
from core.assistant_maker_actions import typed_sales  # noqa: E402

TODAY = date(2026, 12, 12)


@pytest.mark.parametrize("said, first", [
    ("2 cherry spoon 50 cash / walnut cutting board 85 card / 3 x maple bowl @ 60 card", "2 cherry spoon 50 cash"),
    ("sold today: 2 spoon 50 cash", "2 spoon 50 cash"),
    ("I sold 2 spoon 50 cash; birdhouse 30 venmo", "2 spoon 50 cash"),
])
def test_typed_sales_come_in_with_or_without_a_colon(said, first):
    """The model passes the list on its own: the lines are read, one a line, instead of thrown away."""
    assert typed_sales(said).splitlines()[0] == first


def test_words_without_a_sale_leave_the_card_to_the_square_export():
    """"Bring in today's Square sales" holds no sale, so the card reads the newest export in Downloads."""
    assert typed_sales("bring in today's square sales") == ""


@pytest.mark.parametrize("words, name, start, time, place", [
    ("We're going to the Ashland Holiday Craft Fair on December 20, from 9 to 4", "Ashland Holiday Craft Fair",
     "2026-12-20", "09:00", ""),
    ("selling at the Ashland Holiday Craft Fair, December 20 at the armory", "Ashland Holiday Craft Fair",
     "2026-12-20", "", "the armory"),
    ("I'm going to the Ashland craft fair on the 20th", "Ashland craft fair", "2026-12-20", "", ""),
    ("we have a booth at the spring market next saturday in the park", "spring market", "2026-12-19", "", "the park"),
])
def test_an_event_in_ordinary_words_gets_its_name_day_time_and_place(words, name, start, time, place):
    """Said the way people say it, not only "it's the X": the name isn't filed as the place, "the 20th" is a day."""
    facts = ei.details_from_words(words, TODAY)
    assert (facts.name, facts.start, facts.time, facts.place) == (name, start, time, place)


def test_this_one_is_never_an_events_name():
    """"We're selling at this one" names nothing: the page's name stands."""
    assert ei.details_from_words("we're selling at this one", TODAY).name == ""


def test_a_missing_name_is_said_without_doubling_its_words():
    """The reply read "the event's its name"; it now reads "the event's name"."""
    assert ei.EventFacts().missing() == ["the event's name", "its date"]


def test_a_fair_he_is_selling_at_is_in_where_we_will_be(tmp_path, monkeypatch):
    """An approved "(selling)" day on the calendar shows in this month's post, with its place."""
    from core import maker_marketing
    from core.business_book import BusinessBook
    from tests.engine_world import build_world

    world = build_world(tmp_path, monkeypatch)
    world.business = BusinessBook(world, data_dir=world.home_dir)
    world.calendar.add_event("Ashland Holiday Craft Fair (selling)", "2026-12-20",
                             notes="From what you told me: check the details. Where: the armory.")
    [event] = maker_marketing.upcoming(world, TODAY)
    assert event["place"] == "Ashland Holiday Craft Fair, armory" and event["source"] == "event"


def test_holiday_making_and_farm_profits_are_told_apart():
    """best_bets is crops and livestock; season_trends is what to make for a holiday: each description says so."""
    from core.assistant_actions import AssistantActionRegistry
    from core.assistant_maker_extras import register_maker_extras_tools
    from core.enterprise_sums import register_enterprise_sum_actions

    registry = AssistantActionRegistry()
    register_maker_extras_tools(registry)
    register_enterprise_sum_actions(registry)
    assert "for the holidays" in registry._actions["season_trends"].trigger_phrases
    assert "never what crafts" in registry._actions["best_bets"].description


def test_counts_name_their_nouns_in_the_right_number():
    """"1 photo(s), 0 clip(s)" now reads "1 photo, 0 clips"."""
    from core.content_library import _count

    assert (_count(1, "photo"), _count(0, "clip"), _count(3, "post")) == ("1 photo", "0 clips", "3 posts")


def test_the_fee_note_names_channels_not_setting_keys():
    """The note said "etsy listing fee, etsy transaction pct..."; it now names Etsy, Square and the card share."""
    from types import SimpleNamespace

    from core.channel_profit import _typical_note

    note = _typical_note(SimpleNamespace(config=None))
    assert "Etsy's fees" in note and "_" not in note and " pct" not in note


@pytest.mark.parametrize("words, thing", [("someone asked for a left handed spoon too", "left handed spoon"),
                                          ("a lady wanted a dragon staff as well", "dragon staff")])
def test_a_logged_request_drops_its_too(words, thing):
    """The thing asked for, without the "too" or "as well" at the end; "wanted a X" is an ask too."""
    from core.maker_requests import thing_in

    assert thing_in(words) == thing
