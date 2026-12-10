"""
tests.test_festival_finder
============================

The festival finder (core/festival_finder.py, core/festival_actions.py): each source's own format read in code
(EntryThingy's calls feed, FairsAndFestivals.net's state page and feed, Eventbrite's JSON-LD, an iCal calendar, the
ren faire directory), a listing's words read for fee, deadline, juried and attendance without guessing, the same
event from two sources kept once, distance only from known map points, scoring explained point by point, deadlines
told 14 and 3 days ahead on ones marked interested, a refusing source waiting, and the actions (interested, applied
with its unverified obligation, accepted with its calendar days and planned market day, dismiss, radius, a shared
link). Placeholder towns only; nothing reaches the network.
"""

from __future__ import annotations

from datetime import date, datetime

import pytest

from core import festival_finder as ff
from core import person_settings
from core.world_sources import SourceRefused
from tests.test_crafting import do, shop  # noqa: F401  (the fixture)

TODAY = date(2026, 12, 9)
NOW = datetime(2026, 12, 9, 9, 0)
HOME = {"town": "Springfield", "state": "OH", "lat": 39.924, "lon": -83.809, "radius": 100.0,
        "towns": ["Springfield"], "states": ["OH"], "feeds": []}

CALLS = """<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Calls</title>
<item><title>Riverside Arts &amp; Crafts Festival 2027</title><link>https://app.entrythingy.com/calls/public/1/</link>
<description>Festival from Riverside Arts Guild in Dayton, OH. Deadline: December 20, 2026 (Pacific time).</description>
<category>Festival</category></item>
<item><title>Abstract Painting Exhibition</title><link>https://app.entrythingy.com/calls/public/2/</link>
<description>Gallery Exhibit from A Gallery in Dayton, OH. Deadline: December 22, 2026 (Pacific time).</description>
<category>Gallery Exhibit</category></item>
<item><title>Lakeside Art Fair</title><link>https://app.entrythingy.com/calls/public/3/</link>
<description>Art Fair from Lakeside in Portland, OR. Deadline: January 5, 2027 (Pacific time).</description>
<category>Art Fair</category></item>
</channel></rss>"""

FF_STATE = """<div class="total-results">Total Results: 2</div>
        <div class="event">
            <h4>2026 Springfield Christmas Gift and Decor Show</h4>
            <span class="timestamp" style="display: none;">1797008400</span>
            <p class="date">
                <span class="month">December</span>
                11
                <span class="year">2026</span>
            </p>
            <table>
                <tr><td class="field-name">Location:</td>
                    <td class="location">
                        <span class="city">Springfield</span>,
                        <span class="state">OH</span>
                        County Fairgrounds
                    </td><td>
                <tr><td class="field-name">Description:</td>
                    <td>
                        Springfield Christmas Gift and Decor Show will be held on December 11-13, 2026. Booth fee
                        $85. Over 5,000 shoppers expected. Non-juried.
                        <a href="/events/details/2026-springfield-christmas-gift-and-decor-show" title="View">View</a>
                    </td></tr>
                <tr><td class="field-name">Types of Vendor:</td>
                    <td><ul class="vendors">
                            <li class="allowed art">Art</li>
                            <li class="allowed craft">Craft</li>
                        </ul></td></tr>
            </table>
            <div class="clear"></div>
        </div>
        <div class="event">
            <h4>2027 Midway Medieval Faire</h4>
            <p class="date"><span class="month">May</span> 8 <span class="year">2027</span></p>
            <table><tr><td class="location"><span class="city">Xenia</span>, <span class="state">OH</span> Park</td>
            <tr><td class="field-name">Description:</td><td>A medieval faire with jousting.
            <a href="/events/details/2027-midway-medieval-faire" title="View">View</a></td></tr></table>
            <div class="clear"></div>
        </div>"""

