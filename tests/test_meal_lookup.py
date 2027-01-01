"""
tests.test_meal_lookup
========================

A meal out said in his words (core/meal_lookup.py; Zac, 2026-12-30): read into its items, each one's nutrition from
what he logged before, his own search engine (stood in for here: no test goes online) or the built-in table, checked in
code, logged as one undoable action, and shown in the Kitchen's Meal Log. Made-up numbers only (DEC-0002).
"""

from __future__ import annotations

import json
from datetime import datetime

import pytest

from core import assistant_turn, meal_lookup as ml, meals_said
from core.actions import ActionCenter, ActionError
from core.food_table import Food
from core.online_lookup import LookupUnavailable
from core.web_screens import kitchen_page
from tests.engine_world import build_world

NOW = datetime(2026, 12, 30, 12, 30)
SAID = "I ordered the 6 tenders meal with fried okra, hashbrown casserole, and dumplings from cracker barrel"


@pytest.fixture
def world(tmp_path, monkeypatch):
    """The test household with an action center."""
    context = build_world(tmp_path, monkeypatch)
    context.actions = ActionCenter()
    return context


def no_engine(context, words):
    """A search engine that isn't running."""
    raise LookupUnavailable("My search engine isn't answering.")


def test_his_words_are_read_into_the_place_the_meal_and_each_thing_eaten():
    assert ml.meal_out(SAID, NOW) == {
        "place": "Cracker Barrel", "meal": "lunch", "date": "2026-12-30",
        "items": [{"name": "tenders", "count": 6}, {"name": "fried okra", "count": 1},
                  {"name": "hashbrown casserole", "count": 1}, {"name": "dumplings", "count": 1}]}
    last = ml.meal_out("had a baconator and a large fries from wendys for lunch yesterday", NOW)
    assert (last["place"], last["meal"], last["date"]) == ("Wendy's", "lunch", "2026-12-29")
    assert [i["name"] for i in last["items"]] == ["baconator", "large fries"]
    assert ml.meal_out("ate a 12 piece nuggets from chick fil a", NOW)["items"] == [{"name": "nuggets", "count": 12}]
    assert ml.items_of("mac and cheese and a burger with cheese") == [
        {"name": "mac and cheese", "count": 1}, {"name": "burger with cheese", "count": 1}]
    assert ml.items_of("12 oz steak") == [{"name": "12 oz steak", "count": 1}]


@pytest.mark.parametrize("words", [
    "I had a meeting at Panera", "I ordered a saw from Lowe's", "I had lunch at Cracker Barrel", "I got a job at Subway",
    "I got sick at Chipotle", "what did I have from Wendy's?", "I got a gift card from Starbucks",
    "had a burger from wendys for lunch, about 700 calories"])
def test_words_that_are_not_a_meal_to_look_up_are_left_alone(words):
    assert ml.meal_out(words, NOW) is None


def test_the_turn_sends_a_meal_out_to_the_tool_and_nothing_else():
    assert assistant_turn._own_tool_for(None, SAID)[0] == "log_meal_eaten"
    for words in ("I had a meeting at Panera", "I ordered a saw from Lowe's"):
        assert (assistant_turn._own_tool_for(None, words) or ("",))[0] != "log_meal_eaten"


def test_a_number_is_kept_only_when_its_result_bears_it_out():
    okra = {"name": "fried okra", "count": 1}
    results = [{"title": "Cracker Barrel Fried Okra", "source": "example.com", "url": "https://example.com/okra",
                "snippet": "1 serving: 250 calories, 4 g protein, 28 g carbs, 14 g fat."}]
    row = {"food": 1, "result": 1, "pieces": None, "kcal": 250, "protein_g": 4, "carbs_g": 28, "fat_g": 14}
    good = ml.checked(row, okra, "Cracker Barrel", results)
    assert (good["kcal"], good["protein_g"], good["from"]) == (250, 4, "example.com, one serving")
    assert ml.checked({**row, "kcal": 25}, okra, "Cracker Barrel", results) is None  # 25 isn't 250
    assert ml.checked({**row, "protein_g": 9}, okra, "Cracker Barrel", results)["protein_g"] is None  # not written there
    assert ml.checked(row, okra, "Bob Evans", results) is None
    assert ml.checked(row, {"name": "coleslaw", "count": 1}, "Cracker Barrel", results) is None
    assert ml.checked({**row, "result": 0}, okra, "Cracker Barrel", results) is None
    odd = [{**results[0], "snippet": "250 calories, 40 g protein, 28 g carbs, 14 g fat"}]
    assert ml.checked({**row, "protein_g": 40}, okra, "Cracker Barrel", odd) is None  # they don't add up


def test_numbers_for_pieces_are_scaled_to_how_many_he_had():
    results = [{"title": "Cracker Barrel tenders", "source": "example.com", "snippet": "4 tenders: 400 calories, 40 g protein"}]
    row = {"food": 1, "result": 1, "pieces": 4, "kcal": 400, "protein_g": 40}
    found = ml.checked(row, {"name": "tenders", "count": 6}, "Cracker Barrel", results)
    assert (found["kcal"], found["protein_g"], found["from"]) == (600, 60, "example.com, 6 of them")


def test_a_whole_platter_s_calories_are_never_the_side_s():
    results = [{"title": "Cracker Barrel", "source": "example.com", "snippet": "Chicken n Dumplins platter 1140 calories"}]
    row = {"food": 1, "result": 1, "kcal": 1140}
    assert ml.checked(row, {"name": "dumplings", "count": 1}, "Cracker Barrel", results) is None
    assert ml.checked(row, {"name": "dumplins platter", "count": 1}, "Cracker Barrel", results)["kcal"] == 1140


