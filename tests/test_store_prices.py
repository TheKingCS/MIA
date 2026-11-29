"""
tests.test_store_prices
=========================

Store prices for a build (core/store_prices and core/store_window, DEC-0295): on his ask her price check window (a
real Edge window, minimized unless he watches) picks his Lowe's from his town, reads each item's cheapest listing that
is the item and near its typical price, keeps it in his price book, and says a store that turns her away plainly
without handing him links; his local store kept; the price book's prices used by the build's cost; two stores
compared; and the Fable review's cases: no wrong price from a page (was, save, packs, per foot, another listing, a
review, treated or not, accessories), no setting changed by other words, nothing searched that isn't a build's item,
old and per-foot prices left out, and the store pick exact.
"""

from types import SimpleNamespace

import pytest

from core import build_calcs, build_cost, store_prices, store_window
from core.browser import Page
from core.browser_safety import Control
from core.price_book import PriceBook

LOWES_PAGE = """2x6x8 lumber at Lowes.com: Search Results
2-in x 6-in x 8-ft #2 Fir Kiln-Dried Lumber
$9.18
4.3
2-in x 6-in x 8-ft #2 Prime Southern Yellow Pine Kiln-Dried Lumber
$5.18
4.2
2-in x 6-in x 8-ft #2 and Better Cedar Deck Board Lumber
$34.98"""
NO_STORE_PAGE = "2-in x 6-in x 8-ft #2 Fir Kiln-Dried Lumber\nFind My Store\nfor pricing and availability"
BLOCKED_PAGE = "Access Denied\nYou don't have permission to access this server."


class _Driver:
    """A stand-in Edge: each address answers with the page its key gives; the Lowe's store page has its button."""

    def __init__(self, pages, links=()):
        """The pages by part of their address, and the links a directory lists."""
        self.pages, self.link_list, self.opened, self.clicked, self.closed = pages, list(links), [], [], False
        self.url = ""

    def open(self, url):
        """Goes to an address."""
        self.url = url
        self.opened.append(url)

    def snapshot(self):
        """The page for the address last opened."""
        text = next((t for k, t in self.pages.items() if k in self.url), "nothing here")
        controls = [Control(ref=1, role="button", name="Set as My Store")] if "/store/" in self.url else []
        return Page(self.url, text.splitlines()[0], text, controls)

    def links(self):
        """The directory's links."""
        return self.link_list

    def click(self, ref):
        """Presses a control."""
        self.clicked.append((self.url, ref))

    def close(self):
        """Closes it."""
        self.closed = True


@pytest.fixture
def context(tmp_path, monkeypatch):
    """A context with a price book, his settings in a dict (his town Alton, Illinois) and a stand-in Edge."""
    from core import person_settings

    kept = {"weather.place": {"name": "Alton, Illinois"}}
    monkeypatch.setattr(person_settings, "put", lambda c, k, v: kept.__setitem__(k, v))
    monkeypatch.setattr(person_settings, "get", lambda c, k, d=None: kept.get(k, d))
    ctx = SimpleNamespace(settings=kept)
    ctx.prices = PriceBook(ctx, data_dir=tmp_path)
    ctx.driver = _Driver({"lowes.com/search": LOWES_PAGE, "/store/": "Lowe's of Alton"},
                         ["https://www.lowes.com/store/IL-Alton/0591", "https://www.lowes.com/store/IL-Bradley/0118"])
    ctx.store_window_factory = lambda folder: ctx.driver
    return ctx


def test_matching_and_search_words():
    assert store_prices.canon("2x6 x 8 ft") == store_prices.canon("2x6x8") == "2x6x8"
    assert store_prices.canon("pressure-treated 2x6 x 16 ft") == "pt 2x6x16"
    assert store_prices.search_words("2x6 x 8 ft") == "2x6x8 lumber"
    assert store_prices.search_words("windows, about 3 x 4 ft") == "36 x 48 window"
    names = [n for n, _ in store_prices.biggest_items(None, build_calcs.house(24, 32))]
    assert not any(n.startswith(("concrete", "roof trusses", "siding")) for n in names) and len(names) == 8


def test_the_cheapest_listing_that_is_the_item_and_near_its_typical_price():
    assert store_prices.read_price(LOWES_PAGE, "2x6 x 8 ft", 6.8)[0] == 5.18  # never the cedar deck board
    assert store_prices.read_price(LOWES_PAGE, "2x10 x 12 ft", 18.6) is None
    assert store_prices.read_price(NO_STORE_PAGE, "2x6 x 8 ft", 6.8) is None


