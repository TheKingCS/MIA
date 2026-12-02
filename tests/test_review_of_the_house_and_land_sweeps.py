"""
tests.test_review_of_the_house_and_land_sweeps
=================================================

A fresh review of the house, garage and land sweeps (2026-12-02) found numbers read from the wrong place and words
matched to the wrong thing: "1,000 foot" read as 0, '6" deep' as 4 in, a foundation's footprint as one wall, "3
walls" as a 3 ft ceiling, "1/2 acre" as 2, any "mix ratio" (epoxy, nectar) as two-stroke oil, a car's air filter as
a furnace's, olive oil as a car's, a fish tank's gravel as a driveway's. Each case here is one it found.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, house_sums, maintenance_said, more_sums, shop_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_gravel_reads_commas_depths_and_widths_as_said():
    """A comma in a length, a depth in inches with a quote mark or in feet, a width and a length in words."""
    assert house_sums.gravel_needed(None, "how much gravel for a 1,000 foot driveway").startswith(
        "1000 by 10 ft (taken 10 ft wide), 4 in deep: about 123.5 cubic yards")
    assert ", 6 in deep: about 3.7" in house_sums.gravel_needed(None, 'how much gravel for a 10 by 20 pad 6" deep')
    assert ", 12 in deep" in house_sums.gravel_needed(None, "how much gravel for a 10 by 20 pad 1 foot deep")
    assert house_sums.gravel_needed(None, "how much gravel for a 100 foot driveway 12 feet wide").startswith(
        "100 by 12 ft, 4 in deep")
    assert house_sums.gravel_needed(None, "how much gravel for a 2 foot wide path 50 feet long").startswith(
        "50 by 2 ft")


def test_blocks_foundations_beds_bricks_and_the_mortar_count():
    """A foundation's walls around it, a bed's one course, a brick wall in bricks, "4 block wall" never a count."""
    assert "96 ft of wall, 3 ft high: about 341" in house_sums.blocks_needed(
        None, "how many blocks for a 24 by 24 foundation 3 feet high")
    assert "how tall?" in house_sums.blocks_needed(None, "how many blocks for a 30 by 40 foundation")
    assert "about 95 8x16 blocks" in house_sums.blocks_needed(None, "how much mortar for a 20 by 4 block wall")
    assert "modular bricks" in house_sums.blocks_needed(None, "how much mortar for a 10 by 4 brick wall")
    assert "about 18 8x16 blocks for 1 course" in house_sums.blocks_needed(
        None, "how many concrete blocks for a raised bed 4 by 8")
    assert "about 1 bag of" in house_sums.blocks_needed(None, "how many bags of mortar for 20 blocks")


def test_drywall_walls_counted_one_wall_and_a_room_s_size():
    """"3 walls" of a room, one wall's face, a 4x12 room in 4x8 sheets, "ft." read, a closet never negative."""
    said = house_sums.drywall_needed(None, "how much drywall for a 12 by 14 room, just 3 walls")
    assert said.startswith("A 12 by 14 room, 3 of its 4 walls, 8 ft ceilings") and "ceiling 1" not in said
    assert house_sums.drywall_needed(None, "how much drywall for a 4 by 8 wall").startswith(
        "A 4 by 8 ft wall, 32 sq ft: 1 sheet")
    assert "of 4x8 drywall" in house_sums.drywall_needed(None, "how much drywall for a 4x12 room")
    assert house_sums.drywall_needed(None, "how much drywall for a 12 ft. by 14 ft. room").startswith("A 12 by 14 room")
    assert "-" not in house_sums.drywall_needed(None, "how much drywall for a 1 by 1 closet").split(":")[1][:20]


def test_shingles_pitch_squares_and_a_house_s_floor():
    """A pitch said is used, squares are read, a house's floor area is said as one story."""
    assert "12/12 pitch" in house_sums.shingles_needed(None, "how many shingles for a 30 by 40 house with a 12/12 pitch")
    assert house_sums.shingles_needed(None, "how many shingles for a 25 square roof").startswith("About 2,500 sq ft")
    assert "one-story" in house_sums.shingles_needed(None, "how many shingles for the roof of a 1,200 sq ft home")


