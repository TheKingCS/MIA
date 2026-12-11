"""A chicken sweep (2026-12-11): forty everyday flock questions went through whole turns with a stubbed model; 21 had
gone to the model. Each now reaches core/animal_facts (the new HENS rows, checked after the herd's: what they eat and
scraps, bumblefoot, egg eating, heat lamps, the heat, new birds, chicks outside and sexed, candling, incubating, a
rooster, washing eggs, winter light, pasty butt, grit, oyster shell, clipping a wing; and the coop's cleaning).
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts, assistant_turn as at  # noqa: E402

HENS = [
    "what do chickens eat?",
    "what scraps can I feed chickens?",
    "what is bumblefoot?",
    "how do I stop chickens from eating eggs?",
    "do chickens need a heat lamp?",
    "how do I keep chickens cool in summer?",
    "how do I integrate new chickens?",
    "when can chicks go outside?",
    "how do I tell if a chick is a rooster?",
    "how do I candle eggs?",
    "what humidity for incubating eggs?",
    "do I need a rooster for eggs?",
    "how do I clean a chicken coop?",
    "what is the deep litter method?",
    "do I need to wash fresh eggs?",
    "how do I add light for winter laying?",
    "what is pasty butt?",
    "how do I give chickens grit?",
    "do chickens need oyster shell?",
    "how do I clip a chicken's wings?"
]
AWAY = [
    "what do dogs eat?",
    "how do I clean my car?",
    "how do I clip my nails?",
    "what grit sandpaper should I use?",
    "how do I integrate my apps?",
    "do I need a lawyer?",
    "how do I wash my hair?"
]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_chicken_question_from_the_sweep_reaches_the_animal_facts_and_gets_its_answer():
    for said in HENS:
        assert _routed(said) == "animal_facts", said
        assert not animal_facts.say(None, said).startswith("Which animal?"), said


def test_questions_that_only_sound_like_them_stay_away():
    for said in AWAY:
        assert _routed(said) != "animal_facts", said


def test_the_chicken_answers_put_their_dangers_in():
    say = lambda said: animal_facts.say(None, said)  # noqa: E731
    assert "coop fires" in say("do chickens need a heat lamp?")
    assert "quarantine them 30 days" in say("how do I integrate new chickens?")
    assert "can kill in a day" in say("what is pasty butt?")
    assert "blood feather" in say("how do I clip a chicken's wings?")
    assert "roosters" in say("do chickens need oyster shell?")
    assert "never cold" in say("do I need to wash fresh eggs?")
    assert "avocado" in say("what scraps can I feed chickens?")
