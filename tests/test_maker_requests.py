"""The customer requests log (core/maker_requests.py): the same thing asked again adds up, three asks make it worth
making (said once through the gate), a matching recipe is linked, asks from engagement aren't doubled, and requests
close as made or dismissed."""

from datetime import datetime

from core import maker_requests as mr
from tests.maker_world import do, maker  # noqa: F401  (the fixture)


def test_his_words_become_one_thing_counted():
    assert mr.thing_in("someone asked for a dragon staff at the market today") == "dragon staff"
    assert mr.key_of("Dragon Staffs") == mr.key_of("a dragon staff") == "dragon staff"
    assert mr.key_of("glass") == "glass"  # a double s isn't a plural


def test_three_asks_make_it_worth_making(maker):  # noqa: F811
    w = maker
    w.craft_recipes.add_recipe("Dragon staff", price=120)
    first = do(w, "request.add", thing="someone asked for a dragon staff", who="Pat")
    assert first.status == "executed" and "1 ask" in first.result
    do(w, "request.add", thing="Dragon staffs")
    assert mr.offer(w, datetime(2026, 12, 9)) == []
    third = do(w, "request.add", thing="a dragon staff")
    assert "worth making" in third.result
    [r] = mr.ranked(w)
    assert len(r["asks"]) == 3 and r["recipe_id"] == w.craft_recipes.all_recipes()[0].recipe_id
    [c] = mr.offer(w, datetime(2026, 12, 9))
    assert c.topic == "maker_request_worth" and "you have the recipe" in c.message
    assert "Worth making" in mr.say(w)
    do(w, "request.made", request_id=r["id"])
    assert mr.ranked(w) == [] and mr.worth_making(w) == []


def test_asks_from_engagement_are_never_doubled(maker):  # noqa: F811
    items = [{"thing": "Mushroom stake", "who": "@fern", "source": "instagram", "date": "2026-12-01"},
             {"thing": "mushroom stakes", "who": "@moss", "source": "instagram", "date": "2026-12-02"}]
    assert mr.add_from(maker, items) == 2
    assert mr.add_from(maker, items) == 0
    [r] = mr.ranked(maker)
    assert len(r["asks"]) == 2 and r["asks"][0]["source"] == "instagram"
    p = do(maker, "request.dismiss", thing="mushroom stake")
    assert p.status == "executed" and mr.book(maker).items("requests")[0]["status"] == "dismissed"
