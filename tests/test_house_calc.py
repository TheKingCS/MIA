"""
tests.test_house_calc
=======================

A house's shell worked out in code (core/build_calcs.house, Zac 2026-11-28: "help me build houses ... materials ...
to industry standard"), from the calculators that were there, with insulation by IECC 2021's climate zones.
"""

from core import build_calcs
from core.assistant_plan_actions import _house_words, sizes_for, structure_for


def _item(result, starts):
    """The first item whose name starts so."""
    return next(i for i in result.items if i.name.startswith(starts))


def test_a_one_story_slab_house():
    house = build_calcs.house(24, 32)
    assert house.title == "24 x 32 ft house, 1 story (768 sq ft)"
    assert _item(house, "roof trusses").qty == 17  # 32 ft at 24 in, plus one
    assert any(i.name.startswith("2x6") and "studs" in i.note for i in house.items)  # zone 4: R-20 walls
    assert _item(house, "architectural shingles").qty == 35
    assert _item(house, "blown-in attic insulation to R-60").qty == 32
    assert _item(house, "concrete for the thickened edge").qty == 4.56
    assert len(house.cuts) < 15  # grouped, one line for each part at its length
    assert any("permitted job" in n for n in house.notes)


def test_zones_foundations_and_stories():
    warm = build_calcs.house(24, 32, climate_zone=2)
    assert not any(i.name.startswith("2x6") and "studs" in i.note for i in warm.items)
    cold = build_calcs.house(24, 32, climate_zone=6, foundation="crawlspace", stories=2)
    assert any(i.name.startswith("ice and water shield") for i in cold.items)
    assert any(i.name.startswith("1 in rigid foam") for i in cold.items)
    assert any(i.name.startswith("8 x 8 x 16 in concrete block") for i in cold.items)
    assert "2 stories" in cold.title


def test_the_words_reach_it():
    assert structure_for("a 24 by 32 house") == "house" and structure_for("a hen house") == "chicken_coop"
    assert structure_for("a dog house") == "" and structure_for("a greenhouse") == "hoop_house"
    assert _house_words({"structure": "two story house with a crawlspace in zone 5"}) == {
        "stories": 2, "foundation": "crawlspace", "climate_zone": 5}
    assert sizes_for("house", {"size": "24 by 32"})["width_ft"] == 24