def test_two_stroke_amounts_and_only_engine_mixes():
    """2 1/2 gallons and a half gallon; epoxy, nectar, bleach and concrete never two-stroke oil."""
    assert "2.5 gallons: 6.4 oz" in shop_sums.two_stroke_mix(None, "how much oil for 2 1/2 gallons at 50 to 1")
    assert "0.5 gallons: 1.3 oz" in shop_sums.two_stroke_mix(None, "how much oil for a half gallon at 50:1")
    for words in ("what's the mix ratio for hummingbird nectar", "what's the mix ratio for bleach and water",
                  "what is the mix ratio for epoxy", "what's the mixture ratio for concrete",
                  "what's the ratio for 10:1 fertilizer"):
        assert _route(words) is None, words
    assert _route("what's the mix ratio for my chainsaw?") == ("two_stroke_mix", True)


def test_wire_aluminum_long_runs_and_never_a_car():
    """Aluminum two sizes up, a run with a comma read whole, a car's fuse and 12 volts left alone."""
    assert shop_sums.wire_for_amps(None, "what size aluminum wire for 30 amps").startswith("30 A: 8 gauge aluminum")
    assert "At 1,200 feet the voltage drop rules the size" in shop_sums.wire_for_amps(
        None, "what size wire for 30 amps 1,200 feet")
    for words in ("what size wire for a 30 amp fuse in my car", "what gauge wire for 12 volt 30 amp"):
        assert _route(words) is None, words


def test_upkeep_matches_the_thing_and_the_job():
    """Air filters by machine, gear and hydraulic oil, olive oil none, replacing before servicing, bar oil."""
    for words, start in (("how often should I change the air filter in my car", "A vehicle's engine air filter"),
                         ("how often should I change the air filter on my mower", "A small engine's air filter"),
                         ("how often should I change the gear oil on my tiller", "Gear oil and hydraulic fluid"),
                         ("how often should I change the hydraulic oil on my tractor", "Gear oil and hydraulic fluid"),
                         ("how often should I replace the water heater", "A tank water heater lasts"),
                         ("how often should I replace the chain on my chainsaw", "A chainsaw chain is replaced"),
                         ("how often should I change the bar oil on my chainsaw", "A chainsaw's bar oil")):
        assert maintenance_said.typical(words).startswith(start), words
    assert maintenance_said.typical("how often should I change the olive oil") is None


def test_land_fractions_strands_manure_counts_and_lookalikes():
    """1/2 and a quarter acre, strands counted, a dozen and "my chickens", the raw-manure rule on cool manure, and
    trees, aquariums and a hay sale left alone."""
    assert more_sums.fence_for_acres(None, "how much fence for 1/2 acre").startswith("0.5 acres")
    assert more_sums.fence_for_acres(None, "how much fence for a quarter acre").startswith("0.25 acres")
    assert "5 strands of barbed wire" in more_sums.fence_for_acres(None, "how much barbed wire for 5 acres with 5 "
                                                                         "strands")
    assert more_sums.manure_made(None, "how much manure do a dozen chickens make").startswith("12 chickens")
    assert more_sums.manure_made(None, "how much manure do my chickens make").startswith("Each chicken makes")
    assert "90 to 120 days" in more_sums.manure_made(None, "how much manure does a rabbit make?")
    assert more_sums.fruit_trees(None, "how many fruit trees for a family of 4 on 2 acres").startswith("For 4 people")
    for words in ("how many trees per acre", "how much gravel for a 55 gallon aquarium",
                  "how many bales for sale to my neighbor with cows"):
        assert _route(words) is None, words
    assert _route("how much manure do my 3 pigs make") == ("manure_made", True)
