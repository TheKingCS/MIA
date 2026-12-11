"""A sweep of field questions (2026-12-11): forty hunting, fishing, foraging and getting-found questions went through
whole turns with a stubbed model; 18 had gone to the model and 2 to the wrong answer (catfish bait to an empty catch
log, a hand-made hook to the store's hook sizes). Each now reaches code: core/woods_rules' new rows (hanging a deer,
mushrooms in general, dandelions, foraging by season, cattails, acorns, north without a compass, sighting in, deer
tallow, plucking a turkey, wild honey, knots, signaling for help, warm in a winter camp, char cloth, smoking fish, a
fish trap, catfish bait, a hook from scratch) and core/root_cellar's potatoes after digging. Each carries its safety
line, and the look-alikes stay with their own tools.
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn as at, lesson_answer, root_cellar, woods_rules  # noqa: E402

WOODS = [
    "how long should I hang a deer before butchering?", "what's the best bait for catfish?",
    "how do I tell if a mushroom is poisonous?", "are dandelions edible?", "what wild plants can I eat in the winter?",
    "how do I make cattail flour?", "how do I find north without a compass?", "how do I set a snare for rabbits?",
    "how do I sight in a rifle?", "how do I render deer fat?", "how do I pluck a turkey?", "how do I find wild honey?",
    "how do I make a fishing hook from scratch?", "what knots do I need for camping?",
    "how do I signal for help if I'm lost?", "how do I keep warm sleeping outside in winter?",
    "how do I make char cloth?", "can I eat acorns?", "how do I leach acorns?", "how do I smoke fish?",
    "how do I make a fish trap?", "what's in season to forage in the spring?",
]

AWAY = ["how many deer did I see this year?", "what size hook for catfish?", "how do I hang a picture?",
        "can I eat after 8pm?", "send a signal to the group chat", "how do I smoke a brisket?",
        "what knots did I learn?"]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_field_question_from_the_sweep_reaches_the_woods_table_and_gets_an_answer():
    for said in WOODS:
        assert _routed(said) == "woods_rule", said
        assert woods_rules.woods_rule(None, said), said


def test_questions_that_only_sound_like_them_never_reach_the_woods_table():
    for said in AWAY:
        assert _routed(said) != "woods_rule", said


def test_a_hand_made_hook_is_never_the_store_hook_sizes_lesson():
    assert lesson_answer.find("how do I make a fishing hook from scratch?") is None
    assert lesson_answer.find("what size hook for catfish?") == ("fishing", "hooks")


def test_potatoes_after_digging_are_cured_before_they_are_stored():
    said = "how do I store potatoes after digging them?"
    assert _routed(said) == "rig_cellar"
    answer = root_cellar.keep_said(said)
    assert "Cure them 10 to 14 days" in answer and "38 to 40°F" in answer


def test_the_field_answers_carry_their_safety_lines():
    rule = lambda said: woods_rules.woods_rule(None, said)  # noqa: E731
    assert "no rule of thumb" in rule("how do I tell if a mushroom is poisonous?")
    assert "never identify one from words or a picture" in rule("how do I tell if a mushroom is poisonous?")
    assert "your emergency number" in rule("how do I signal for help if I'm lost?")
    assert "carbon monoxide" in rule("how do I keep warm sleeping outside in winter?")
    assert "40 F" in rule("how long should I hang a deer before butchering?")
    assert "145 F" in rule("how do I smoke fish?")
    assert "poisonous" in rule("how do I make cattail flour?")
    assert "never yew" in rule("what's in season to forage in the spring?")
    assert "allergic" in rule("how do I find wild honey?")
    assert "state" in rule("how do I make a fish trap?")
    assert "911" not in " ".join(rule(s) for s in WOODS)
