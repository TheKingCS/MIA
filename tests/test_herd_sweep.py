"""A second livestock sweep (2026-12-11): forty goat, cow, pig, sheep, rabbit, duck and turkey questions went through
whole turns with a stubbed model; 22 had gone to the model, and "what do I do when my goat is in labor?" got a
person's childbirth steps from the emergency floor. Each now reaches code (core/animal_facts.stock_answer: a birth,
milking, disbudding, worms and FAMACHA, a calf's halter, milk fever, pasteurizing, pigs to butcher, pens, rooting,
castrating, sheep's shearing and sickness, breeding rabbits, ducks, turkeys), and an animal's labor is never a
person's while a person's still reaches the floor.
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts, assistant_turn as at, first_aid_floor  # noqa: E402

HERD = [
    "how do I milk a goat?", "what do I do when my goat is in labor?", "how do I disbud a goat kid?",
    "what's the FAMACHA score?", "how do I check a goat for worms?", "how do I halter train a calf?",
    "what do I do if a cow has milk fever?", "how do I pasteurize milk at home?",
    "how much does a pig eat before butchering?", "how long does it take to raise a pig to butcher weight?",
    "how big should a pig pen be?", "how do I keep pigs from rooting up everything?", "when should I castrate a piglet?",
    "how do I shear a sheep?", "how often do sheep need shearing?", "how do I tell if a sheep is sick?",
    "how do I breed rabbits?", "why did my rabbit eat her babies?", "how do I raise ducks?", "do ducks need a pond?",
    "how many eggs do ducks lay?", "how do I keep a duck house clean?", "how do I raise turkeys?",
]
AWAY = ["how do I raise money?", "how do I milk this situation?", "how big should my garden be?",
        "how do I keep my house clean?", "why did my son eat the crayons?"]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_herd_question_from_the_sweep_reaches_the_animal_facts_and_its_own_answer():
    for said in HERD:
        assert _routed(said) == "animal_facts", said
        answer = animal_facts.say(None, said)
        assert answer == animal_facts.stock_answer(said), said


def test_questions_that_only_sound_like_them_stay_away():
    for said in AWAY:
        assert _routed(said) != "animal_facts", said


def test_an_animal_in_labor_is_never_a_persons_but_a_persons_still_reaches_the_floor():
    for said in ("what do I do when my goat is in labor?", "my cow is calving and the calf is stuck", "the mare is foaling"):
        assert first_aid_floor.detect(said) is None, said
    for said in ("my wife is in labor", "im in labor and the baby is coming",
                 "my goat is in labor and my wife is bleeding badly", "my wife is in labor and the goat is loose"):
        assert first_aid_floor.detect(said) is not None, said


def test_the_herd_answers_carry_their_safety_lines():
    say = animal_facts.stock_answer
    assert "Call a vet" in say("what do I do when my goat is in labor?")
    assert "Call a vet now" in say("what do I do if a cow has milk fever?")
    assert "harm the" in say("how do I disbud a goat kid?")
    assert "145 F" in say("how do I pasteurize milk at home?") and "161 F" in say("how do I pasteurize milk at home?")
    assert "bottle jaw" in say("how do I check a goat for worms?")
    assert "never wrap the rope" in say("how do I halter train a calf?")