FF_RSS = """<?xml version="1.0" encoding="utf-8"?><rss version="2.0"><channel><title>Events</title>
<item><title>2027 Buckeye Makers Market</title><link>https://www.fairsandfestivals.net/events/details/2027-buckeye</link>
<description><![CDATA[<p>Date: March 6, 2027</p><p>Location: Urbana, OH, Civic Hall</p><p>Description: Buckeye
Makers Market will be held on March 6th, 2027. Handmade goods only.</p>]]></description></item>
<item><title>2027 Far Away Bazaar</title><link>https://www.fairsandfestivals.net/events/details/2027-far</link>
<description><![CDATA[<p>Date: March 6, 2027</p><p>Location: Reno, NV, Hall</p><p>Description: x</p>]]></description>
</item></channel></rss>"""

EVENTBRITE = """<html><script type="application/ld+json">{"@context":"https://schema.org","@type":"ItemList",
"itemListElement":[{"@type":"ListItem","position":1,"item":{"@type":"Event","name":"The Flea Arts &amp; Craft Fair",
"description":"A marketplace of handmade art. Vendor applications due January 10, 2027. Booth fee: $40.",
"startDate":"2027-02-13","endDate":"2027-02-13","url":"https://www.eventbrite.com/e/flea-1",
"location":{"@type":"Place","name":"Old Mill","address":{"@type":"PostalAddress","addressRegion":"OH",
"addressLocality":"springfield"},"geo":{"@type":"GeoCoordinates","latitude":"39.93","longitude":"-83.80"}}}},
{"@type":"ListItem","position":2,"item":{"@type":"Event","name":"Healthcare Job Fair","startDate":"2027-01-19",
"url":"https://www.eventbrite.com/e/job-2","location":{"@type":"Place","name":"Hall"}}},
{"@type":"ListItem","position":3,"item":{"@type":"Event","name":"Cancelled Craft Show","startDate":"2027-01-19",
"eventStatus":"https://schema.org/EventCancelled"}}]}</script></html>"""

ICAL = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nSUMMARY:Saturday Farmers Market\r\n"
        "DTSTART;VALUE=DATE:20270501\r\nDTEND;VALUE=DATE:20270502\r\nLOCATION:Town Square\\, 1 Main St\\, "
        "Springfield\\, OH 45501\r\nGEO:39.92;-83.81\r\nDESCRIPTION:Local growers. Booth fee $15 per\r\n  day.\r\n"
        "URL:https://example.org/market\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n")

RENFAIRE = """{ "markers": [
{ "id": 7, "title": "Ohio Renaissance Festival", "theme": "", "city": "Waynesville", "state": "Ohio",
  "stateabbr": "OH", "lat": 39.53, "lng": -84.08, "active": 0 },
{ "id": 9, "title": "Pirates & Fairies Fest", "theme": "Pirates", "city": "Reno", "state": "Nevada",
  "stateabbr": "NV", "lat": 39.5, "lng": -119.8, "active": 0 } ] }"""


# ------------------------------------------------------------------ reading each source


def test_entrythingy_calls_keep_only_selling_events_with_their_deadline():
    items = ff.parse_calls(CALLS, "entrythingy")
    assert [i["name"] for i in items] == ["Riverside Arts & Crafts Festival 2027", "Lakeside Art Fair"]
    first = items[0]
    assert (first["town"], first["state"], first["deadline"]) == ("Dayton", "OH", "2026-12-20")
    assert first["apply_link"] == first["link"] == "https://app.entrythingy.com/calls/public/1/"
    assert first["kind"] == "craft fair" and items[1]["kind"] == "art fair"
    assert "start" not in first  # the feed gives no event dates, so none is made up
    kept = ff.fetch_calls(ff.BY_ID["entrythingy"], HOME, get_text=lambda url: CALLS)
    assert [i["state"] for i in kept] == ["OH"]  # nationwide feed, kept to his states