def test_the_first_lowes_check_picks_his_store_from_his_town_then_reads_and_keeps(context):
    got = store_prices.look_up(context, store_prices.STORES["lowes"], [("2x6 x 8 ft", 6.8)])
    assert got["note"] == "I set your Lowe's to Lowe's of Alton, IL, so the prices are that store's."
    assert context.driver.clicked == [("https://www.lowes.com/store/IL-Alton/0591", 1)] and context.driver.closed
    assert context.driver.opened[0] == "https://www.lowes.com/Lowes-Stores/Illinois/IL"
    assert got["found"][0]["price"] == 5.18 and context.prices.observations[0].how == "observed"
    said = store_prices.said_lookup(store_prices.STORES["lowes"], got, "2x6 x 8 ft")
    assert said.startswith("I set your Lowe's to Lowe's of Alton, IL") and "2x6 x 8 ft is $5.18" in said
    again = store_prices.look_up(context, store_prices.STORES["lowes"], [("2x6 x 8 ft", 6.8)])
    assert again["note"] == "" and not any("Lowes-Stores" in u for u in context.driver.opened[3:])
    found = build_cost.priced(build_calcs.house(24, 32), [], context.prices)
    assert found["store"] == 1 and found["stores"] == ["Lowe's"]


def test_a_town_with_no_lowes_is_asked_about_and_another_town_picked(context):
    context.settings["weather.place"] = {"name": "Nowhere, Illinois"}
    got = store_prices.look_up(context, store_prices.STORES["lowes"], [("2x6 x 8 ft", 6.8)])
    said = store_prices.said_lookup(store_prices.STORES["lowes"], got, "2x6 x 8 ft")
    assert said.startswith("There's no Lowe's listed in Nowhere, IL") and not got["found"]
    assert store_prices.reply(context, "my Lowe's is in Bradley").startswith("I set your Lowe's to Lowe's of Bradley, IL")


def test_a_store_that_turns_her_away_is_said_plainly_never_as_links(context):
    context.driver.pages = {"homedepot.com": BLOCKED_PAGE}
    got = store_prices.look_up(context, store_prices.STORES["homedepot"], [("2x6 x 8 ft", 6.8), ("2x4 x 8 ft", 4.4)])
    assert got["blocked"] and not got["found"] and len(context.driver.opened) == 1
    said = store_prices.said_lookup(store_prices.STORES["homedepot"], got, "the list")
    assert "turned my browser away" in said and "http" not in said


def test_watching_her_price_checks_is_his_toggle(context, monkeypatch):
    settings = {}
    context.config = SimpleNamespace(get=lambda k, d=None: settings.get(k, d), set=settings.__setitem__)
    assert store_window.mode(context) == "minimized"
    assert store_prices.reply(context, "let me watch her price checks").startswith("Her price checks will open where")
    assert store_window.mode(context) == "watch"
    assert store_prices.reply(context, "hide your price checks").startswith("Her price checks will run minimized")
    from core import actions

    kind = actions.ACTION_TYPES["browser.store_window"]
    assert kind.execute(context, {"watch": True}).startswith("Her price checks will open") and settings[
        store_window.MODE_KEY] == "watch"


def test_his_local_store_and_the_words(context):
    said = store_prices.reply(context, "my local hardware store is Ace on Main, acehardware.com")
    assert said.startswith("Kept: your local store is Ace on Main (acehardware.com)")
    local = store_prices.store_named(context, "my hardware store")
    assert local.name == "Ace on Main" and local.search.startswith("https://www.acehardware.com/search")
    one = store_prices.reply(context, "what does Lowe's charge for a 2x6x8?")
    assert "2x6x8 is $5.18" in one and "nothing ordered" in one
    assert store_prices.reply(context, "what's the weather at the lake") is None


def test_two_stores_compared_for_the_items_both_have(context):
    house = build_calcs.house(24, 32)
    context.prices.record("2x6 x 8 ft", "Lowe's", 7.48, how="observed")
    context.prices.record("2x6x8", "Smith's", 6.95)
    said = store_prices.compare(context, house, [store_prices.STORES["lowes"], store_prices.Store("local", "Smith's")],
                                look=False)
    assert said.startswith("For the 1 item priced at both") and "Smith's" in said.split(";")[0]


def test_a_lowes_that_turns_her_away_while_picking_is_said_so(context):
    context.driver.pages = {"/store/": "Access Denied. No."}
    got = store_prices.look_up(context, store_prices.STORES["lowes"], [("2x6 x 8 ft", 6.8)])
    assert got["note"].startswith("Lowe's is turning my browser away right now") and not context.driver.clicked


