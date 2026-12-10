"""The Maker Desk (core/maker_desk.py): every tab in the work's order and the same shape, the one Needs You list on
Today, and the content library's folders and each channel (TikTok and Reddit among them) on Marketing;
his only business used when none is named (the phone's business app), several offered to pick; a missing part of the business never breaks it."""

from tests.test_crafting import shop  # noqa: F401  (the fixture)


def test_every_tab_is_there_in_order_and_shaped_the_same(shop):  # noqa: F811
    from core import maker_desk

    found = maker_desk.desk(shop)
    assert [t["id"] for t in found["tabs"]] == [i for i, _ in maker_desk.TABS]
    for t in found["tabs"]:
        assert len(t["numbers"]) == 3 and isinstance(t["attention"], list) and t["lists"] and t["ask"], t["id"]


def test_marketing_carries_the_craft_folders_the_crafts_to_tag_to_and_each_channel(shop):  # noqa: F811
    from core import content_library, maker_desk

    wand = shop.products.add_product("Walnut wand")
    content_library.library_for(shop).add_bytes("a.jpg", b"\xff\xd8 not decoded here", product_id=wand.product_id)
    marketing = next(t for t in maker_desk.desk(shop)["tabs"] if t["id"] == "marketing")
    assert marketing["content"]["crafts"] == [{"product_id": wand.product_id, "name": "Walnut wand"}]
    assert marketing["content"]["folders"][0]["photos"] == 1
    assert marketing["numbers"][0] == {"n": "1", "t": "Photos & Clips", "tone": ""}
    assert {c["name"] for c in marketing["connections"]} >= {"Etsy", "TikTok", "Reddit", "Marketplace", "Square"}


def test_a_listing_to_take_down_is_on_todays_needs_you_list(shop):  # noqa: F811
    from core import listing_sync, maker_desk

    book = listing_sync.book(shop)
    book.reminders.append({"reminder_id": "r1", "product_id": "p", "platform": "Marketplace",
                           "message": "Take the walnut wand off Marketplace", "status": "open"})
    today = maker_desk.desk(shop)["tabs"][0]
    assert today["lists"][0]["title"] == "Needs You"
    assert today["lists"][0]["rows"][0]["title"] == "Take the walnut wand off Marketplace"
    assert today["numbers"][2]["n"] == "1"


def test_with_no_business_named_his_only_one_is_used_and_several_are_offered(shop, monkeypatch):  # noqa: F811
    from types import SimpleNamespace

    from core import maker_desk

    one = [SimpleNamespace(entity_id="b1", name="The shop")]
    monkeypatch.setattr(shop, "budget", SimpleNamespace(all_business_entities=lambda: one), raising=False)
    asked = []
    monkeypatch.setattr("core.web_businesses.business_dashboard", lambda c, e, t=None: asked.append(e))
    got = maker_desk.desk(shop)
    assert got["id"] == "b1" and asked == ["b1"] and got["choose"] == []
    one.append(SimpleNamespace(entity_id="b2", name="Rentals"))
    got = maker_desk.desk(shop)
    assert got["id"] == "" and [c["id"] for c in got["choose"]] == ["b1", "b2"]