def test_a_fairs_and_festivals_state_page_reads_dates_place_words_and_vendor_types():
    first, second = ff.parse_ff_state(FF_STATE, "fairsandfestivals")
    assert first["name"] == "2026 Springfield Christmas Gift and Decor Show"
    assert (first["start"], first["end"]) == ("2026-12-11", "2026-12-13")
    assert (first["town"], first["state"], first["venue"]) == ("Springfield", "OH", "County Fairgrounds")
    assert (first["fee"], first["attendance"], first["juried"]) == (85.0, 5000, False)
    assert first["vendor_types"] == ["Art", "Craft"]
    assert first["link"].startswith("https://www.fairsandfestivals.net/events/details/")
    assert second["start"] == "2027-05-08" and "end" not in second and "fee" not in second
    rss = ff.fetch_ff_rss(ff.BY_ID["fairsandfestivals_new"], HOME, get_text=lambda url: FF_RSS)
    assert [(i["name"], i["start"], i["town"], i["venue"]) for i in rss] == [
        ("2027 Buckeye Makers Market", "2027-03-06", "Urbana", "Civic Hall")]


def test_json_ld_events_are_read_and_jobs_and_cancelled_ones_left_out():
    asked = []
    items = ff.fetch_jsonld(ff.BY_ID["eventbrite"], HOME, get_text=lambda url: asked.append(url) or EVENTBRITE)
    assert asked[0] == "https://www.eventbrite.com/d/oh--springfield/craft-fair/"
    assert {i["name"] for i in items} == {"The Flea Arts & Craft Fair"}
    flea = items[0]
    assert (flea["town"], flea["state"], flea["lat"], flea["lon"]) == ("Springfield", "OH", 39.93, -83.80)
    assert (flea["start"], flea["deadline"], flea["fee"]) == ("2027-02-13", "2027-01-10", 40.0)


def test_an_ical_calendar_is_read_with_its_folded_lines_and_all_day_end():
    [market] = ff.parse_ical(ICAL, "own_feeds")
    assert market["name"] == "Saturday Farmers Market" and market["start"] == "2027-05-01"
    assert "end" not in market  # a one-day event: iCal's DTEND is the day after
    assert (market["town"], market["state"], market["lat"]) == ("Springfield", "OH", 39.92)
    assert market["fee"] == 15.0 and market["link"] == "https://example.org/market"
    assert ff.read_any(ICAL, "x")[0]["name"] == "Saturday Farmers Market"


def test_the_ren_faire_directory_gives_map_points_and_says_dates_are_not_listed():
    faire, pirates = ff.parse_renfaire(RENFAIRE, "renfaire")
    assert faire["kind"] == "ren faire" and (faire["lat"], faire["lon"]) == (39.53, -84.08)
    assert faire["link"] == "https://www.renfaire.com/Sites/Ohio/Ohio-Renaissance-Festival.7.html"
    assert "start" not in faire and "dates not listed" in faire["summary"]
    assert pirates["link"].endswith("/Nevada/Pirates-and-Fairies-Fest.9.html")


def test_a_listings_words_are_read_for_vending_terms_and_nothing_is_guessed():
    said = ff.details_of("Juried show. Booth spaces are $125. Applications close March 1, 2027. 12,000 visitors.")
    assert said == {"fee": 125.0, "deadline": "2027-03-01", "juried": True, "attendance": 12000}
    assert ff.details_of("A lovely day out in the park with music.") == {}
    assert ff.date_range("held on Dec 30 - Jan 2, 2027") == ("2026-12-30", "2027-01-02")
    assert ff.kind_of("Holiday Gift Show") == "holiday market"
    assert ff.kind_of("Arts & Crafts Festival") == "craft fair"
    assert ff.kind_of("Medieval Faire") == "ren faire" and ff.kind_of("Annual Meeting") == ""
    assert ff.series("The 10th Annual Springfield Craft Show 2027") == "springfield craft show"


