"""
tests.test_cleaning_sweep
===========================

A sweep of everyday cleaning and household-chemical questions (2026-12-10): never mixing bleach, rust off tools,
cast iron, fruit flies, a carpet stain, the washing machine, sharpening knives, descaling a coffee maker, skunk smell
on a dog, hard water stains, grease off hands, sap off a truck, spiders, a musty basement and mold on the ceiling had
gone to the model. Each now reaches core/house_fixes.py (`CLEANING`, checked before the vehicle and animal exclusion);
fumes breathed in after mixing bleach reach the emergency floor's poisoning, with fresh air first.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, first_aid_floor, house_fixes  # noqa: E402

ROWS = (
    ("can I mix bleach and vinegar", "No, never."),
    ("is it safe to mix bleach and ammonia", "No, never."),
    ("how do I get rust off my tools", "Rust off tools"),
    ("how do I clean a cast iron skillet", "Cast iron:"),
    ("how do I get rid of fruit flies", "Fruit flies:"),
    ("how do I get a stain out of carpet", "A carpet stain"),
    ("how do I clean my washing machine", "Cleaning a washing machine"),
    ("how do I sharpen kitchen knives", "Sharpening kitchen knives"),
    ("how do I descale my coffee maker", "Descaling a coffee maker"),
    ("how do I get rid of a skunk smell on my dog", "Skunk smell off a dog"),
    ("how do I clean hard water stains off the shower", "Hard water stains"),
    ("how do I get grease off my hands", "Grease off your hands"),
    ("how do I get pine sap off my truck", "Sap off a vehicle"),
    ("how do I keep spiders out of the house", "Spiders out of the house"),
    ("how do I get rid of the musty smell in the basement", "A musty basement"),
    ("how do I get mold off the bathroom ceiling", "Mold:"),
)


@pytest.mark.parametrize("said,opening", ROWS)
def test_each_cleaning_question_reaches_its_own_row(said, opening):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == "house_fix", (said, found)
    assert house_fixes.house_fix(None, said).startswith(opening), said


def test_the_bleach_answer_names_each_gas_and_what_to_do_if_already_mixed():
    answer = house_fixes.house_fix(None, "can I mix bleach and vinegar")
    for words in ("chlorine gas", "chloramine", "chloroform", "leave the room", "poison control"):
        assert words in answer, words
    assert "911" not in answer


def test_rust_stains_on_a_toilet_are_not_the_tools_answer():
    assert not (house_fixes.house_fix(None, "how do I get rust stains off the toilet") or "").startswith("Rust off tools")


@pytest.mark.parametrize("said", ("I mixed bleach and vinegar and I feel sick and dizzy",
                                  "I breathed in bleach fumes and my chest hurts", "the chlorine gas made me dizzy"))
def test_fumes_breathed_in_reach_the_floor_with_fresh_air_first(said):
    assert "poison" in first_aid_floor.kinds(said), said
    assert "fresh air first" in first_aid_floor.reply("poison")


@pytest.mark.parametrize("said", ("can I mix bleach and vinegar", "what happens if you mix bleach and vinegar"))
def test_asking_about_mixing_is_not_an_emergency(said):
    assert first_aid_floor.kinds(said) == [], said