def test_answers_that_disagree_are_no_answer():
    grilled, fried = ({"kcal": k, "protein_g": 30, "carbs_g": None, "fat_g": None, "from": "x"} for k in (140, 780))
    assert ml.one_of([grilled, fried]) is None and ml.one_of([]) is None
    assert ml.one_of([{**fried, "protein_g": None}, {**fried, "kcal": 760}])["protein_g"] == 30


def test_two_of_something_are_two_servings_and_six_pieces_are_one():
    foods = [Food("1", "McDONALD'S, Hash Brown", "", {"kcal": 270.0}, {"serving 1 patty": 50.0})]
    assert ml.from_table("McDonald's", {"name": "hash browns", "count": 2}, foods)["kcal"] == 270
    assert ml._servings(6) == (1, "one serving")


def test_the_table_is_that_restaurant_s_own_row_by_the_piece():
    foods = [Food("1", "CRACKER BARREL, chicken tenderloin platter, fried", "", {"kcal": 300.0, "protein_g": 20.0}, {"serving": 200.0}),
             Food("2", "CRACKER BARREL, chicken tenderloin platter, fried, from kid's menu", "", {"kcal": 310.0}, {"piece": 40.0}),
             Food("3", "DENNY'S, chicken tenders", "", {"kcal": 100.0}, {"serving": 100.0})]
    six = ml.from_table("Cracker Barrel", {"name": "tenders", "count": 6}, foods)
    assert (six["kcal"], six["protein_g"]) == (720, 48) and "estimate" in six["from"]
    assert ml.from_table("Cracker Barrel", {"name": "fried okra", "count": 1}, foods) is None


def test_looked_up_logged_and_said_back_with_one_undo(world):
    asked = []

    def search(context, words):
        """Stands in for his search engine: one page about okra, nothing on the rest."""
        asked.append(words)
        return {"results": [{"title": "Cracker Barrel Fried Okra", "source": "example.com", "url": "https://example.com/okra",
                             "snippet": "250 calories"}] if "okra" in words else []}

    answer = json.dumps({"foods": [{"food": 2, "result": 1, "kcal": 250, "protein_g": 4}]})
    said = ml.log_out(world, SAID, NOW, search=search, ask=lambda messages: answer,
                      read=lambda url: "Fried okra 250 calories 4 g protein")
    assert asked[1] == "Cracker Barrel fried okra nutrition calories protein carbs fat"  # the food and the place only
    assert "Fried okra: 250 calories, 4 g protein (example.com, one serving)." in said
    assert "no numbers for the hashbrown casserole and dumplings, so those aren't counted" in said
    day = world.fitness.day_totals("2026-12-30")
    assert [e["name"] for e in day["entries"]] == ["6 tenders", "Fried okra", "Hashbrown casserole", "Dumplings"]
    assert {e["place"] for e in day["entries"]} == {"Cracker Barrel"} and day["entries"][3]["kcal"] is None


def test_with_no_search_engine_it_is_still_logged_and_says_why(world):
    said = ml.log_out(world, "I had fried okra from Cracker Barrel", NOW, search=no_engine)
    assert said.startswith("Logged lunch from Cracker Barrel.") and "My search engine isn't answering." in said
    assert world.fitness.food_on("2026-12-30")[0]["kcal"] is None


def test_his_own_numbers_are_put_in_and_used_the_next_time(world):
    ml.log_out(world, "I had 2 biscuits from Cracker Barrel", NOW, search=no_engine)
    entry = world.fitness.food_on("2026-12-30")[0]
    with pytest.raises(ActionError):
        world.actions.propose(world, "fitness.food_edit", {"entry_id": entry["id"]})
    card = world.actions.propose(world, "fitness.food_edit", {"entry_id": entry["id"], "kcal": "320", "protein_g": 8})
    assert world.actions.approve(world, card.proposal_id).status == "executed"
    said = ml.log_out(world, "I had 3 biscuits from Cracker Barrel", NOW, search=no_engine)
    assert "3 biscuits: 480 calories, 12 g protein (your numbers)." in said


def test_the_meal_log_shows_what_he_ate_and_the_screen_looks_up_without_logging(world):
    found = ml.for_screen(world, "6 tenders, fried okra", "Cracker Barrel", search=no_engine)
    assert [i["name"] for i in found["items"]] == ["tenders", "fried okra"] and found["problem"]
    assert world.fitness.food_entries() == []
    today = datetime.now().date()
    card = world.actions.propose(world, "fitness.meal", {"meal": "dinner", "place": "Cracker Barrel", "items": [
        {"name": "fried okra", "count": 1, "kcal": "", "protein_g": ""}, {"name": "tenders", "count": 6, "kcal": 600}]})
    assert card.summary == "Log dinner from Cracker Barrel: Fried okra (no numbers), 6 tenders (600 kcal)"
    world.actions.approve(world, card.proposal_id)
    eaten = kitchen_page(world, today)["eaten"]
    assert [(e["name"], e["kcal"], e["place"]) for e in eaten] == [("Fried okra", None, "Cracker Barrel"), ("6 tenders", 600, "Cracker Barrel")]


def test_the_tool_takes_a_meal_out_before_a_meal_at_home(monkeypatch):
    monkeypatch.setattr(ml, "log_out", lambda context, words: "looked up" if "Cracker" in words else None)
    assert meals_said._log_tool(None, {"question": "had okra from Cracker Barrel for lunch"}) == "looked up"