def test_a_source_that_turns_the_reader_away_waits_and_the_rest_are_still_read():
    def refuses(src, area):
        raise SourceRefused("403")

    def breaks(src, area):
        raise OSError("timed out")

    fetchers = {"calls_rss": refuses, "ff_rss": breaks,
                "jsonld": lambda src, area: ff.fetch_jsonld(src, area, get_text=lambda url: EVENTBRITE)}
    result = ff.run_sources([ff.BY_ID["entrythingy"], ff.BY_ID["fairsandfestivals_new"], ff.BY_ID["eventbrite"]],
                            HOME, fetchers, NOW)
    assert result["refused"] == ["entrythingy"] and result["failed"] == ["fairsandfestivals_new"]
    assert result["items"]
    with pytest.raises(SourceRefused):
        ff.fetch_jsonld(ff.BY_ID["allevents"], HOME, get_text=lambda url: "<html>Please complete the CAPTCHA</html>")
    assert "entrythingy" not in [s.source_id for s in ff.sources_for(HOME, skip=["entrythingy"])]


def test_towns_are_located_only_inside_their_state_and_kept_once():
    asked = []

    def geocode(town, state):
        asked.append(town)
        return [39.8, -84.2] if town == "Dayton" else None

    items = [{"name": "A", "town": "Dayton", "state": "OH"}, {"name": "B", "town": "Dayton", "state": "OH"},
             {"name": "C", "town": "Nowhere", "state": "OH"}, {"name": "D", "lat": 1.0, "town": "X", "state": "OH"}]
    new = ff.locate(items, {}, geocode)
    assert asked == ["Dayton", "Nowhere"] and new == {"dayton|OH": [39.8, -84.2], "nowhere|OH": None}
    assert items[1]["lat"] == 39.8 and "lat" not in items[2]

    def answer(url):
        return {"results": [{"name": "Dayton", "admin1": "Nevada", "country_code": "US", "latitude": 39.2,
                             "longitude": -119.6}]}

    assert ff.geocode_town("Dayton", "OH", fetch_json=answer) is None  # another state's Dayton is never taken


# ------------------------------------------------------------------ scoring


def _prof(sales=(), goods=("Oak wand", "Spell grimoire", "Walnut cutting board")) -> dict:
    """Scoring's view for the tests: his goods, his area and these sales."""
    return ff.profile_from(list(goods), list(sales), HOME)


def _sale(day: str, place: str, amount: float) -> dict:
    """One sale row as core/sales_insights.rows makes it."""
    return {"date": date.fromisoformat(day), "item": "Wand", "place": place, "amount": amount, "pieces": 1}


def test_scoring_explains_each_point_goods_distance_deadline_past_days_and_fee():
    sales = [_sale("2026-05-09", "Midway Medieval Faire", 600), _sale("2026-06-01", "Town market", 200),
             _sale("2026-06-08", "Town market", 200)]
    prof = _prof(sales)
    assert prof["typical"] == 400.0  # (600 + 200) / 2 places
    faire = ff.Festival("f1", "k", "2027 Midway Medieval Faire", kind="ren faire", start="2027-05-08",
                        distance=20.0, deadline="2026-12-20", fee=80.0)
    points, why = ff.score(faire, prof, TODAY)
    assert why[0] == "a ren faire, and you make fantasy goods (Oak wand, Spell grimoire)"
    assert "20 miles from home, inside your 100" in why
    assert "applications close in 11 days: apply soon" in why
    assert any(w.startswith("you made $600.00 a day there before") for w in why)
    assert "booth fee $80.00, 20% of your typical day ($400.00)" in why
    far = ff.Festival("f2", "k2", "Farmers Market", kind="farmers market", distance=250.0, deadline="2026-12-01")
    low, reasons = ff.score(far, prof, TODAY)
    assert low < 0 < points
    assert "250 miles from home, beyond your 100" in reasons
    assert "the application deadline passed (2026-12-01)" in reasons
    unknown = ff.Festival("f3", "k3", "Something", kind="festival")
    _p, said = ff.score(unknown, _prof(goods=()), TODAY)
    assert said[0].startswith("I don't know your goods yet")
    assert {"distance unknown (no map point for it)", "application deadline not listed", "dates not listed",
            "booth fee not listed"} <= set(said)


