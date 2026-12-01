"""
tests.test_print_catalog
==========================

The print catalog (core/print_catalog.py): every item builds at its default sizes and fits the printer's bed, a size
out of its range is said and never stretched, a part too big for the bed is refused, making one writes its STL files in
his prints folder without overwriting an earlier one (the slicer stood in for), each has a picture in the theme's own
colour, and his words name the right item, homestead parts first; the hoop house cross connector's plate is square
so two halves bolt crossed, and his words size it.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from core import print_catalog, slicing


@pytest.fixture
def home(tmp_path, monkeypatch):
    """A context whose prints folder is the test's, with the slicer stood in for (no Bambu Studio in a test)."""
    monkeypatch.setattr(slicing, "slice_files", lambda paths, name, run=None: "Sliced (stand-in).")
    return SimpleNamespace(home_dir=tmp_path)


def test_every_item_builds_at_its_defaults_and_fits_the_bed():
    for item in print_catalog.ITEMS:
        got = print_catalog.build(item.id)
        assert got["parts"] and all(tris for _, tris in got["parts"]), item.id
        assert max(got["outside"]) <= print_catalog.BED and got["volume_cm3"] > 0, item.id
    assert [a for a, _ in print_catalog.AREAS][:3] == ["greenhouse", "garden", "chickens"]  # the homestead first


def test_a_size_out_of_range_is_said_and_a_part_too_big_for_the_bed_refused():
    with pytest.raises(ValueError, match="pipe's outside diameter is from 12 to 60 mm"):
        print_catalog.build("film-clip", {"pipe": 200})
    with pytest.raises(ValueError, match="is a number"):
        print_catalog.build("label", {"width": "wide"})
    assert print_catalog.build("egg-rack", {"columns": 5, "rows": 5})["outside"][:2] == (240.0, 240.0)


def test_a_film_clip_grips_its_pipe_and_a_seed_pot_drains():
    clip = print_catalog.build("film-clip", {"pipe": 23.4})
    assert clip["outside"][0] == pytest.approx(23.4 - 0.6 + 6)  # a little under the pipe inside: it grips
    pot = print_catalog.build("seed-pot")
    slats = (len(pot["parts"][0][1]) - 48 * 8) // 12  # the wall is a 48-sided ring; the rest is the floor's slats
    assert slats >= 5 and pot["outside"] == (50, 50, 60)  # slats with drainage gaps between, not a solid disc


def test_making_one_writes_its_files_and_never_overwrites_an_earlier_one(home):
    said = print_catalog.make(home, "film-clip", {"pipe": 23.4})
    assert said.startswith("Made hoop-house-film-clip.stl:") and "Print it in PETG" in said
    again = print_catalog.make(home, "film-clip", {})
    assert again.startswith("Made hoop-house-film-clip-2.stl:")
    two = print_catalog.make(home, "enclosure", {"length": 60, "width": 40, "height": 25})
    assert "sensor-enclosure-box.stl, sensor-enclosure-lid.stl" in two
    assert (home.home_dir / "prints" / "hoop-house-film-clip.stl").read_bytes()[80:84] != b"\0\0\0\0"


def test_each_item_has_a_picture_in_the_themes_own_colour():
    picture = print_catalog.preview("egg-rack")
    assert picture.startswith("<svg") and "currentColor" in picture and "#" not in picture
    assert print_catalog.preview("nothing") == ""


def test_his_words_name_the_item_and_by_voice_it_is_listed_and_made(home):
    from core.actions import ACTION_TYPES
    from core.assistant_printer_actions import _print_catalog

    assert print_catalog.named("a hoop house film clip").id == "film-clip"
    assert print_catalog.named("an egg rack for the fridge").id == "egg-rack"
    assert print_catalog.named("a bench") is None
    assert _print_catalog(home, {}).startswith("I can make and print: Greenhouse: hoop house film clip, seed starting "
                                               "pot")
    assert _print_catalog(home, {"item": "pipe clip", "sizes": {"pipe": 26.7}}).startswith("Made pipe-wall-clip.stl")
    assert ACTION_TYPES["printcatalog.make"].describe(home, {"item": "label"}).startswith(
        "Make a plant label stake (25 x 120 x 2.4 mm)")


def test_a_hoop_house_cross_connector_is_square_so_two_halves_bolt_either_way_and_his_words_size_it():
    from core import print_catalog

    got = print_catalog._MAKERS["cross-clamp"]({"pipe": 23.4, "wall": 4})
    width, depth, height = got["outside"]
    assert width == height == 23.8 + 8 + 24  # the plate square: a quarter turn lines the corner holes up
    found = print_catalog.suggest("I need hoop house pipe connectors for the purlin on 3/4 inch EMT")
    assert found["item"].id == "cross-clamp" and found["sizes"] == {"pipe": 23.4}
    assert print_catalog.suggest("the greenhouse plastic blows loose on 1 inch emt hoops")["sizes"] == {"pipe": 29.5}
