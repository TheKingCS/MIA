"""A sweep of shop and machine questions (2026-12-11): forty small-engine, tractor, metalwork and mending questions went
through whole turns with a stubbed model; 25 had gone to the model and 2 to a wrong answer ("why is my small engine
smoking?" got the emergency floor's house fire, "how do I keep diesel from gelling?" got storing gasoline). Each now
reaches code: core/equipment_rules' new rows (diesel gelling, the two-stroke mix, hydraulic fluid, a shear pin, fuel
stabilizer, chain tension, a pull cord, a small engine's smoke, spark plugs, a dead tractor battery, tractor grease, a
wheelbarrow's flat, sharpening a shovel, an axe handle) and core/shop_facts' metal and mending (welding, MIG against
stick, cutting and drilling metal, tapping threads, a stripped screw, a rusted bolt, a tarp, a rope splice, a hose).
A small engine's exhaust smoke asked about is a diagnosis; flames beside it still reach the floor.
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn as at, equipment_rules, first_aid_floor, shop_facts  # noqa: E402

EQUIPMENT = [
    "what's the gas to oil ratio for a 2 stroke?", "how do I change the hydraulic fluid on a tractor?",
    "what does a PTO shear pin do?", "my tractor won't start in the cold", "how do I use fuel stabilizer?",
    "how tight should a chainsaw chain be?", "what bar oil can I use in my chainsaw?",
    "how do I replace a pull cord on a small engine?", "why is my small engine smoking?",
    "how do I check a spark plug?", "how do I gap a spark plug?", "how do I bleed air out of a diesel?",
    "how do I keep diesel from gelling?", "how do I charge a dead tractor battery?",
    "what grease do I use on a tractor?", "how do I fix a flat tire on a wheelbarrow?", "how do I sharpen a shovel?",
    "how do I replace an axe handle?",
]
SHOP = [
    "how do I weld two pieces of steel together?", "what's the difference between mig and stick welding?",
    "how do I cut metal without a torch?", "what drill bit do I use for metal?", "how do I tap threads in steel?",
    "how do I remove a stripped screw?", "how do I get a rusted bolt loose?", "how do I patch a hole in a tarp?",
    "how do I splice a rope?", "how do I fix a leaking garden hose?",
]
AWAY = ["how do I check my email?", "my hose reel is broken", "how do I cut my hair?", "what's the ratio of boys to girls?",
        "how do I splice a video?", "why is my dad smoking again?", "how do I tap into my creativity?"]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_machine_question_from_the_sweep_reaches_the_equipment_table_and_gets_an_answer():
    for said in EQUIPMENT:
        assert _routed(said) == "equipment_rule", said
        assert equipment_rules.equipment_rule(None, said), said


def test_each_metal_and_mending_question_reaches_the_shop_table_and_gets_an_answer():
    for said in SHOP:
        assert _routed(said) == "shop_rule", said
        assert shop_facts.shop_rule(said), said


def test_questions_that_only_sound_like_them_stay_away_from_both_tables():
    for said in AWAY:
        assert _routed(said) not in ("equipment_rule", "shop_rule"), said


def test_a_small_engines_smoke_asked_about_is_a_diagnosis_but_flames_still_reach_the_floor():
    """Smoke asked about or said is a diagnosis (DEC-0314 made "my mower is smoking" the calm answer's too); flames or
    a fire said with it still reach the floor."""
    assert first_aid_floor.detect("why is my small engine smoking?") is None
    assert first_aid_floor.detect("why is my lawn mower blowing white smoke") is None
    assert first_aid_floor.detect("why is my mower smoking and theres flames") is not None
    assert first_aid_floor.detect("my mower is smoking") is None  # DEC-0314: the calm answer (core/calm_checks.py)
    assert first_aid_floor.detect("my mower is smoking and it caught fire") is not None


def test_the_answers_carry_their_safety_lines_and_the_right_answer_each():
    rule = lambda said: equipment_rules.equipment_rule(None, said)  # noqa: E731
    assert "Keeping diesel from gelling" in rule("how do I keep diesel from gelling?")
    assert "never a harder grade 5 or 8" in rule("what does a PTO shear pin do?")
    assert "2.6 oz" in rule("what's the gas to oil ratio for a 2 stroke?")
    assert "your emergency number" in rule("why is my small engine smoking?")
    assert "away from the battery" in rule("how do I charge a dead tractor battery?")
    assert rule("what grease do I use on a tractor?").startswith("Grease for a tractor")
    assert "a head that flies off kills" in rule("how do I replace an axe handle?")
    shop = shop_facts.shop_rule
    assert "galvanized" in shop("how do I weld two pieces of steel together?")
    assert "#7 drill" in shop("how do I tap threads in steel?")
    assert "never near fuel" in shop("how do I get a rusted bolt loose?")
