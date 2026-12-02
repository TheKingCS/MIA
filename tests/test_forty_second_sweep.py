"""
tests.test_forty_second_sweep
===============================

A sweep of animal care (2026-12-01): gestation and a due date from the breeding date, breeding age (a doe, goat or
rabbit, never guessed), litters, lifespans, hens to a rooster and when pullets lay (core/animal_facts.py); a bird's
hatch asked by the bird ("how long do ducks take to hatch?"), and the chicks' heat lamp to the brooder lesson; then
weaning, weights, space, a pig's feed, the coop's cleaning and worming goats by need.
"""

from __future__ import annotations

from datetime import date

from core import animal_facts, assistant_turn, lesson_answer

TODAY = date(2026, 12, 1)


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_gestation_and_a_due_date_from_the_breeding_date():
    """The days carried with their range; a date said is a due date and its window, last year's when it's ahead."""
    assert animal_facts.say(None, "how long are goats pregnant?", TODAY).startswith("A goat carries about 150 days")
    assert animal_facts.say(None, "my goat was bred on October 3, when is she due?", TODAY).startswith(
        "Bred October 3, she's due about March 2, 91 days from now (anywhere from February 25 to March 7).")
    assert animal_facts.say(None, "my sow was bred 9/1, when is she due?", TODAY).startswith(
        "Bred September 1, she's due about December 24, 23 days from now")
    assert animal_facts.bred_on("bred on December 20", TODAY) == date(2025, 12, 20)


def test_breeding_age_litters_lifespans_roosters_and_laying():
    """Each fact for the animal named; "my doe" gets both a goat's and a rabbit's; laying from 18 to 28 weeks."""
    said = animal_facts.say(None, "when can I breed my doe?", TODAY)
    assert said.startswith("A goat doe: breed her at 8 to 10 months") and "A rabbit doe: at 5 to 6 months" in said
    assert animal_facts.say(None, "when should I breed my gilt?", TODAY).startswith("Breed a pig at about 7 to 8 months")
    assert animal_facts.say(None, "how many piglets in a litter?", TODAY) == \
        "A pig usually has 8 to 12 piglets, a gilt's first litter smaller."
    assert animal_facts.say(None, "how long do chickens live?", TODAY).startswith("A chicken lives 5 to 10 years")
    assert animal_facts.say(None, "how many hens per rooster?", TODAY).startswith("About 8 to 12 hens to a rooster")
    assert animal_facts.say(None, "how old do pullets start laying?", TODAY).startswith(
        "Pullets start laying at about 18 to 28 weeks")
    assert animal_facts.say(None, "how long are llamas pregnant?", TODAY).startswith("Which animal?")


def test_the_routes_take_the_animal_questions_and_leave_others():
    """Each to its tool; "why aren't my hens laying?" stays its own; a dentist due isn't a breeding."""
    for words, name in (("how long are goats pregnant?", "animal_facts"),
                        ("how old do pullets start laying?", "animal_facts"),
                        ("how many hens per rooster?", "animal_facts"),
                        ("how many rabbits in a litter?", "animal_facts"),
                        ("my goat was bred on October 3, when is she due?", "animal_facts"),
                        ("how long do ducks take to hatch?", "hatch_days")):
        assert _route(words) == name, words
    assert _route("why aren't my hens laying?") != "animal_facts"
    assert _route("when is the dentist due?") is None
    assert lesson_answer.find("how long do chicks need a heat lamp?") == ("chickens", "brooder")


def test_the_rest_of_animal_care_weaning_weight_space_feed_coop_and_worms():
    """A calf or piglet weaned, a goat's weight, a rabbit's hutch, a pig's feed a day, the coop's cleaning, worming
    by need (FAMACHA and a fecal count, never by the calendar); a horse's weight it doesn't have stays the model's."""
    assert animal_facts.say(None, "how long does it take a calf to wean?", TODAY).startswith("A calf is weaned at 6 to 8")
    assert animal_facts.say(None, "when do I wean piglets?", TODAY).startswith("A piglet is weaned at 6 to 8 weeks")
    assert animal_facts.say(None, "how much does a goat weigh?", TODAY).startswith("Goats, grown: a standard dairy doe")
    assert animal_facts.say(None, "how much space do rabbits need?", TODAY).startswith(
        "A rabbit needs a cage or hutch of about 30 by 36 inches")
    assert animal_facts.say(None, "how much do pigs eat a day?", TODAY).startswith("A growing pig eats about 4 to 7 lb")
    assert "deep-litter" in animal_facts.say(None, "how often should I clean the coop?", TODAY)
    worms = animal_facts.say(None, "when should I worm my goats?", TODAY)
    assert worms.startswith("Worm goats by need, not by the calendar") and "FAMACHA" in worms
    assert animal_facts.say(None, "how much does a horse weigh?", TODAY).startswith("Which animal?")
    for words in ("how often should I clean the coop?", "when should I worm my goats?", "how much do pigs eat a day?",
                  "how much does a goat weigh?", "when do I wean piglets?"):
        assert _route(words) == "animal_facts", words
    assert _route("how often should I clean the gutters?") != "animal_facts"
