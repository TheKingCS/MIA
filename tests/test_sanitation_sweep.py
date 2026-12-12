"""A sanitation sweep (2026-12-12): forty toilet, washing, dishes, bleach, garbage, flies and water-keeping questions through whole turns; twenty-seven had gone to the model.

What it does: checks each now reaches its own answer: core/offgrid_rules.py's `SANITATION` (an emergency toilet and
waste after a disaster, a bath and hair washed without running water, a handwashing station, hand sanitizer, dishes
the three-bucket way, bleach for dishes and a spray, garbage and burning it, a dead animal, flies and a fly trap,
cloth pads and diapers, camping, drinking water stored; a water tank stays out, since it can be the fish tank), the older composting toilet row for a
sawdust toilet, and core/craft_rules.py's toothpaste and ash lye; that every bleach answer forbids mixing it, and an animal that died of something unknown waits for the vet. Lice and scabies
stay health questions.
How: `_own_tool_for` for the route, each tool's own function for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.craft_rules import craft_rule  # noqa: E402
from core.offgrid_rules import offgrid_rule  # noqa: E402

ANSWER = {"offgrid_rule": offgrid_rule, "craft_rule": craft_rule}

ROUTED = {
    'how do I make an emergency toilet?': ('offgrid_rule', 'An emergency toilet: a 5-gallo'),
    "what do I do with waste if the toilet doesn't work?": ('offgrid_rule', 'An emergency toilet: a 5-gallo'),
    'how do I take a bath without running water?': ('offgrid_rule', 'A bath without running water: '),
    'how do I wash my hair without running water?': ('offgrid_rule', 'Washing hair without running w'),
    'how do I make a handwashing station?': ('offgrid_rule', 'A handwashing station (a tippy'),
    'what is a tippy tap?': ('offgrid_rule', 'A handwashing station (a tippy'),
    'how do I make hand sanitizer?': ('offgrid_rule', 'Hand sanitizer (the World Heal'),
    'how do I make homemade toothpaste?': ('craft_rule', 'Homemade toothpaste: about 2 t'),
    'how do I brush my teeth without toothpaste?': ('craft_rule', 'Homemade toothpaste: about 2 t'),
    'how do I wash dishes without running water?': ('offgrid_rule', 'Dishes without running water, '),
    'how do I set up a three bucket dish system?': ('offgrid_rule', 'Dishes without running water, '),
    'how do I sanitize dishes with bleach?': ('offgrid_rule', 'Sanitizing dishes with bleach:'),
    'how do I make a disinfectant spray?': ('offgrid_rule', 'A disinfecting spray: 4 teaspo'),
    'how do I get rid of garbage off grid?': ('offgrid_rule', 'Garbage off-grid: shrink it fi'),
    'how do I burn trash safely?': ('offgrid_rule', 'Burning trash: check first: ma'),
    'how do I dispose of dead animals?': ('offgrid_rule', 'A dead animal: wear gloves. Bu'),
    'how do I keep flies down around the house?': ('offgrid_rule', 'Keeping flies down: take away '),
    'how do I make a fly trap?': ('offgrid_rule', 'A fly trap: cut the top off a '),
    'how do I make reusable menstrual pads?': ('offgrid_rule', 'Reusable menstrual pads: two l'),
    'how do I wash cloth diapers by hand?': ('offgrid_rule', 'Washing cloth diapers by hand:'),
    'how do I make a sawdust toilet?': ('offgrid_rule', 'A composting toilet: waste goe'),
    'how do I handle human waste after a disaster?': ('offgrid_rule', 'An emergency toilet: a 5-gallo'),
    'how do I keep clean while camping?': ('offgrid_rule', 'Keeping clean while camping: w'),
    'how do I make lye soap from ashes?': ('craft_rule', 'Lye from wood ash (potash lye,'),
    'how do I store water safely for drinking?': ('offgrid_rule', 'Storing drinking water: a gall'),
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_sanitation_question_reaches_its_own_answer(question):
    """Routed to its own tool, and answered by its own row."""
    tool, start = ROUTED[question]
    assert _own_tool_for(SimpleNamespace(), question) == (tool, True)
    assert ANSWER[tool](SimpleNamespace(), question).startswith(start)


@pytest.mark.parametrize("question", ["how do I wash dishes without running water?",
                                      "how do I sanitize dishes with bleach?", "how do I make a disinfectant spray?"])
def test_every_bleach_answer_forbids_mixing_it(question):
    """Bleach with ammonia or vinegar makes poison gas: each bleach answer says never to mix it."""
    assert "never mix it with ammonia" in offgrid_rule(SimpleNamespace(), question)


def test_a_water_tank_stays_out_since_it_can_be_the_fish_tank():
    """Bleach kills fish: "the water tank" can be the aquaponics tank, as the water sweep decided."""
    assert _own_tool_for(SimpleNamespace(), "how do I clean a water tank?") is None or \
        _own_tool_for(SimpleNamespace(), "how do I clean a water tank?")[0] != "offgrid_rule"


def test_an_animal_dead_of_something_unknown_waits_for_the_vet():
    """Some diseases must be reported and are dangerous to handle."""
    assert "call your vet before you move it" in offgrid_rule(SimpleNamespace(), "how do I dispose of dead animals?")


@pytest.mark.parametrize("question", ["how do I get rid of lice?", "how do I treat scabies?"])
def test_lice_and_scabies_stay_health_questions(question):
    """Not a sanitation row's to answer."""
    assert offgrid_rule(SimpleNamespace(), question) is None