def test_the_same_event_from_two_sources_is_one_find_with_distance_from_known_points(tmp_path):
    book = ff.FestivalBook(None, data_dir=tmp_path)
    items = ff.parse_ff_state(FF_STATE, "fairsandfestivals") + [
        {"source": "eventbrite", "name": "Springfield Christmas Gift and Decor Show", "start": "2026-12-11",
         "lat": 39.93, "lon": -83.80, "deadline": "2026-12-01", "link": "https://www.eventbrite.com/e/9"}]
    new = book.ingest({"at": NOW.isoformat(), "items": items, "refused": ["allevents"]}, _prof(), NOW)
    assert len(new) == 2 and len(book.festivals) == 2
    show = book.find("springfield christmas")
    assert show.source_name == "FairsAndFestivals.net" and show.also_from == ["Eventbrite"]
    assert show.distance == 0.6 and show.deadline == "2026-12-01" and show.fee == 85.0
    assert book.find("medieval faire").distance is None  # no map point: unknown, not guessed
    assert book.refused == ["allevents"]
    again = ff.FestivalBook(None, data_dir=tmp_path)
    assert len(again.festivals) == 2 and again.get(show.festival_id).why == show.why
    book.ingest({"items": items}, _prof(), NOW)
    assert len(book.festivals) == 2  # read again, kept once


def test_over_events_go_past_and_old_set_aside_ones_are_let_go(tmp_path):
    book = ff.FestivalBook(None, data_dir=tmp_path)
    book.festivals = [ff.Festival("a", "a", "Over", start="2026-11-01", status="interested"),
                      ff.Festival("b", "b", "Long gone", start="2025-01-01", status="not_for_me"),
                      ff.Festival("c", "c", "Coming", start="2027-01-01")]
    assert book.sweep(TODAY) == 2
    assert [f.festival_id for f in book.festivals] == ["a", "c"] and book.get("a").status == "past"


# ------------------------------------------------------------------ telling him


class _Gate:
    """A stand-in for the communication gate: what was offered."""

    def __init__(self) -> None:
        """Nothing offered yet."""
        self.offered = []

    def offer_batch(self, candidates, now=None):
        """Keeps what was offered."""
        self.offered += candidates
        return []


@pytest.fixture
def world(shop, monkeypatch):  # noqa: F811
    """The crafting world with his goods, the obligations, business book and festival finds, his town and state, the
    finder switched on, a gate stand-in, and the festival actions on the contract for these tests only."""
    from core import festival_actions
    from core.actions import ACTION_TYPES
    from core.business_book import BusinessBook
    from core.obligations import ObligationBook

    before = set(ACTION_TYPES)
    festival_actions._register()
    shop.obligations = ObligationBook(shop, data_dir=shop.home_dir)
    shop.business = BusinessBook(shop, data_dir=shop.home_dir)
    shop.festivals = ff.FestivalBook(shop, data_dir=shop.home_dir)
    shop.communication = _Gate()
    shop.craft_recipes.add_recipe("Oak wand")
    shop.craft_recipes.add_recipe("Spell grimoire")
    person_settings.put(shop, "weather.place", {"name": "Springfield, Ohio", "lat": 39.924, "lon": -83.809})
    shop.config.set("region.state", "OH")
    person_settings.put(shop, "festival.on", True)
    ff._runners.clear()
    yield shop
    for kind in set(ACTION_TYPES) - before:
        del ACTION_TYPES[kind]


