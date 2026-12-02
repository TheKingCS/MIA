"""
tests.test_review_of_the_later_sweeps
=======================================

A fresh review of the day's later sweeps (2026-12-01) found these, each fixed: lye said to a tenth of a pound (14% too
much, a caustic bar) and an oil the calculator doesn't know left out; chicken as food sent to the chicken-feed lesson;
cooked meat's "rest" answered with a carcass's hanging days; "does" the verb read as a deer (a pig's hanging said as a
deer's); potato salad given the root cellar's months; a comma'd weight and an age misread; BTU conversions taken by the
firewood table; an outlet's volts read as the battery bank's; everyday batteries charged as a bank; "an 8 foot 2x4"'s
length lost; his own hens given typical laying; the shop's sales in his savings rate; his goals and paychecks
overridden by the savings arithmetic; a learning path's progress for any of its words.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import (assistant_turn, butchering, cut_yield, lesson_answer, power_picture, savings_goals, soap_said)


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_lye_to_the_gram_and_never_part_of_a_recipe():
    assert "0.26 lb (118.9 g) of lye" in soap_said.say(None, "how much lye for 2 lb lard soap?")
    assert soap_said.say(None, "how much lye for 24 oz lard and 8 oz shea butter?").startswith(
        "I can only work out olive, coconut, lard, tallow and castor, and shea butter changes the lye")


def test_meat_words_read_as_meant():
    assert butchering.animal_in("how much meat does a pig give?") == "hog"
    assert butchering._named(butchering.HANG, "how long does a pig hang?") == "pork"
    assert butchering.meat_yield(None, "how much meat from a 1,150 pound steer?").startswith("A 1,150 lb steer gives")
    assert butchering.meat_yield(None, "how much meat from a 6 month old pig?").startswith("A typical 250 lb hog")
    assert "34 to 40 F, in the fridge" in butchering.hang_time(None, "how long should I let a turkey hang?")


def test_routes_that_must_not_take_these():
    for words, wrong in (("how long should the beef rest?", "hang_time"),
                         ("how long can I keep potato salad?", "store_life"),
                         ("how long do green onions keep?", "store_life"),
                         ("how long does it take to charge AA batteries?", "battery_charge_time"),
                         ("how many eggs do my hens lay?", "lay_rate")):
        assert _route(words) != wrong, words
    for words in ("how do I know if chicken is safe to eat?", "how do I get my kids to eat chicken?",
                  "how do I keep cold chicken from drying out?"):
        assert lesson_answer.find(words) is None, words


def test_numbers_read_from_his_words():
    said = power_picture.charge_time(None, "how long to charge my 10 kWh batteries with a 30 amp charger on 120 volts "
                                           "and a 48 v bank?")
    assert "at 1,440 W in" in said
    assert cut_yield.sizes("how many 18 inch pieces from an 8 foot 2x4?")["board_in"] == 96.0


def test_his_goals_and_paydays_keep_their_own_answer():
    budget = E(all_savings_goals=lambda: [])
    assert savings_goals.save_for("how much should i save for a 3000 dollar tractor by june") is not None
    said = savings_goals.reply(E(budget=budget), "how much should I save each paycheck for the house, $20,000 by June "
                                                 "2028?")
    assert said is None or "a paycheck" in said or "savings goal" in said
