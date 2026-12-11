"""A second cleaning sweep (2026-12-11): forty stain, laundry, kitchen, smell and pest questions went through whole
turns with a stubbed model; 22 had gone to the model, "how do I clean a dishwasher?" got canning's "never" (a bare
"dishwasher" read as a canning way) and "how do I get rid of mice smell?" got keeping mice out, with no word of
cleaning up safely. Each now reaches core/house_fixes' CLEANING rows (stains, blood, grease, sweat, musty towels,
an oven, grout, a mattress, pet hair, mud, a microwave, homemade cleaner, windows, stink bugs, wool, a dishwasher,
smoke smell, laundry detergent, bed bugs, a smelly drain, mice cleaned up the CDC's way, candle wax), and stove glass
reaches core/offgrid_rules' row.
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn as at, canning_times, house_fixes, offgrid_rules  # noqa: E402

CLEANING = [
    "how do I get a stain out of a shirt?",
    "how do I get blood out of clothes?",
    "how do I get grease out of clothes?",
    "how do I get rid of mildew smell in towels?",
    "why do my clothes smell after washing?",
    "how do I clean an oven?",
    "how do I get rid of a skunk smell?",
    "how do I clean grout?",
    "how do I clean a mattress?",
    "how do I get pet hair off furniture?",
    "how do I get mud out of carpet?",
    "how do I clean a microwave?",
    "how do I make homemade cleaner?",
    "how do I clean windows without streaks?",
    "how do I get rid of stink bugs?",
    "how do I wash wool?",
    "how do I get sweat stains out?",
    "how do I clean a dishwasher?",
    "how do I get rid of smoke smell in a house?",
    "how do I make laundry detergent?",
    "how do I get rid of bed bugs?",
    "how do I clean a stinky drain?",
    "how do I get rid of mice smell?",
    "how do I remove candle wax from fabric?"
]
AWAY = [
    "how do I clean up my email?",
    "how do I get rid of my old couch?",
    "how do I make a cleaner resume?",
    "how do I wash my car?",
    "how do I clean my oven mitts?",
    "how do I get rid of bugs in my code?",
    "why do my clothes not fit?",
    "how do I clean my glasses?"
]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_cleaning_question_from_the_sweep_reaches_the_house_table_and_gets_an_answer():
    for said in CLEANING:
        assert _routed(said) == "house_fix", said
        assert house_fixes.house_fix(None, said), said


def test_stove_glass_reaches_its_own_row():
    assert _routed("how do I clean a wood stove glass?") == "offgrid_rule"
    assert offgrid_rules.offgrid_rule(None, "how do I clean a wood stove glass?").startswith("Wood stove glass")


def test_questions_that_only_sound_like_them_stay_away():
    for said in AWAY:
        assert _routed(said) != "house_fix", said


def test_a_dishwasher_is_canning_only_with_a_canning_word():
    assert canning_times.method_no("how do I clean a dishwasher?") is None
    assert canning_times.method_no("is dishwasher canning safe?")
    assert canning_times.method_no("can I can green beans in the dishwasher")


def test_the_cleaning_answers_put_their_dangers_in():
    fix = lambda said: house_fixes.house_fix(None, said)  # noqa: E731
    mice = fix("how do I get rid of mice smell?")
    assert mice.startswith("Cleaning up after mice safely") and "Never sweep or vacuum droppings" in mice
    assert "never hot" in fix("how do I get blood out of clothes?")
    assert "never mix" in fix("how do I make homemade cleaner?")
    assert "pet birds" in fix("how do I clean an oven?")
    assert "foggers" in fix("how do I get rid of bed bugs?")
    assert "keep it up high" in fix("how do I make laundry detergent?")
    assert "treat it as gas" in fix("how do I clean a stinky drain?")
