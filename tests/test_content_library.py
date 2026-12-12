"""The content library (core/content_library.py, core/content_actions.py): photos and clips he adds, tagged to a craft,
shown as one folder per craft, made into stock photos and posts through the action contract."""

import pytest

from tests.test_crafting import do, shop  # noqa: F401  (the fixture)


def _jpeg() -> bytes:
    """A small real JPEG, as a phone would send."""
    import io

    from PIL import Image

    out = io.BytesIO()
    Image.new("RGB", (64, 48), (120, 90, 60)).save(out, "JPEG")
    return out.getvalue()


def test_an_added_photo_tagged_to_a_craft_shows_in_that_crafts_folder(shop):  # noqa: F811
    from core import content_library

    wand = shop.products.add_product("Walnut wand")
    lib = content_library.library_for(shop)
    item = lib.add_bytes("IMG_0001.jpg", _jpeg(), product_id=wand.product_id, note="on the bench")
    loose = lib.add_bytes("clip.mp4", b"not really a video", source="phone")

    found = content_library.folders(shop)
    assert found[0]["name"] == "Walnut wand" and found[0]["photos"] == 1 and found[0]["cover"]
    assert found[-1]["name"] == "Not tagged yet" and found[-1]["videos"] == 1

    inside = content_library.folder(shop, wand.product_id)
    assert [i["item_id"] for i in inside["items"]] == [item.item_id] and inside["items"][0]["note"] == "on the bench"
    assert content_library.folder(shop, "")["items"][0]["item_id"] == loose.item_id


def test_tagging_and_removing_are_actions_and_a_removed_item_can_come_back(shop):  # noqa: F811
    from core import content_library

    spoon = shop.products.add_product("Cherry spoon")
    lib = content_library.library_for(shop)
    item = lib.add_bytes("spoon.png", _jpeg())
    do(shop, "content.tag", item_id=item.item_id, product_id=spoon.product_id)
    assert content_library.folder(shop, spoon.product_id)["items"]

    do(shop, "content.remove", item_id=item.item_id)
    assert not content_library.folder(shop, spoon.product_id)["items"]
    do(shop, "content.restore", item_id=item.item_id)
    assert content_library.folder(shop, spoon.product_id)["items"]


def test_only_photos_and_videos_come_in_and_a_folder_serves_only_its_own_files(shop):  # noqa: F811
    from core import content_library

    lib = content_library.library_for(shop)
    with pytest.raises(ValueError):
        lib.add_bytes("notes.txt", b"hello")
    with pytest.raises(ValueError):
        lib.add_bytes("big.jpg", b"")
    item = lib.add_bytes("../../evil.jpg", _jpeg())
    assert item.name == "evil.jpg" and content_library.resolve(shop, item.item_id).is_file()
    with pytest.raises(ValueError):
        content_library.resolve(shop, item.item_id, "../products.json")


def test_editing_a_photo_for_selling_keeps_the_stock_photos_with_it(shop):  # noqa: F811
    from core import content_library

    wand = shop.products.add_product("Walnut wand")
    lib = content_library.library_for(shop)
    item = lib.add_bytes("wand.jpg", _jpeg(), product_id=wand.product_id)
    do(shop, "content.studio", item_id=item.item_id, background="keep")
    made = content_library.folder(shop, wand.product_id)["items"][0]["made"]
    assert any("square" in m["name"] for m in made)
    assert all(m["url"].startswith(f"/api/maker/content/file/{item.item_id}?path=") for m in made)


def test_a_post_needs_its_photos_tagged_to_a_craft(shop):  # noqa: F811
    from core import content_actions, content_library

    lib = content_library.library_for(shop)
    item = lib.add_bytes("x.jpg", _jpeg())
    with pytest.raises(ValueError, match="Tag them to a craft first"):
        content_actions._post_parts(shop, {"item_ids": item.item_id})


