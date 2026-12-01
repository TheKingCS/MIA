"""
tests.test_garden_facts
=========================

Planting depth, honey ready and canned food's life in code (core/garden_facts.py; a stubbed sweep, 2026-12-01: each
went to the model), and a fence post is never a seed's depth.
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
                        ("how long do canned goods last?", "canned_life"),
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