def _fetchers(calls=CALLS) -> dict:
    """Stand-ins for the web: each adapter reading the fixtures."""
    return {"calls_rss": lambda src, area: ff.fetch_calls(src, area, get_text=lambda url: calls),
            "ff_state": lambda src, area: ff.fetch_ff_state(src, area, get_text=lambda url: FF_STATE),
            "jsonld": lambda src, area: ff.fetch_jsonld(src, area, get_text=lambda url: EVENTBRITE)
            if src.source_id == "eventbrite" else [],
            "renfaire_geo": lambda src, area: ff.fetch_renfaire(src, area, get_text=lambda url: RENFAIRE)}


def _run(world, now=NOW) -> list:
    """One tick that starts the read, the read finished, and the tick that collects it."""
    ff.tick(world, now, fetchers=_fetchers(), geocode=lambda town, state: [39.76, -84.19])
    ff.runner_for(world.festivals)._thread.join(10)
    return ff.tick(world, now, fetchers=_fetchers(), geocode=lambda town, state: [39.76, -84.19])


def test_a_run_reads_on_its_thread_and_strong_finds_are_offered_once_naming_their_source(world):
    assert ff.area_of(world)["state"] == "OH" and ff.area_of(world)["town"] == "Springfield"
    new = _run(world)
    names = {f.name for f in new}
    assert "Ohio Renaissance Festival" in names and "The Flea Arts & Craft Fair" in names
    assert "Lakeside Art Fair" not in names  # Oregon: not his state
    riverside = world.festivals.find("riverside arts crafts festival")
    assert riverside.distance is not None  # located by its town
    offered = world.communication.offered
    assert offered and all(c.topic == ff.TOPIC_FIND for c in offered)
    assert all(" From " in c.message for c in offered)
    faire = next(c for c in offered if "Renaissance" in c.title)
    assert "fantasy goods" in faire.message and "dates not listed" in faire.message
    count = len(offered)
    ff.tick(world, NOW, fetchers=_fetchers())
    assert len(world.communication.offered) == count  # never offered twice, and not read again the same day


def test_it_stays_off_until_he_switches_it_on(world):
    person_settings.put(world, "festival.on", False)
    assert ff.tick(world, NOW, fetchers=_fetchers()) == []
    assert ff.say(world, "find festivals near me").startswith("The festival finder is off")


def test_deadlines_are_told_fourteen_and_three_days_ahead_on_interested_ones(world):
    _run(world)
    riverside = world.festivals.find("riverside arts crafts festival")
    do(world, "festival.interested", festival_id=riverside.festival_id)
    gate = world.communication
    gate.offered.clear()
    ff.tick(world, datetime(2026, 12, 10, 9), fetchers=_fetchers())  # 10 days ahead: the 14-day note
    [note] = [c for c in gate.offered if c.topic == ff.TOPIC_DEADLINE]
    assert "close in 10 days (2026-12-20)" in note.message and "EntryThingy" in note.message
    assert "https://app.entrythingy.com/calls/public/1/" in note.message
    ff.tick(world, datetime(2026, 12, 12, 9), fetchers=_fetchers())
    assert len([c for c in gate.offered if c.topic == ff.TOPIC_DEADLINE]) == 1  # the 14-day note once
    ff.tick(world, datetime(2026, 12, 17, 9), fetchers=_fetchers())
    last = [c for c in gate.offered if c.topic == ff.TOPIC_DEADLINE]
    assert len(last) == 2 and "close in 3 days" in last[1].message
    said = ff.say(world, "any vendor deadlines coming up?", today=date(2026, 12, 17))
    assert said.startswith("Vendor deadlines coming up: Riverside") and "you marked it interested" in said


