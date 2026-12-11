"""A woodworking sweep (2026-12-11): forty spoon, bowl, board, finish, tool and shop-safety questions went through
whole turns with a stubbed model; 29 had gone to the model, "how do I make spoon butter?" got carving a spoon, and
"how do I burn a design into wood?" got the first aid for burns. Each now reaches core/craft_rules' WOOD_HOW rows,
checked first; woodburning is a craft in core/first_aid_floor's how-to list, and a person burned still gets first aid.
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn as at, craft_rules, first_aid_floor  # noqa: E402

WOOD = [
    "what wood is best for spoons?",
    "how do I finish a wooden spoon?",
    "is mineral oil food safe?",
    "how do I sharpen a carving knife?",
    "how do I sharpen a gouge?",
    "how do I turn a bowl on a lathe?",
    "why is my bowl cracking?",
    "how do I dry a green wood bowl?",
    "how do I stop wood from cracking?",
    "how do I seal end grain?",
    "what is the moisture content of dry wood?",
    "how do I use a moisture meter?",
    "how do I make a cutting board?",
    "how do I glue up a panel?",
    "what glue is food safe?",
    "how do I sand wood smooth?",
    "what grit sandpaper should I use?",
    "how do I apply polyurethane?",
    "how do I fix tearout?",
    "how do I use a hand plane?",
    "how do I joint a board?",
    "how do I flatten a board without a jointer?",
    "how do I prevent kickback on a table saw?",
    "what is a riving knife?",
    "how do I make a wooden bowl without a lathe?",
    "how do I make beeswax finish?",
    "how do I make spoon butter?",
    "how do I burn a design into wood?",
    "how do I mill a log into lumber?",
    "how do I stabilize spalted wood?"
]
AWAY = [
    "how do I use a plane ticket?",
    "how do I joint a dog?",
    "how do I sand my car?",
    "how do I glue up my shoe?",
    "how do I turn my life around?",
    "why is my marriage cracking?",
    "how do I seal a deal?",
    "is olive oil healthy?"
]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_woodworking_question_from_the_sweep_reaches_the_craft_table_and_gets_an_answer():
    for said in WOOD:
        assert _routed(said) == "craft_rule", said
        assert craft_rules.craft_rule(None, said), said


def test_questions_that_only_sound_like_them_stay_away():
    for said in AWAY:
        assert _routed(said) != "craft_rule", said


def test_spoon_butter_and_carving_are_each_their_own():
    assert craft_rules.craft_rule(None, "how do I make spoon butter?").startswith("Spoon butter")
    assert craft_rules.craft_rule(None, "how do I carve a spoon?").startswith("Carving a spoon")


def test_woodburning_is_a_craft_but_a_burned_person_is_still_first_aid():
    assert first_aid_floor.teach("how do I burn a design into wood?") is None
    assert first_aid_floor.teach("how do I treat a burn?")
    assert first_aid_floor.detect("i burned my hand bad on the woodburning pen and it's blistering")


def test_the_woodworking_answers_put_their_dangers_in():
    rule = lambda said: craft_rules.craft_rule(None, said)  # noqa: E731
    assert "catch fire on their own" in rule("how do I finish a wooden spoon?")
    assert "face shield" in rule("how do I turn a bowl on a lathe?")
    assert "riving knife" in rule("how do I prevent kickback on a table saw?")
    assert "toxic smoke" in rule("how do I burn a design into wood?")
    assert "respirator" in rule("how do I stabilize spalted wood?")
    assert "nut allergy" in rule("how do I make spoon butter?")
    assert "never straight over a flame" in rule("how do I make spoon butter?")
    assert "Chaps" in rule("how do I mill a log into lumber?")
