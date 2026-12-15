"""The fifty-third mixed day sweep: the roof and the outside of the house said as they are.

What it is: the tests for a fifty-third mixed sweep (2026-12-15), in which 25 of 30 roof, gutter, siding, window and
masonry troubles said as statements ("the shingles are curling", "the foundation has a crack", "the garage door won't
open") went to the model, ten of them with an answer house_fixes, shop_facts or offgrid_rules already had.
What it does: checks that each trouble has a route and its answer (new SPRING_HOUSE rows in core/house_fixes.py for
curling shingles, loose flashing, loose or warped siding, a soffit hole, a rotten sill, a cracked window, a storm door,
a porch light, a foundation crack, crumbling steps or brick and a garage door that won't open; shop_facts' siding
hole, repointing and grading rows widened); that a broken garage door spring is left to a technician; that a car
window or a step stool isn't the house's; and that nearby everyday sentences (the gutters are clean, the porch light
is on) aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import house_fixes, offgrid_rules, shop_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"house_fix": lambda w: house_fixes.house_fix(None, w), "shop_rule": shop_facts.shop_rule,
         "offgrid_rule": lambda w: offgrid_rules.offgrid_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the gutter is sagging': ('house_fix', 'Fixing a sagging gutter: clean'),
    'the downspout is clogged': ('house_fix', 'Unclogging a downspout: start '),
    'there are shingles missing': ('house_fix', 'Replacing a shingle: on a dry,'),
    'the shingles are curling': ('house_fix', 'Curling or cupped shingles mea'),
    "there's moss on the roof": ('house_fix', 'Moss on the roof: never pressu'),
    'there are ice dams on the roof': ('offgrid_rule', 'Ice dams come from heat leakin'),
    'the flashing is loose': ('house_fix', 'Loose flashing lets water into'),
    'the siding is loose': ('house_fix', "Loose vinyl siding: it's hung,"),
    'the siding has a hole': ('shop_rule', 'Fixing vinyl siding: a small h'),
    'the paint is peeling on the house': ('house_fix', 'Fixing peeling paint: moisture'),
    'the soffit has a hole': ('house_fix', 'A hole in the soffit is an ope'),
    'the fascia board is rotten': ('shop_rule', 'Fixing rotted fascia: take the'),
    'the window sill is rotten': ('house_fix', 'A rotted window sill: probe it'),
    'the window is cracked': ('house_fix', 'A cracked window: put clear pa'),
    'the storm door is broken': ('house_fix', "A storm door that's broken: mo"),
    "the porch light won't turn on": ('house_fix', "A porch light that won't turn "),
    'the foundation has a crack': ('house_fix', 'A crack in the foundation: hai'),
    'water is pooling by the foundation': ('shop_rule', 'Grading for drainage: the grou'),
    'the chimney cap is missing': ('offgrid_rule', 'A chimney cap that blew off: d'),
    'the skylight is leaking': ('shop_rule', 'A leaking skylight: first see '),
    'the vinyl siding is warped': ('house_fix', 'Warped vinyl siding: waves or '),
    'the brick is crumbling': ('house_fix', 'Crumbling brick (the face flak'),
    'the mortar is falling out': ('shop_rule', 'Repointing brick: rake out the'),
    'the front steps are crumbling': ('house_fix', 'Crumbling concrete steps (spal'),
    "the garage door won't open": ('house_fix', "A garage door that won't open:"),
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the gutters are clean',
    'the downspout is new',
    'the shingles are delivered',
    "there's snow on the roof",
    'the flashing is copper',
    'the siding is blue',
    'the paint is drying',
    'the soffit is white',
    'the window sill is painted',
    'the window is open',
    'the car window is broken',
    'the storm door is new',
    'the porch light is on',
    'the foundation is poured',
    'the vinyl siding looks great',
    'the brick is red',
    'the mortar is mixed',
    'the front steps are icy',
    'the step stool is broken',
    'the garage door is open',
    'the chimney cap is on',
    'the skylight is beautiful',
    'my phone screen is cracked',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_roof_or_outside_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_roof_or_outside_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_a_broken_garage_door_spring_is_left_to_a_technician():
    answer = house_fixes.house_fix(None, "the garage door won't open")
    assert "don't try to lift it or touch the springs" in answer


@pytest.mark.parametrize("said", ["the car window is broken", "the window crank is broken", "the step stool is broken",
                                  "my phone screen is cracked"])
def test_a_car_window_or_a_step_stool_is_not_the_houses(said):
    answer = house_fixes.house_fix(None, said) or ""
    assert not answer.startswith(("A cracked window", "Crumbling concrete steps"))


def test_no_fifty_third_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
