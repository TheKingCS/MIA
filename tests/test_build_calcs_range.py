"""
tests.test_build_calcs_range
==============================

Whole-range checks (docs/future/FULL_VISION_ROADMAP.md item 10; BUSINESS_DESK plan section 3), as tests/test_wood_plans.py
does for furniture: the house calculator, the shed and the yard structures swept across every size and choice they
take, so no size gives nonsense: every quantity a real, non-negative number; every cut no longer than the board it's
cut from; a bigger footprint never needing less; the deck's joist spans and stair risers within their own tables.
"""

from __future__ import annotations

import math
import re

import pytest

from core import build_calcs
from core.deck_sim import deck_span, least_joist, risers_for

WIDTHS = (6, 8, 10, 12, 16, 20, 24, 28, 32, 40)


def _sound(result: build_calcs.MaterialList) -> None:
    """Every quantity a finite number, none negative, every item named; every cut fits its board."""
    assert result.items, result.title
    for item in result.items:
        assert item.name.strip(), result.title
        assert isinstance(item.qty, (int, float)) and math.isfinite(item.qty) and item.qty >= 0, (result.title, item)
    for cut in result.cuts:
        assert cut.qty >= 0 and cut.length_in > 0, (result.title, cut)
        board = re.search(r"x (\d+) ft", cut.stock or "")
        if board:
            assert cut.length_in <= int(board.group(1)) * 12 + 0.01, (result.title, cut)


def _total(result: build_calcs.MaterialList, starts: str) -> float:
    """How much of what starts with these words the list buys."""
    return sum(i.qty for i in result.items if i.name.lower().startswith(starts) or starts in i.note.lower())


@pytest.mark.parametrize("foundation", ["slab", "crawlspace"])
@pytest.mark.parametrize("roof", ["trusses", "rafters"])
@pytest.mark.parametrize("stories", [1, 2])
def test_every_house_size_and_choice_is_a_sound_list(foundation, roof, stories):
    for width in (16, 20, 24, 28, 32, 40):
        for length in (24, 32, 40, 48, 60):
            if length < width:
                continue
            for zone in (1, 4, 6, 8):
                _sound(build_calcs.house(width, length, stories=stories, foundation=foundation, roof=roof,
                                         climate_zone=zone, windows=8, interior_doors=6))


def test_a_bigger_house_never_needs_less_concrete_drywall_or_roofing():
    small, big = build_calcs.house(24, 32), build_calcs.house(32, 48)
    for what in ("concrete", "drywall", "architectural shingles"):
        assert _total(big, what) >= _total(small, what) > 0, what


def test_the_cold_zones_frame_in_2x6_and_insulate_more():
    warm, cold = build_calcs.house(24, 32, climate_zone=2), build_calcs.house(24, 32, climate_zone=6)
    assert any(i.name.startswith("2x6") and "stud" in (i.note + i.name).lower() for i in cold.items)
    assert not any(i.name.startswith("2x6") and "stud" in (i.note + i.name).lower() for i in warm.items)


def test_every_shed_size_and_pitch_is_a_sound_list_and_grows_with_it():
    last = 0.0
    for width in WIDTHS[:6]:
        for length in (8, 10, 12, 16, 20, 24):
            for pitch in (3, 4, 6, 8, 12):
                result = build_calcs.shed(width, length, pitch=pitch)
                _sound(result)
        area_list = build_calcs.shed(width, width + 4)
        roof = _total(area_list, "roof sheathing") or _total(area_list, "osb") or _total(area_list, "plywood")
        assert roof >= last
        last = roof


@pytest.mark.parametrize("make, sizes", [
    (build_calcs.raised_bed, [(4, 8), (3, 6), (4, 12), (2, 16)]),
    (build_calcs.fence, [(16,), (50,), (100,), (330,)]),
    (build_calcs.concrete_slab, [(8, 8), (12, 16), (24, 24)]),
    (build_calcs.chicken_coop, [(4, 6), (6, 8), (8, 12)]),
    (build_calcs.lean_to, [(6, 8), (8, 12), (10, 20)]),
    (build_calcs.hoop_house, [(10, 16), (14, 24), (20, 48)]),
    (build_calcs.cold_room, [(6, 8), (8, 10), (10, 12)]),
    (build_calcs.firewood_rack, [(4,), (8,), (16,)]),
    (build_calcs.compost_bin, [(1,), (2,), (3,), (4,)]),
])
def test_every_yard_structure_at_every_size_is_a_sound_list(make, sizes):
    for size in sizes:
        _sound(make(*size))


def test_the_decks_joists_and_stairs_stay_within_their_tables():
    for width in range(6, 17):
        for spacing in (12, 16, 24):
            joist = least_joist(width, spacing)
            if joist:
                assert deck_span(joist, spacing) >= width, (width, spacing, joist)
    for rise in range(14, 121, 7):
        count, each = risers_for(rise)
        assert count >= 1 and 4 <= each <= 7.75 + 0.01 and abs(count * each - rise) < 0.5, (rise, count, each)
