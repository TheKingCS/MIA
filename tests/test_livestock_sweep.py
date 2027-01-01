"""
tests.test_livestock_sweep
============================

A sweep of everyday livestock questions (2026-12-10): what an animal can eat ("can chickens eat potato peels?",
"can goats eat tomato plants?") and telling a broody hen had gone to the model. Each now reaches core/animal_facts.py
(`can_eat`, `BROODY`). A food the table doesn't have goes to the model, never to a gestation or feed figure that
happens to name the animal; and "kids" is never read as goats.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts, assistant_turn  # noqa: E402

REACHED = (
    ("can chickens eat potato peels", "Potato peels for chickens: cooked peels, yes"),
    ("can goats eat tomato plants", "Tomato plants for goats: no"),
    ("is chocolate bad for dogs", "Chocolate for dogs: no"),
    ("can I give grapes to my dog", "Grapes for dogs: no"),
    ("can chickens and goats eat avocado", "Avocado for chickens: no"),
    ("can my goats eat cherry leaves", "cyanide"),
    ("how do I tell if a hen is broody", "A broody hen"),
)


@pytest.mark.parametrize("said,words", REACHED)
def test_each_everyday_livestock_question_reaches_her_animal_facts(said, words):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == "animal_facts", (said, found)
    assert words in animal_facts.say(None, said), said


def test_every_animal_named_gets_its_own_verdict():
    said = animal_facts.can_eat("can chickens and goats eat avocado")
    assert "for chickens" in said and "for goats" in said


@pytest.mark.parametrize("said", ("can I give kiwi to my dog", "can goats eat pumpkin", "can I feed my pigs corn",
                                  "can my kids eat grapes", "can chickens eat cucumbers"))  # lettuce joined the table: sweep 541;
# bananas joined it in sweep 590, so kiwi stands in for a food it hasn't
def test_a_food_or_eater_the_table_doesnt_have_goes_to_the_model(said):
    """A food the table lacks (kiwi since sweep 590's bananas joined it) or an eater it lacks (kids) goes to the model."""
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is None or found[0] != "animal_facts", (said, found)


def test_how_much_to_feed_is_never_read_as_whether_it_may_eat_it():
    for said in ("how much should I feed my chickens a day", "how much hay does a goat eat a day"):
        assert animal_facts.can_eat(said) is None and not animal_facts._FOOD_ASKED.search(said), said
