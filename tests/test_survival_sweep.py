"""A sweep of survival questions (2026-12-10): forty "the power's out / living off what you have" questions went
through whole turns with a stubbed model; the ones the code could answer, or should, now reach it.

Each is routed by `core.assistant_turn._own_tool_for` (so the gates run too), or answered by core/outage_plan's
`reply` for the fridge; the new answers (core/fix_rules: a generator's place and hookup, pipes, a phone, cooking;
core/offgrid_rules: cords a winter, water by sunlight, an outhouse, gasoline, meat without a fridge, finding water,
a well's depth; core/preparedness: food for weeks or months; core/animal_facts: hens without food or water)
and well water smelling of rotten eggs is never the emergency floor's gas leak carry their safety lines; and questions that only
sound like them stay with their own tools.
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts, assistant_turn as at, fix_rules, lesson_answer, offgrid_rules, outage_plan  # noqa: E402
from core import preparedness  # noqa: E402

ROUTED = [
    ("how do I hook a generator up to my house safely?", "fix_rule"),
    ("can I run a generator in the garage?", "fix_rule"),
    ("how do I keep pipes from freezing when the power is out?", "fix_rule"),
    ("how do I charge my phone without power?", "fix_rule"),
    ("how do I cook without power?", "fix_rule"),
    ("how many cords of wood does a wood stove burn?", "offgrid_rule"),
    ("how do I purify water with sunlight?", "offgrid_rule"),
    ("how do I build an outhouse?", "offgrid_rule"),
    ("what's the best way to store gasoline long term?", "offgrid_rule"),
    ("how do I preserve meat without a fridge?", "offgrid_rule"),
    ("how do I find water on my land?", "offgrid_rule"),
    ("how deep do I need to dig a well?", "offgrid_rule"),
    ("how much food should we store for a month?", "food_for_a_year"),
    ("how much rice and beans for a family of 4 for a month?", "food_for_a_year"),
    ("how do I sharpen an axe?", "woods_rule"),
    ("how long can chickens go without food?", "animal_facts"),
]

# "how deep is my well?" became water_rule's in the home water sweep (2026-12-13), with his kept water level first
AWAY = [("how do I keep my pipes from freezing this winter?", "keep_pipes"), ("can I run my generator for 8 hours?", None),
        ("how do I charge my phone?", None), ("how deep is my well?", "water_rule"), ("how much food did we eat last month?", None),
        ("how do I cook rice?", "making_food"), ("how long does gasoline last?", "generator_runtime"),
        ("how deep do I plant garlic?", "planting_depth")]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_survival_question_from_the_sweep_reaches_the_tool_that_answers_it():
    for said, tool in ROUTED:
        assert _routed(said) == tool, said


def test_questions_that_only_sound_like_them_stay_with_their_own_tools():
    for said, tool in AWAY:
        assert _routed(said) == tool, said


def test_the_fridge_asked_with_the_power_out_first_gets_its_safe_hours():
    said = outage_plan.reply(SimpleNamespace(), "the power is out, how long will the food in my fridge stay good?")
    assert said and "a closed fridge about 4" in said


def test_the_power_out_answers_put_their_dangers_first_or_plainly():
    generator = fix_rules.fix_rule(None, "can I run a generator in the garage?")
    assert generator.startswith("No:") and "20 ft" in generator and "carbon monoxide" in generator.lower()
    hookup = fix_rules.fix_rule(None, "how do I hook a generator up to my house safely?")
    assert "transfer switch" in hookup and "line worker" in hookup and "Never plug a generator into a wall" in hookup
    assert "open flame" in fix_rules.fix_rule(None, "how do I keep pipes from freezing when the power is out?")
    assert "never in a closed garage" in fix_rules.fix_rule(None, "how do I charge my phone without power?")
    assert "outdoors" in fix_rules.fix_rule(None, "how do I cook without power?")


def test_the_homestead_answers_carry_their_safety_lines():
    rule = lambda said: offgrid_rules.offgrid_rule(None, said)  # noqa: E731
    assert "6 hours" in rule("how do I purify water with sunlight?") and "boil it" in rule(
        "how do I purify water with sunlight?")
    assert "100 ft from any well" in rule("how do I build an outhouse?")
    assert "never in the house" in rule("what's the best way to store gasoline long term?")
    meat = rule("how do I preserve meat without a fridge?")
    assert "never a water bath" in meat and "160 F" in meat and "botulism" in meat
    assert "without shoring" in rule("how deep do I need to dig a well?")
    assert "well-log" in rule("how do I find water on my land?")


def test_water_by_sunlight_is_never_the_boiling_lesson():
    assert lesson_answer.find("how do I purify water with sunlight?") is None
    assert lesson_answer.find("how do I purify creek water?") == ("bushcraft", "water")


def test_food_for_weeks_or_months_is_its_share_of_the_year():
    context = SimpleNamespace(config=None, kitchen=None)
    said = preparedness.year_supply(context, "how much rice and beans for a family of 4 for a month?")
    assert "For 4 people for a month" in said and "133 lb of grains" in said and "20 lb of beans" in said
    assert "for 2 weeks" in preparedness.year_supply(context, "how much sugar for two weeks")
    assert "A year's basic storage" in preparedness.year_supply(context, "how much food do I need for a year?")


def test_hens_without_food_or_water_put_water_first_and_lifespan_stays_its_own():
    said = animal_facts.say(SimpleNamespace(), "how long can my hens go without water?")
    assert "water matters more" in said and "molt" in said
    assert "lives 5 to 10 years" in animal_facts.say(SimpleNamespace(), "how long do chickens live?")


def test_well_water_that_smells_of_rotten_eggs_is_never_a_gas_leak():
    from core import first_aid_floor

    for said in ("my well water smells like rotten eggs", "the hot water smells like rotten eggs"):
        assert first_aid_floor.detect(said) is None, said
    assert first_aid_floor.detect("the kitchen smells like rotten eggs") == "gas"