def test_asking_for_ren_faires_near_me_lists_the_best_with_their_source(world):
    _run(world)
    said = ff.say(world, "find ren faires near me", today=TODAY)
    assert said.startswith("The best ren faires within 100 miles")
    assert "Ohio Renaissance Festival (ren faire): dates not listed, Waynesville, OH" in said
    assert "(from Renaissance Faire Homepage (directory))" in said
    assert "Pirates" not in said  # Nevada: far beyond his radius


# ------------------------------------------------------------------ the actions


def test_applying_makes_the_events_vendor_rules_an_unverified_obligation(world):
    _run(world)
    show = world.festivals.find("springfield christmas gift")
    do(world, "festival.applied", festival_id=show.festival_id)
    show = world.festivals.get(show.festival_id)
    assert show.status == "applied" and show.obligation_id
    rules = world.obligations.get(show.obligation_id)
    assert rules.title == "Vendor rules: 2026 Springfield Christmas Gift and Decor Show"
    assert (rules.status, rules.starter_id, rules.due_date, rules.fee) == ("to verify", "event_vendor",
                                                                            "2026-12-11", 85.0)
    assert "found on FairsAndFestivals.net" in rules.notes


def test_accepting_puts_each_day_on_the_calendar_and_plans_its_market_day(world):
    _run(world)
    show = world.festivals.find("springfield christmas gift")
    do(world, "festival.accepted", festival_id=show.festival_id)
    show = world.festivals.get(show.festival_id)
    assert show.status == "accepted" and len(show.calendar_ids) == 3
    days = [world.calendar.get_event(i) for i in show.calendar_ids]
    assert [e.date for e in days] == ["2026-12-11", "2026-12-12", "2026-12-13"]
    assert days[0].title == "Vending: 2026 Springfield Christmas Gift and Decor Show (day 1 of 3)"
    market = world.business.get_market(show.market_id)
    assert (market.status, market.place, market.date) == ("planned", "Springfield Christmas Gift and Decor Show",
                                                          "2026-12-11")
    assert world.business.open_market() is None  # planned isn't open: today's sales aren't its
    world.communication.offered.clear()
    ff.tick(world, datetime(2026, 12, 11, 7), fetchers=_fetchers())
    assert [c.topic for c in world.communication.offered if c.topic == ff.TOPIC_DAY] == [ff.TOPIC_DAY]
    do(world, "festival.open_day", festival_id=show.festival_id)
    assert world.business.open_market().market_id == show.market_id


def test_dismissing_the_radius_and_a_shared_link(world):
    _run(world)
    flea = world.festivals.find("flea arts craft fair")
    do(world, "festival.dismiss", festival_id=flea.festival_id)
    assert world.festivals.get(flea.festival_id).status == "not_for_me"
    do(world, "festival.dismiss", festival_id=flea.festival_id, declined="yes")
    assert world.festivals.get(flea.festival_id).status == "declined"
    do(world, "festival.radius", miles="45")
    assert ff.area_of(world)["radius"] == 45.0
    from core.actions import ActionError

    with pytest.raises(ActionError, match="from 1 to"):
        world.actions.propose(world, "festival.radius", {"miles": "0"})
    do(world, "festival.add", link="https://www.facebook.com/events/123/", name="Winter Solstice Faire",
       date="2027-12-18")
    shared = world.festivals.find("winter solstice faire")
    assert shared.source_name == "Shared by you" and shared.start == "2027-12-18" and shared.kind == "ren faire"
    assert shared.link == "https://www.facebook.com/events/123/" and shared.distance is None


def test_a_shared_page_that_can_be_read_is_read(world):
    def page(url):
        assert url == "https://example.org/show"
        return EVENTBRITE

    f = ff.add_shared(world, "https://example.org/show", get_text=page)
    assert f.name == "The Flea Arts & Craft Fair" and f.fee == 40.0 and f.distance == 0.6

    def blocked(url):
        raise SourceRefused("403")

    with pytest.raises(ValueError, match="tell me the event's name"):
        ff.add_shared(world, "https://www.facebook.com/events/9/", get_text=blocked)
