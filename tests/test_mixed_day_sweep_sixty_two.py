"""The sixty-second mixed day sweep: floors, walls, doors and windows inside said as they are.

What it is: the tests for a sixty-second mixed sweep (2026-12-15), in which 19 of 30 indoor troubles said as statements
("the laminate floor is lifting", "the doorknob is loose", "the caulk around the tub is moldy") went to the model,
seven of them with an answer house_fixes already had (a squeaky floor, a carpet stain, a ceiling crack, nail pops,
and three once widened: crumbling grout, a torn window screen, a hole in the drywall).
What it does: checks that each trouble has a route and its answer (new INTERIOR rows in core/house_fixes.py for a
scratched hardwood floor, laminate lifting, a cracked tile, vinyl peeling up, paint bubbling, wallpaper coming off, a
loose doorknob, a closet door off its track, a sagging cabinet door, a sticking drawer, a baseboard pulling away and
moldy tub caulk); that a lifting laminate floor is told to keep its expansion gap; and that nearby everyday
sentences (a phone screen that's torn among them) aren't routed.
How: `_own_tool_for` picks the tool and `house_fixes.house_fix` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import house_fixes  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of its house_fix answer, from the probe after the fix
ROUTED = {
    'the floor is squeaking': 'A squeaky floor: from below, i',
    'the hardwood floor is scratched': 'A scratched hardwood floor: a ',
    'the laminate floor is lifting': 'A laminate floor lifting or bu',
    'the tile is cracked': 'A cracked tile: one tile can b',
    'the grout is crumbling': 'Regrouting tile: rake the old ',
    'the carpet has a stain': 'A carpet stain: blot, never ru',
    'the vinyl floor is peeling up': 'A vinyl floor peeling up: clea',
    "there's a hole in the drywall": 'Patching drywall: a nail hole ',
    'the paint is bubbling on the wall': 'Paint bubbling on a wall: mois',
    'the wallpaper is coming off': 'Wallpaper coming off at a seam',
    'the ceiling is cracking': 'A crack in the ceiling: a hair',
    'the doorknob is loose': 'A loose doorknob: most have tw',
    'the window screen is torn': 'Rescreening a window or screen',
    'the closet door came off the track': 'A closet door off its track: a',
    'the cabinet door is sagging': 'A sagging cabinet door: most c',
    'the drawer is sticking': 'A sticking drawer: wood runner',
    'the baseboard is pulling away': 'A baseboard pulling away: driv',
    'the caulk around the tub is moldy': 'Moldy caulk around the tub: mo',
    'the nail pops are showing': 'Fixing a nail pop: drive a dry',
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the floor is clean',
    'the hardwood floor is beautiful',
    'the tile is new',
    'the grout is white',
    'the carpet is blue',
    "there's a picture on the wall",
    'the paint is dry',
    'the wallpaper is pretty',
    'the doorknob is brass',
    'the window screen is in',
    'the closet door is open',
    'the cabinet door is open',
    'the drawer is full',
    'the baseboard is painted',
    'my phone screen is torn',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_indoor_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("house_fix", True)
    assert house_fixes.house_fix(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_an_indoor_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("house_fix", True)


def test_a_lifting_laminate_floor_is_told_to_keep_its_expansion_gap():
    assert "1/4 in" in house_fixes.house_fix(None, "the laminate floor is lifting")


def test_no_sixty_second_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in house_fixes.house_fix(None, said)
