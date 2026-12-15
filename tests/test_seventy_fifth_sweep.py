"""
tests.test_seventy_fifth_sweep
================================

An animal sweep (2026-12-02): first steps when an animal is off (bloat, an egg-bound hen, a sneezing chicken, feather
loss, a goat, pig or rabbit off its feed), normal temperatures, goat hooves and vaccines, a cow in heat, a goat's
pregnancy, bottle-feeding a kid, flies, what kills chickens, a goat fence, chickens with ducks, what chickens and goats
shouldn't eat (core/animal_care), and why hens stop laying before a flock is in (core/hen_laying), each where the model
had answered; children, a dog and a car never these; bloat's vet said first; and a fresh review's cases (a "kid" who
is a child, a lamb's own bottle, a young one's bloat, wild birds, bird flu, Merck's ranges).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import animal_care, assistant_turn, hen_laying


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_each_care_question_by_its_words():
    """Each by its animal and subject, routed; goats' vaccines said with sheep's."""
    for words, start in (("why is my chicken sneezing?", "A sneezing or wheezing chicken"),
                         ("my hen is egg bound, what do I do?", "An egg-bound hen"),
                         ("why are my chickens losing feathers?", "Feather loss"),
                         ("what's a goat's normal temperature?", "A goat's normal temperature is about 101.5"),
                         ("what's a normal temperature for a cow?", "A cow's normal temperature"),
                         ("my goat is bloated, what do I do?", "Bloat can kill within hours: call a vet now"),
                         ("why is my goat not eating?", "A goat off its feed is serious"),
                         ("why is my pig not eating?", "A pig off its feed"),
                         ("how do I tell if my rabbit is sick?", "A rabbit that stops eating"),
                         ("how do I trim goat hooves?", "Trim goat hooves"),
                         ("how often do goats need their hooves trimmed?", "Trim goat hooves"),
                         ("what vaccines do goats need?", "Goats' and sheep's one standard vaccine"),
                         ("how do I tell if a cow is in heat?", "A cow in heat"),
                         ("how do I tell if my goat is pregnant?", "Is a doe pregnant"),
                         ("how do I bottle feed a baby goat?", "Bottle-feeding a kid"),
                         ("how much milk does a baby goat need?", "Bottle-feeding a kid"),
                         ("how do I keep flies off my animals?", "Flies, by their source"),
                         ("what kills chickens at night?", "Reading what got the birds"),
                         ("how high should a goat fence be?", "A goat fence"),
                         ("can chickens and ducks live together?", "Chickens and ducks can live together"),
                         ("what can't chickens eat?", "Keep from chickens"),
                         ("what plants are poisonous to goats?", "Plants poisonous to goats")):
        assert animal_care.care_rule(None, words).startswith(start), words
        assert _route(words) == ("animal_care", True), words


def test_what_is_never_these_and_hens_without_a_flock():
    """Children, a dog and a car never routed to the animals' care (a car has truck_rule's own route since a
    forty-third sweep); the hens' usual reasons before a flock is in."""
    for words in ("my kids are sick", "why is my dog not eating?", "my car won't start"):
        assert (_route(words) or ("",))[0] not in {"animal_care", "animal_facts"}, words
    said = hen_laying.say(SimpleNamespace())
    assert said.startswith("The usual reasons hens stop laying") and "Add your flock" in said


def test_the_review_of_the_animal_care_round():
    """A "kid" with no goat word is a child, never a goat's first aid or temperature; a lamb bottle-fed on lamb
    replacer; a young one's bloat a vet now with no adult drench; a baby goat off its feed and wild birds the model's;
    bird flu said; Merck's ranges; a dog, a pony, "a kid goat" and "does my sheep" answered (the review, 2026-12-02)."""
    for words in ("my kid is bloated", "my kid won't eat", "my kids are not eating", "my kid won't get up",
                  "what's a normal temperature for a kid", "what's a kid's normal temp",
                  "our kids are lethargic, what do i do", "my baby goat won't eat", "the birds are coughing",
                  "my birds are sneezing"):
        assert _route(words) is None, words
        assert animal_care.care_rule(None, words) is None, words
    lamb = animal_care.care_rule(None, "how do i bottle feed a lamb")
    assert lamb.startswith("Bottle-feeding a lamb") and "lamb milk replacer" in lamb
    for words in ("my calf is bloated", "my lamb is bloated", "my goat kid is bloated"):
        said = animal_care.care_rule(None, words)
        assert said.startswith("A bloated calf, lamb or kid") and "100 ml" not in said, words
    assert "bird flu" in animal_care.care_rule(None, "why is my chicken sneezing?")
    assert "105 to 109.4" in animal_care.care_rule(None, "what's a normal temperature for a chicken?")
    for words in ("what's a normal temperature for a kid goat", "what's the normal temperature for a dog",
                  "what's a normal temperature for a pony", "what vaccines does my sheep need"):
        assert _route(words) == ("animal_care", True), words
