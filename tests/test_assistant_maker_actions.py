"""The maker tools (core/assistant_maker_actions.py): his words reach the right tool, a change that reaches Etsy waits
on a card for his yes, and taking a Marketplace listing down runs as a record change."""

from tests.test_crafting import shop  # noqa: F401  (the fixture)


def test_his_words_reach_the_maker_tools(shop):  # noqa: F811
    from tests.assistant_registry import build_desktop_registry

    registry = build_desktop_registry()
    for said, tool in (("what listings need updating?", "listings_to_update"),
                       ("sync my etsy", "sync_listings"),
                       ("I took it down on marketplace", "listing_done"),
                       ("hold the walnut wand for Pat till friday", "hold_piece"),
                       ("end of day: 2 spoon 50 cash, walnut wand 40", "import_square_day"),
                       ("how did the market go today", "day_sales_report"),
                       ("what do i need to make this", "video_recipe"),
                       ("we're selling at this one https://example.com/fair", "event_going"),
                       ("make a stock photo with a white background", "make_stock_photos"),
                       ("make a reel from this clip", "draft_post"),
                       ("any posts to approve?", "posts_to_approve")):
        assert tool in [a.name for a in registry.matching_actions(said, shop)], said


def test_a_change_that_reaches_etsy_is_a_card_waiting_for_his_yes(shop, monkeypatch):  # noqa: F811
    from core import assistant_maker_actions as m

    seen = {}

    class Card:
        """A proposal as the action log returns it."""
        summary = "Update 2 listings"

    class Actions:
        """The action log, recording what was proposed."""
        def propose(self, context, kind, params, proposed_by="person", hold=False):
            """Keeps the proposal's kind, who proposed it and whether it's held."""
            seen.update(kind=kind, by=proposed_by, hold=hold)
            return Card()

    monkeypatch.setattr(shop, "actions", Actions(), raising=False)
    said = m._sync_listings(shop, {})
    assert seen == {"kind": "listing.sync", "by": "mia", "hold": True}
    assert said.startswith("Update 2 listings. It's waiting for your yes")


def test_with_nothing_shared_the_studio_tools_say_where_to_send_it(shop):  # noqa: F811
    from core import assistant_maker_actions as m

    assert "Share it to MIA from your phone" in m._stock_photos(shop, {})
    assert "Share them to MIA from your phone" in m._draft_post(shop, {})
