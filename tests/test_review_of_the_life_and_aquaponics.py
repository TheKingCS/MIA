"""
tests.test_review_of_the_life_and_aquaponics
==============================================

A fresh review of the life and aquaponics rounds (2026-12-02) found: a 24 inch deep tank read as 24 feet; "a 12 oz
steak" as one whole one; coffee matched to a soymilk coffee, a hamburger to McDonald's, 80/20 ground beef to the 93%
lean and a cup of rice to the dry grain; "tomorrow", "Sarah" or "cooked" after a calorie question merged into
nonsense; a coop's ammonia, a well's nitrate, a pool's water, pond koi and aquarium fish sent to the aquaponics
lessons; a garden grow bed and a stock tank given fish; an appointment already past today, or a daily alarm, said as
the next one. Each is checked here.
"""

from __future__ import annotations

from datetime import date, datetime
from types import SimpleNamespace as N

import pytest

from core import assistant_turn, calendar_move, food_table, lesson_answer, more_sums, nutrition_said
from core.follow_through import merged


def test_a_tank_s_depth_in_inches_and_a_rate_per_gallon():
    """24 inch and 18 inches deep are inches; "a gallon" asks the rule."""
    assert more_sums.tank_numbers("how many gallons is a 4 by 8 by 24 inch tank?").startswith(
        "A 4 by 8 tank 2 ft deep holds about 479 gallons")
    assert more_sums.tank_numbers("how many gallons in a 4x8 tank 18 inches deep?").startswith(
        "A 4 by 8 tank 1.5 ft deep holds about 359 gallons")
    assert more_sums.fish_pond(None, "how many trout a gallon?").startswith("The rule of thumb")


@pytest.mark.skipif(not food_table.available(), reason="the food table isn't on this checkout")
def test_everyday_foods_matched_to_the_entry_meant():
    """A 12 oz steak by its size; coffee brewed; 80/20 ground beef; a cup of rice cooked; a dish and plain beans
    asked about rather than guessed; a branded match refused unless he named it."""
    assert nutrition_said.say(None, "how many calories in a 12 oz steak?").startswith("12 oz steak (about 340 g")
    assert "about 2 calories" in nutrition_said.say(None, "how many calories in a cup of coffee?")
    assert "80% lean meat / 20% fat, raw" in nutrition_said.say(None, "how many calories in a pound of hamburger?")
    assert "white, long-grain, regular, enriched, cooked" in nutrition_said.say(None, "how many calories in a cup "
                                                                                    "of rice?")
    assert nutrition_said.say(None, "how many calories in a cup of chili?").startswith("A chili depends on its recipe")
    assert nutrition_said.say(None, "how many calories in a cup of beans?").startswith("Which beans?")
    assert "McDONALD'S, BIG MAC" in nutrition_said.say(None, "how many calories in a big mac?")


def test_a_calorie_follow_up_takes_only_an_amount_of_a_food():
    """A pound of potatoes yes; tomorrow, a name, cooked or a day's protein never."""
    assert merged("how many calories in a dozen eggs?", "a pound of potatoes") == \
        "how many calories in a pound of potatoes?"
    for prev, x in (("how many calories in a dozen eggs?", "tomorrow"), ("how many calories in a dozen eggs?", "Sarah"),
                    ("how many calories in a dozen eggs?", "cooked"),
                    ("how much protein should I eat in a day?", "fat")):
        assert merged(prev, x) is None, (prev, x)


def test_the_aquaponics_lessons_keep_to_aquaponics():
    """A coop's ammonia, a well, a pool, pond koi and an aquarium stay off them; a fish tank's ammonia reaches them."""
    for words in ("how do I get rid of the ammonia smell in the chicken coop?", "how do I test the water in my well?",
                  "how often should we test the water in the pool?", "what's the nitrate in my well water?",
                  "how much should I feed the koi in my pond?", "how many fish can I keep in my aquarium tank?"):
        assert lesson_answer.find(words) is None, words
    assert lesson_answer.find("what ammonia level should my fish tank have?") == ("greenhouse", "cycle")
    for words in ("how big should my grow beds be for tomatoes?", "how many gallons in a 2 x 4 x 6 stock tank?"):
        assert assistant_turn._own_tool_for(N(), words) is None, words


def test_the_next_appointment_is_still_ahead_and_never_a_daily_alarm():
    """At 3 pm a 9 am vet visit is past; a daily wake-up alarm never counts. Its day and time are said in words since sweep 280."""
    events = [N(title="Wake Up", date="2026-01-01", time="06:00", recurrence="daily"),
              N(title="Vet", date="2026-12-02", time="09:00", recurrence=None),
              N(title="Feed store", date="2026-12-03", time="", recurrence=None)]
    assert calendar_move.listing(events, "when's my next appointment?", today=date(2026, 12, 2),
                                 now=datetime(2026, 12, 2, 15, 0)) == "Your next one: 'Feed store' is tomorrow (Thursday, Dec 3)."
    assert calendar_move.listing(events, "when's my next appointment?", today=date(2026, 12, 2),
                                 now=datetime(2026, 12, 2, 8, 0)) == "Your next one: 'Vet' is today (Wednesday, Dec 2) at 9 AM."
