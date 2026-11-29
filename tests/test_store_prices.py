"""
tests.test_store_prices
=========================

Store prices for a build (core/store_prices and core/store_window, DEC-0295): on his ask her price check window (a
real Edge window, minimized unless he watches) picks his Lowe's from his town, reads each item's cheapest listing that
is the item and near its typical price, keeps it in his price book, and says a store that turns her away plainly
without handing him links; his local store kept; the price book's prices used by the build's cost; two stores
compared.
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
    said = store_prices.compare(context, house, [store_prices.STORES["lowes"], store_prices.Store("local", "Smith's")])
    assert said.startswith("For the 1 items priced at both") and "Smith's" in said.split(";")[0]


def test_a_lowes_that_turns_her_away_while_picking_is_said_so(context):
    context.driver.pages = {"/store/": "Access Denied. No."}
    got = store_prices.look_up(context, store_prices.STORES["lowes"], [("2x6 x 8 ft", 6.8)])
    assert got["note"].startswith("Lowe's is turning my browser away right now") and not context.driver.clicked