@pytest.mark.parametrize("page, item, typical, want", [
    ("2-in x 6-in x 8-ft Fir Lumber\nWas $8.98\n$5.18", "2x6 x 8 ft", 6.8, 5.18),
    ("2-in x 6-in x 8-ft Fir Lumber\nSave $3.00\n$5.18", "2x6 x 8 ft", 6.8, 5.18),
    ("2-in x 6-in x 8-ft Fir Lumber\nFind My Store\n2-in x 6-in x 10-ft Fir Lumber\n$7.98", "2x6 x 8 ft", 6.8, None),
    ("(2-Pack) 2-in x 6-in x 8-ft Fir Lumber\n$13.98", "2x6 x 8 ft", 6.8, None),
    ("2-in x 6-in x 8-ft Fir Lumber\n$2.40 /linear ft", "2x6 x 8 ft", 6.8, None),
    ("2-in x 6-in x 8-ft Fir Lumber\n$5\n.18", "2x6 x 8 ft", 6.8, None),
    ("Great for a 2x6x8 bench, sturdy\nI paid $4.00 for it", "2x6 x 8 ft", 6.8, None),
    ("2-in x 6-in x 8-ft Pressure Treated Lumber\n$4.10", "2x6 x 8 ft", 6.8, None),
    ("2-in x 6-in x 16-ft Kiln-Dried Lumber\n$12.98", "pressure-treated 2x6 x 16 ft", 18.4, None),
    ("Architectural Shingles Roofing Nails 1-1/4 in\n$14.98", "architectural shingles", 40.0, None),
    ("4x4x8 Treated Post Lumber\n$199.00", "4x4x8 post", None, None),
])
def test_the_reviews_pages_never_give_a_wrong_price(page, item, typical, want):
    found = store_prices.read_price(page, item, typical)
    assert (found[0] if found else None) == want, page


def test_matching_and_what_may_be_searched():
    assert store_prices.canon("cedar 2x6x8 deck board") == "cedar 2x6x8"
    assert store_prices.canon("2x6x8 untreated") == "2x6x8" and store_prices.canon("2 by 6 by 8") == "2x6x8"
    assert store_prices.searchable("2x6x8") and store_prices.searchable("1/2 in drywall")
    assert not store_prices.searchable("zac 123 main st ssn 123456789")
    assert not store_prices.searchable("my email is me@example.com")
    assert store_prices.typical_for("2x6x8") == store_prices.typical_for("2x6 x 8 ft") and \
        store_prices.typical_for("cedar 2x6x8 deck board") is None


@pytest.mark.parametrize("words", [
    "my store is closed", "my yard is a mess", "my local store is out of milk", "show the price checker",
    "open the price check for milk", "my lowes is in the middle of a remodel", "how much is 20 dollars at the bank",
    "how much is 1 bitcoin at the moment",
])
def test_words_that_arent_his_store_or_a_price_check_are_left_alone(context, words):
    store_prices.set_local(context, "The Hardware Store")
    before = dict(context.settings.get(store_prices.LOCAL_KEY) or {})
    assert store_prices.reply(context, words) is None, words
    assert context.settings.get(store_prices.LOCAL_KEY) == before


def test_more_ways_to_ask_and_every_store_named(context):
    for words in ("what does a 2x6x8 cost at Lowe's", "price a 2x6x8 at lowes", "how much are 2x6x8s at lowes"):
        assert "2x6x8 is $5.18" in (store_prices.reply(context, words) or ""), words
    context.driver.pages["homedepot.com"] = BLOCKED_PAGE
    both = store_prices.reply(context, "price a 2x6x8 at lowes and home depot")
    assert "2x6x8 is $5.18" in both and "The Home Depot turned my browser away" in both


def test_old_and_per_foot_prices_dont_count_and_store_names_match(context):
    from datetime import datetime, timedelta

    old = (datetime.now() - timedelta(days=80)).isoformat(timespec="seconds")
    context.prices.record("2x6x8", "Smith's", 5.0, at=old)
    context.prices.record("2x6x8", "Lowes", 9.0)
    context.prices.record("2x6x8", "Lowe's", 2.0, unit="per linear ft")
    assert build_cost.store_price("2x6 x 8 ft", context.prices) == (9.0, "Lowes")
    context.prices.record("cedar 2x6x8 deck board", "Lowe's", 34.98)
    assert build_cost.store_price("2x6 x 8 ft", context.prices) == (9.0, "Lowes")


def test_the_lowes_pick_is_exact_and_said_when_a_town_has_two(context):
    from core import store_window

    assert store_prices._split_town("Alton Illinois") == ("Alton", "illinois")
    context.settings["weather.place"] = {"name": "Alton, Illinois, United States"}
    assert store_window.town_and_state(context) == ("Alton", "IL")
    context.driver.link_list.append("https://www.lowes.com/store/IL-Alton/2200")
    got = store_prices.look_up(context, store_prices.STORES["lowes"], [("2x6 x 8 ft", 6.8)])
    assert "Alton has 2 Lowe's; I picked the first" in got["note"]
    page = Page("x", "x", "x", [Control(ref=7, role="button", name="Don't Set as My Store, Sign In Instead")])
    window = store_window.StoreWindow(context, lambda folder: SimpleNamespace(click=lambda ref: None))
    window.driver = SimpleNamespace(click=lambda ref: None)
    assert window.press(page, "Set as My Store") is False
