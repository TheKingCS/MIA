"""The seventy-sixth mixed day sweep: weather on the homestead said as it happened.

What it is: the tests for a seventy-sixth mixed sweep (2026-12-15), in which 22 of 30 weather troubles said as
statements ("the hail shredded the garden", "the late frost got the blossoms", "the snow is too deep for the goats")
went to the model, some with an answer MIA already had (a washed-out driveway, a hard freeze tonight, a waterlogged
garden, the power out, a greenhouse blown over, ice dams, ice on the trees, animals in the heat, a frozen trough).
What it does: checks that each trouble has a route and its answer (new rows in core/crop_growing.py for hail, an
early frost, frost on the blossoms, wind-flattened corn and a hoop house crushed by snow; in core/land_rules.py for a
pasture in drought, lodged hay and frozen ground; in core/animal_care.py for deep snow; in core/offgrid_rules.py for
wildfire smoke; in core/equipment_rules.py for a generator in the cold); that "the cold snap froze the pipes" meets
the frozen pipe floors; that corn knocked down by raccoons and bad air in the shop get no weather answer; and that
nearby everyday sentences aren't routed to these answers.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; the floors' own functions are
called for the pipes; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import (  # noqa: E402
    animal_care, crop_growing, equipment_rules, home_trouble, home_urgent, land_rules, offgrid_rules, shop_facts,
)
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "grow_rule": lambda said: crop_growing.grow_rule(None, said),
    "offgrid_rule": lambda said: offgrid_rules.offgrid_rule(None, said),
    "land_rule": lambda said: land_rules.land_rule(None, said),
    "animal_care": lambda said: animal_care.care_rule(None, said),
    "equipment_rule": lambda said: equipment_rules.equipment_rule(None, said),
    "shop_rule": shop_facts.shop_rule,
}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the hail shredded the garden': ('grow_rule', 'A garden hit by hail: wait a d'),
    'the wind blew the greenhouse over': ('offgrid_rule', 'A coop, greenhouse or shed blo'),
    'the power is out from the storm': ('offgrid_rule', "The power's out: check your br"),
    'the creek is rising': ('offgrid_rule', 'A creek rising: move animals, '),
    'the drought is killing the pasture': ('land_rule', 'A pasture in drought: take the'),
    'the heat is stressing the chickens': ('offgrid_rule', 'A heat wave for the animals: s'),
    'the snow collapsed the hoop house': ('grow_rule', 'A hoop house crushed by snow: '),
    'the ice storm broke the branches': ('offgrid_rule', 'Trees covered in ice: stay out'),
    'the rain washed out the driveway': ('shop_rule', 'Fixing a washed-out driveway: '),
    'the frost came early': ('grow_rule', 'An early frost: before the nex'),
    'the late frost got the blossoms': ('grow_rule', 'Frost on the blossoms: wait 3 '),
    'the wind knocked down the corn': ('grow_rule', 'Corn knocked down by wind: you'),
    'the heavy rain flattened the hay': ('land_rule', 'Standing hay or grain flattene'),
    'the ground is frozen solid': ('land_rule', 'Frozen ground: nothing gets pl'),
    'the snow is too deep for the goats': ('animal_care', 'Deep snow for the animals: sho'),
    'the water troughs froze over': ('animal_care', 'A frozen trough: break the ice'),
    'the forecast says a hard freeze tonight': ('offgrid_rule', 'A freeze tonight, a quick roun'),
    'the smoke from the wildfires is bad': ('offgrid_rule', 'Wildfire smoke: stay inside wi'),
    'the roads are icy': ('offgrid_rule', 'Icy roads: stay home if you ca'),
    'the gutters are full of ice': ('offgrid_rule', 'Ice dams come from heat leakin'),
    'the tree fell on the fence': ('offgrid_rule', 'A tree down on the fence: get '),
    "the generator won't start in the cold": ('equipment_rule', "A generator that won't start i"),
    'the yard is flooded': ('offgrid_rule', 'A flooded yard or garden: stay'),
    'the garden is waterlogged': ('offgrid_rule', 'A flooded yard or garden: stay'),
}

# everyday sentences near the new routes, none a weather trouble
NEARBY = [
    'the raccoons knocked down the corn',
    'the snow is deep',
    'the ground beef is frozen solid',
    'the chicken is frozen solid',
    'the air quality in the shop is bad',
    'the heat is on',
    'the wind blew the shed door open',
    'the pipes froze last winter',
    'the flowers are frosted on the cake',
    'the troughs need cleaning',
    'the corn is ready to pick',
    'the hay is ready to cut',
    'the drought is over',
    'the gutters are full of leaves',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_weather_trouble_said_as_it_happened_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_weather_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


def test_a_cold_snap_that_froze_the_pipes_meets_both_frozen_pipe_floors():
    assert home_trouble.reply("the cold snap froze the pipes").startswith("Open the faucet")
    assert home_urgent.FROZEN.search("the cold snap froze the pipes")


def test_corn_knocked_down_by_raccoons_gets_no_wind_answer():
    assert not crop_growing.grow_rule(None, "the corn was knocked down by raccoons")


def test_bad_air_in_the_shop_gets_no_wildfire_smoke_answer():
    assert not (offgrid_rules.offgrid_rule(None, "the air quality in the shop is bad") or "").startswith("Wildfire")
    assert offgrid_rules.offgrid_rule(None, "the air quality is bad from the smoke").startswith("Wildfire smoke")


def test_no_seventy_sixth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