def test_she_says_what_content_each_craft_has(shop):  # noqa: F811
    """A craft's folder in a line, its counts in the right number ("1 photo, 0 clips"), and the untagged ones."""
    from core import content_library

    wand = shop.products.add_product("Walnut wand")
    lib = content_library.library_for(shop)
    assert "empty" in content_library.say(shop)
    lib.add_bytes("a.jpg", _jpeg(), product_id=wand.product_id)
    lib.add_bytes("b.jpg", _jpeg())
    said = content_library.say(shop)
    assert "Walnut wand (1 photo, 0 clips)" in said and "1 item isn't tagged" in said
    assert content_library.say(shop, "what do I have for the walnut wand?").startswith("Walnut wand: 1 photo, 0 clips")


def test_a_photo_shared_from_the_phone_is_filed_under_a_craft_and_leaves_the_inbox(shop, tmp_path):  # noqa: F811
    """A shared photo is filed in its craft's folder and leaves the Inbox; the card counts it in the right number."""
    from types import SimpleNamespace

    from core import content_library, maker_desk

    wand = shop.products.add_product("Walnut wand")
    folder = tmp_path / "inbox" / "i1"
    folder.mkdir(parents=True)
    (folder / "wand.jpg").write_bytes(_jpeg())
    item = SimpleNamespace(item_id="i1", files=["wand.jpg", "notes.txt"], received_at="2026-12-09T10:00", status="pending")

    class Inbox:
        """A stand-in Inbox with one shared photo."""
        def pending(self):
            """The items still waiting."""
            return [item] if item.status == "pending" else []

        def item_folder(self, item_id):
            """Where an item's files are."""
            return tmp_path / "inbox" / item_id

        def dismiss(self, item_id):
            """Takes it off the waiting list."""
            item.status = "dismissed"

        def _save(self):
            """Nothing to write."""

    shop.inbox = Inbox()
    marketing = next(t for t in maker_desk.desk(shop)["tabs"] if t["id"] == "marketing")
    assert marketing["content"]["shared"][0]["names"] == ["wand.jpg"]
    do(shop, "content.from_inbox", inbox_item_id="i1", product_id=wand.product_id)
    assert content_library.folder(shop, wand.product_id)["items"][0]["name"] == "wand.jpg"
    assert item.status == "dismissed" and item.filed_note == "Put in the content library."


def test_a_photo_shows_where_its_post_went_and_how_it_did(shop):  # noqa: F811
    from datetime import datetime

    from core import content_library, post_results
    from core.publish_queue import queue_for

    wand = shop.products.add_product("Walnut wand")
    lib = content_library.library_for(shop)
    item = lib.add_bytes("wand.jpg", _jpeg(), product_id=wand.product_id)
    q = queue_for(shop)
    post = q.add({"facebook": ["x.jpg"], "tiktok": ["x.mp4"]}, {"facebook": "Walnut wand", "tiktok": "Walnut wand"},
                 product_id=wand.product_id, product_name="Walnut wand")
    q.record(post.post_id, "facebook", result={"id": "1_2", "url": "https://facebook.com/1_2"})
    post_results.store_for(shop).keep(post.post_id, "facebook", {"reach": 120, "likes": 14}, datetime.now())
    lib.link_post([item.item_id], post.post_id)

    inside = content_library.folder(shop, wand.product_id)
    shown = inside["items"][0]
    assert shown["posted_on"] == ["Facebook Page"]
    facebook = next(p for p in shown["posts"][0]["platforms"] if p["platform"] == "facebook")
    assert facebook["url"] == "https://facebook.com/1_2" and facebook["numbers"] == {"reach": 120, "likes": 14}
    tiktok = next(p for p in shown["posts"][0]["platforms"] if p["platform"] == "tiktok")
    assert tiktok["no_numbers"] and tiktok["status"] != "posted"
    assert inside["totals"] == {"posted": 1, "where": ["Facebook Page"], "numbers": {"reach": 120, "likes": 14}}
    tile = content_library.folders(shop)[0]
    assert tile["posted_on"] == ["Facebook Page"] and tile["reach"] == 120
