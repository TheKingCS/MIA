"""
tests.test_garden_facts
=========================

Planting depth, honey ready and canned food's life in code (core/garden_facts.py; a stubbed sweep, 2026-12-01: each
went to the model), and a fence post is never a seed's depth; then when to harvest, how many plants of a crop, how
often upkeep, and a wood stove's size; and the garden's year and this year's jars.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, garden_facts


def _route(words):
    """The own-tool route his words take through the gate (`_own_tool_for`), or None."""
    found = assistant_turn._own_tool_for(E(assistant_actions=None), words)
    return found[0] if found else None


def test_each_question_reaches_its_answer_and_a_fence_post_does_not():
    for words, name in (("how deep should I plant potatoes?", "planting_depth"),
                        ("how deep do I plant onion sets?", "planting_depth"),
                        ("how do I know when my honey is ready to harvest?", "honey_ready"),
                        # store-bought cans are kitchen_making's STORAGE (a food storage sweep, 2026-12-13)
                        ("how long do canned goods last?", "making_food"),
                        ("how long do my jars of beans keep?", "canned_life")):
        assert _route(words) == name, words
    assert _route("how deep should I plant a fence post?") != "planting_depth"


def test_the_depth_is_the_crop_s_and_the_rule_without_one():
    assert garden_facts.depth(None, "how deep should I plant potatoes?").startswith("Potatoes: 4 inches deep")
    assert "first true leaves" in garden_facts.depth(None, "how deep do I plant tomatoes?")
    assert garden_facts.depth(None, "how deep do I plant these?").startswith("Seeds go about two to three times")


def test_canned_life_says_the_rules_and_his_oldest_jar(monkeypatch):
    monkeypatch.setattr("core.canning_shelf.shelf", lambda items, today: [
        {"name": "Tomatoes, quarts, Nov 2025", "best_by": "2026-11-01", "state": "past"}])
    said = garden_facts.canned_life(E(kitchen=E(all_pantry_items=lambda: [])), "", date(2026, 12, 1))
    assert said.startswith("Home-canned: best within a year for quality")
    assert said.endswith("Your oldest on the shelf: Tomatoes, quarts, Nov 2025, past its best-by (2026-11-01): use "
                         "it first.")


def test_the_review_s_cases_canned_air_corn_stakes_and_two_crops():
    """The review (2026-12-01): canned air, jars of honey and the mason jars themselves aren't canned food; corn stakes
    and tomato cages aren't seeds; "peas and carrots" answers both."""
    for words in ("how long does the canned air last", "how long do jars of honey keep", "how long do mason jars last",
                  "how deep do I put the corn stakes", "how deep should I set the tomato cages"):
        assert _route(words) not in ("canned_life", "planting_depth"), words
    said = garden_facts.depth(None, "how deep do i plant peas and carrots")
    assert said.startswith("Peas: 1 to 1.5 inches. Carrots: 1/4 inch")


def test_harvest_plants_upkeep_and_a_stove_reach_their_answers_and_others_do_not():
    """A sweep with the plans checked (2026-12-01): "when do I harvest potatoes?", "how many tomato plants for a
    family of 4?", "how often should I change my oil?" and "what size wood stove do I need?" had gone to the model;
    "how often should I change my sheets?" and "how many plants for the porch?" still do."""
    from core import homestead_estimates, maintenance_said

    for words, name in (("when do I harvest potatoes?", "harvest_when"),
                        ("how many tomato plants for a family of 4?", "crop_plants_for"),
                        ("how often should I change my oil?", "maintenance_how_often"),
                        ("what size wood stove do I need for 1500 square feet?", "stove_size")):
        assert _route(words) == name, words
    for words in ("how often should I change my sheets?", "how many plants for the porch?"):
        assert _route(words) is None, words
    assert garden_facts.harvest_when(None, "when do I harvest potatoes?").startswith("Potatoes: about 90 days")
    context = E(config=E(get=lambda key, default=None: default), profiles=None)
    assert garden_facts.plants_for(context, "how many tomato plants for a family of 4?").startswith(
        "For 4 people for a year: about 36 tomato plants")
    assert maintenance_said.how_often(E(maintenance=None), "how often should I change my oil?").startswith(
        "Most cars and trucks today")
    assert homestead_estimates.stove_size(None, "for 1500 square feet").startswith(
        "For 1,500 square feet: about 37,500 to 60,000 BTU")


def test_the_review_s_cases_another_machine_s_oil_a_bed_s_plants_and_a_pie():
    """The review (2026-12-01): a lawn mower's oil is never the truck's (since 2026-12-02 its own small-engine interval,
    tires theirs), "for a 4x8 bed" isn't a household's plants, a pie isn't a pumpkin harvest, and roots are dug or
    pulled."""
    from core import maintenance_said

    assert maintenance_said.typical("how often should I change the oil in my lawn mower").startswith("A small four")
    assert maintenance_said.typical("how often should I rotate my tires?").startswith("Tires: rotated")
    for words in ("how many tomato plants do I need for a 4x8 bed", "how many basil plants do I need",
                  "how do I know when my pumpkin pie is ready", "when should I pull the beets out of the oven",
                  "what kind of wood stove should I get"):
        assert _route(words) is None, words
    assert "dig new potatoes" in garden_facts.harvest_when(None, "when do I harvest potatoes?")
    assert "pull when most tops have fallen over" in garden_facts.harvest_when(None, "when do I harvest onions?")


def test_the_garden_s_year_and_this_year_s_jars_reach_their_answers(monkeypatch):
    """A sweep (2026-12-01): "how much did the garden produce this year?" had the project picture and "how many jars
    did I can this year?" the model; now the harvest's year and the jars put up this year still on the shelf."""
    from core import assistant_turn, canning_shelf

    def first(words):
        """The first own-tool route his words take, or None."""
        return next((n for n, p, _ in assistant_turn._OWN_TOOLS if p.search(words)), None)

    assert first("how much did the garden produce this year?") == "harvest_this_year"
    assert first("how many jars did I can this year?") == "canned_this_year"
    monkeypatch.setattr(canning_shelf, "shelf", lambda items, today: [
        {"name": "Tomatoes, quarts, Aug 2026", "jars": 7, "put_up": "2026-08-10"},
        {"name": "Beans, quarts, Sep 2025", "jars": 3, "put_up": "2025-09-01"}])
    said = canning_shelf.this_year(E(kitchen=E(all_pantry_items=lambda: [])), date(2026, 12, 1))
    assert said.startswith("7 jars put up in 2026 still on the shelf, in 1 batch: Tomatoes, quarts, Aug 2026")


def test_whether_the_garden_pays_for_itself_is_its_harvest_worth():
    """A sweep (2026-12-01): "does the garden pay for itself?" had reached the "discussed" plan; it's the garden's year
    at his store prices, and the homestead's question stays the homestead's."""
    from core import assistant_turn

    def first(words):
        """The first own-tool route his words take, or None."""
        return next((n for n, p, _ in assistant_turn._OWN_TOOLS if p.search(words)), None)

    for words in ("does the garden pay for itself?", "is my garden worth it?", "how much did the garden save me?"):
        assert first(words) == "harvest_this_year", words
    assert first("is the homestead paying for itself?") == "homestead_paying"
