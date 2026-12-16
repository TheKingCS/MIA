"""The ninety-seventh mixed day sweep: concrete, masonry, paint and drywall said as they are.

What it is: the tests for a ninety-seventh mixed sweep (2026-12-16), in which 23 of 30 concrete, masonry, paint and
drywall troubles said as statements ("the concrete didn't set", "the stain is coming through the paint", "the screws
are popping out of the drywall") went to the model, several with an answer MIA already had (flaking concrete,
spalling brick, bubbling paint, brush marks). "The mud is cracking" could be the yard, so only drywall mud is routed.
What it does: checks that each has a route and its answer (INTERIOR rows in core/house_fixes.py for concrete that
won't set, efflorescence, mortar, a leaning wall, bleed water, post-hole concrete, paint coverage, tackiness, color,
roller lines, stain blocking, seams, mud, pops, corners, caulk, plaster, texture and runs); that a plaster cast, a
soup's texture and cracking field mud get none of the house answers; and that nearby everyday sentences aren't routed
to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, house_fixes  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "craft_rule": lambda said: craft_rules.craft_rule(None, said),
    "house_fix": lambda said: house_fixes.house_fix(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the concrete didn't set": ('house_fix', "Concrete that didn't set: too "),
    'the new slab has a white powder on it': ('house_fix', 'White powder on concrete or br'),
    'the concrete surface is flaking': ('house_fix', 'Concrete flaking after salt is'),
    'the bricks are spalling': ('house_fix', 'Crumbling brick (the face flak'),
    'the block wall is leaning': ('house_fix', 'A leaning block or retaining w'),
    'the concrete is too wet to finish': ('house_fix', 'Concrete too wet to finish: wa'),
    "the post hole concrete won't harden": ('house_fix', "Post-hole concrete that won't "),
    'the grout is cracking': ('house_fix', 'Regrouting tile: rake the old '),
    'the paint is peeling': ('house_fix', 'Fixing peeling paint: moisture'),
    'the paint is bubbling': ('house_fix', 'Paint bubbling on a wall: mois'),
    "the paint won't cover": ('house_fix', "Paint that won't cover: going "),
    'the paint has brush marks': ('craft_rule', 'Avoiding brush marks: a good b'),
    'the paint is still tacky': ('house_fix', 'Paint still tacky: too thick, '),
    'the paint dried a different color': ('house_fix', 'Paint drying a different color'),
    'the roller is leaving lines': ('house_fix', 'Roller lines: the edge of the '),
    'the primer is bleeding through': ('house_fix', 'A stain coming through the pai'),
    'the stain is coming through the paint': ('house_fix', 'A stain coming through the pai'),
    'the drywall seams are showing': ('house_fix', 'Drywall seams showing or tape '),
    'the drywall tape is bubbling': ('house_fix', 'Drywall seams showing or tape '),
    'the drywall mud is cracking': ('house_fix', 'Cracking drywall mud: put on t'),
    'the screws are popping out of the drywall': ('house_fix', 'Screws or nails popping out of'),
    'the drywall corner is dented': ('house_fix', 'A dented drywall corner: if th'),
    'the caulk is cracking': ('house_fix', 'Cracking caulk: wrong caulk fo'),
    'the wallpaper is peeling': ('house_fix', 'Wallpaper coming off at a seam'),
    'the plaster is cracking': ('house_fix', 'Cracking plaster: fine cracks '),
    "the texture doesn't match": ('house_fix', "Texture that doesn't match: pr"),
    'the spray paint is running': ('house_fix', 'Spray paint running: too close'),
}

# everyday sentences near the new routes, none a concrete, paint or drywall trouble
NEARBY = [
    'the mud is cracking in the field',
    'the pond mud is cracking',
    'my lips are cracking',
    'the ice is cracking',
    'the plaster cast is itchy',
    'the plaster cast is cracking',
    'the roller coaster is closed',
    'the paint roller is in the shed',
    'the lint roller is out',
    "the stain on the shirt won't come out",
    'the coffee stain is coming through the shirt',
    'the tea stain bled through',
    'the screws are in the drawer',
    'the corn is popping',
    'my ears are popping',
    'the bubble wrap is popping',
    'the kids are popping balloons',
    'the corner store is closed',
    'the corner of the photo is bent',
    'the texture of the bread is off',
    "the soup texture doesn't match the recipe",
    'the nail polish is still tacky',
    'the glue is still tacky',
    'the sticker is still tacky',
    'the spray tan is running',
    'my nose is running',
    'the mortar board is lost',
    'the old wall calendar is leaning',
    'the picture on the wall is leaning',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_squash_or_melon_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_squash_or_melon_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the plaster cast is cracking", "the soup texture doesn't match the recipe",
                                  "the mud is cracking in the field", "the glue is still tacky",
                                  "the picture on the wall is leaning"])
def test_casts_soup_field_mud_and_glue_get_no_house_answer(said):
    answer = house_fixes.house_fix(None, said) or ""
    assert not answer.startswith(("Cracking plaster", "Texture that", "Cracking drywall mud", "Paint still tacky",
                                  "A leaning block"))


def test_no_ninety_seventh_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
