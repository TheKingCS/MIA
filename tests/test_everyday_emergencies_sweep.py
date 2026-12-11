"""
tests.test_everyday_emergencies_sweep
=======================================

Three sweeps of real emergencies said the everyday way (2026-12-10): the misses are on
tests/test_first_aid_floor_never_misses.py. This file holds what goes with them: the false alarms narrowed by their
exact words, a hurt never kept as something done (core/did_it.py had answered "I got bit by a black widow" with
"Noted"), and the three that are not an ambulance's (a panic attack, a rusty nail, a broken finger) answered in code.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, body_sums, did_it, first_aid_floor, fix_rules  # noqa: E402

QUIET = ("my phone won't respond", "my computer won't wake up", "my son won't answer me",
         "the bank won't respond to my emails", "I was in a car accident last year",
         "I feel like I'm going to pass out from boredom", "he broke his arm last year", "I got soap in my eye",
         "I get short of breath on the stairs, is that normal", "my blood sugar was 110 this morning", "my sugar is 95",
         "is my blood pressure of 120 over 80 good", "there's a bat in the barn",
         # beside the seventh sweep's words (2026-12-11)
         "my phone keeps passing out on me", "the baby is floppy eared puppy", "my foot is black from the mud",
         "my speech is jumbled when im tired", "water is spurting from the pipe",
         "the kids found grandpas pills in the drawer", "the saw kicked back but i was fine",
         "i hear voices in the attic", "the tractor rolled over the hill fine",
         "im 30 weeks pregnant and the baby is kicking", "my neck is stiff from sleeping",
         # beside the eighth sweep's words (2026-12-11)
         "the gaping hole in the fence", "we got lost in the woods last summer and it was cold", "he hit a deer last year",
         "a swarm of bees moved into the hive", "he dove into the shallow end", "my car crashed into a pole yesterday but im fine",
         "the baby is yellow in the photo", "i took a bunch of my vitamins", "he has a gun safe",
         "she is giving away her stuff before the move", "the dog is lost in the woods and its cold", "we were stuck in the heat all day at the fair",
         # every everyday sweep's sentences run through the floor (2026-12-10): these had raised alarms
         "I lit a fire in the wood stove", "should I start a fire in the woodstove tonight?",
         "For 5 lb (2268 g) of meat at 120 ppm nitrite", "Ammonia: Fish tank 0.25 ppm.",
         # beside the sixth sweep's words (2026-12-10)
         "please help my son with his homework", "emergency fund", "what goes in an emergency kit",
         "my computer crashed", "we crashed at my moms", "i crashed on the couch", "the cows are down in the field",
         "my dad is grey haired", "my dads hair is grey", "she cant talk right now", "she cant talk on the phone",
         "he hit his head on the shelf", "my hand is cut", "its my heart that wants this",
         "someone help my son learn to ride", "he crashed his bike yesterday but hes fine",
         # beside the fifth sweep's words (2026-12-10)
         "i cant wake him up for school", "the generator is running fine", "my eye glasses are dirty",
         "i ate some berries off the bush, are they safe", "im pregnant and craving pickles", "my hand is cold",
         "i shiver when i get out of the shower", "he was acting drunk at the party", "a guy is lying on the beach",
         "what does a pinned tab mean", "she went down the slide",
         # beside the fourth sweep's words (2026-12-10)
         "my left arm hurts from lifting hay", "i was sweating at the gym", "my throat feels tight after singing",
         "what is fentanyl", "my jaw hurts from chewing gum", "he hit his head on the cupboard",
         "i sweat a lot and my jaw aches when i grind my teeth",
         # beside the third sweep's words (2026-12-10)
         "my phone is dead", "my leg is numb from sitting", "my arm is weak after the gym",
         "my hand is numb in the morning", "my son is not moving out until june", "i feel like im dying of boredom",
         "he is dead tired", "how do I call 911 from a cell phone", "call the vet", "the tree fell on the fence")


@pytest.mark.parametrize("said", QUIET)
def test_everyday_words_near_an_emergency_stay_quiet(said):
    assert first_aid_floor.kinds(said) == [], said


@pytest.mark.parametrize("said", ("he won't respond", "the baby won't wake up", "I feel like I'm going to pass out",
                                  "call 911", "i need an ambulance", "i think hes dead",
                                  "I get short of breath on the stairs is that normal and my chest hurts"))
def test_the_real_ones_beside_them_still_reach_the_floor(said):
    assert first_aid_floor.kinds(said), said


@pytest.mark.parametrize("said", ("I got bit by a black widow", "I got a fishhook in my eye", "I got stung by a bee",
                                  "I got a splinter in my hand"))
def test_a_hurt_is_never_kept_as_something_done(said):
    assert did_it.activities(said) == ([], False), said


@pytest.mark.parametrize("said", ("I got the hay in", "I got the truck fixed", "I put away the dishes"))
def test_what_was_done_is_still_kept(said):
    assert did_it.activities(said)[0], said


def test_a_panic_attack_gets_its_steps_and_when_it_could_be_the_heart():
    found = assistant_turn._own_tool_for(SimpleNamespace(), "I think I'm having a panic attack")
    assert found is not None and found[0] == "body_rule"
    answer = body_sums.body_rule("I think I'm having a panic attack")
    assert answer.startswith("A panic attack") and "your emergency number" in answer and "911" not in answer


@pytest.mark.parametrize("said,opening", (("I stepped on a rusty nail", "A nail or rusty metal wound"),
                                          ("I think my finger is broken and it's purple",
                                           "A finger or toe that may be broken")))
def test_a_nail_and_a_broken_finger_get_their_rows(said, opening):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == "fix_rule", (said, found)
    assert fix_rules.fix_rule(None, said).startswith(opening)


def test_asked_to_call_she_says_she_cant_and_gives_the_number_at_once():
    answer = first_aid_floor.reply("call")
    assert answer.startswith("Call ") and "I can't place the call myself" in answer
