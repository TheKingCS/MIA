"""The trend radar (core/maker_trends.py): the seasons that sell his kinds of goods with their dates and lead times
(general knowledge, said as general), matched to his own recipes and products, and a World Intelligence watch only
proposed, with his chosen words, as a card for his yes."""

from datetime import date, datetime

from core import maker_trends as mt
from tests.maker_world import maker  # noqa: F401  (the fixture)


def test_the_season_dates_are_worked_out():
    assert mt.easter(2027) == date(2027, 3, 28) and mt.easter(2026) == date(2026, 4, 5)
    assert mt.nth_weekday(2027, 5, 6, 2) == date(2027, 5, 9)  # Mother's Day
    assert mt.nth_weekday(2026, 11, 3, 4) == date(2026, 11, 26)  # Thanksgiving
    names = [s["name"] for s in mt.upcoming(date(2026, 12, 9))]
    assert names[0] == "The winter holidays" and "Halloween" not in names
    ahead = mt.upcoming(date(2027, 8, 1))
    halloween = next(s for s in ahead if s["name"] == "Halloween")
    assert halloween["start_making"] == date(2027, 9, 1)


def test_his_goods_meet_the_seasons_and_a_watch_is_only_proposed(maker, monkeypatch):  # noqa: F811
    w = maker
    w.craft_recipes.add_recipe("Dragon wand", category="fantasy")
    w.products.add_product("Walnut spoon")
    found = mt.for_his_goods(w, date(2027, 8, 20))
    halloween = next(s for s in found if s["name"] == "Halloween")
    assert halloween["goods"] == ["Dragon wand"]
    assert mt.watch_ideas(halloween) == ["halloween dragon wand"]
    said = mt.say(w, "what should I make for the season?", date(2027, 8, 20))
    assert "Halloween (Oct 31): start making by Sep 01: Dragon wand" in said and "Generally" in said
    [c] = mt.offer(w, datetime(2027, 8, 20, 9))
    assert c.topic == "maker_trend_season" and "Halloween" in c.title
    seen = {}

    class Card:
        summary = "Watch for “halloween dragon wand” in every source, every 6 hours"

    def propose(context, kind, params, proposed_by="person", hold=False):
        seen.update(kind=kind, params=params, by=proposed_by)
        return Card()

    monkeypatch.setattr(w.actions, "propose", propose)
    assert mt.propose_watch(w, "halloween dragon wand").endswith("waiting for your yes.")
    assert seen == {"kind": "world_watch.add", "params": {"words": "halloween dragon wand",
                                                          "name": "Trend: halloween dragon wand"}, "by": "mia"}
