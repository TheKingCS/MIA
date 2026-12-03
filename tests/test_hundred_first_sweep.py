"""
tests.test_hundred_first_sweep
================================

A fencing-and-lumber sweep (2026-12-02): T-posts for a run, barbed or electric wire, a fence's cost a foot, how far
apart posts go, stickering and drying lumber, land to feed a family, a family garden's space and a goat's milk each
went to the model ("how many t posts for a 300 foot fence?" got a wood privacy fence, a fence's cost a foot asked "a
10 by 12 fence"); now each is answered in code, a farm fence by core/build_calcs.farm_fence.
"""

from __future__ import annotations

from types import SimpleNamespace as E

import core.region as region
from core import assistant_turn, build_calcs, shop_facts
from core.assistant_plan_actions import _run_feet, cost_reply, farm_fence_reply, materials_reply


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_a_farm_fences_materials():
    """Woven by default, barbed and electric by name: T-posts at their spacing (none in a gate's opening), an H-brace at each end, corner and gate
    side, the wire in rolls, clips or insulators; a quarter mile is 1,320 ft."""
    woven = build_calcs.farm_fence(300)
    assert woven.title == "300 ft woven wire fence"
    rows = {i.name: i.qty for i in woven.items}
    assert rows["6 ft studded steel T-posts"] == 29 and rows["treated wood posts, 6 to 8 in x 8 ft"] == 4
    assert rows["47 in woven field fence"] == 1 and rows["T-post clips"] == 145
    barbed = {i.name: i.qty for i in build_calcs.farm_fence(1000, "barbed").items}
    assert barbed["6 ft studded steel T-posts"] == 83 and barbed["12.5 ga barbed wire"] == 4
    hot = build_calcs.farm_fence(1320, "electric", gates=2)
    rows = {i.name: i.qty for i in hot.items}
    assert rows["6 ft studded steel T-posts"] == 62 and rows["treated wood posts, 6 to 8 in x 8 ft"] == 12
    assert rows["T-post insulators"] == 186 and rows["insulated gate handles"] == 6 and rows["farm gates"] == 2
    assert any("never barbed wire" in note for note in hot.notes)


def test_a_farm_fence_asked():
    """His words give the run, its kind and its corners and gates; a wood fence keeps the wood list; rail isn't hers."""
    said = materials_reply(E(), "how many t posts for a 300 foot fence?")
    assert said.startswith("300 ft woven wire fence:")
    assert materials_reply(E(), "how much barbed wire for a 1000 foot fence?").startswith("1000 ft 4-strand barbed wire fence")
    assert materials_reply(E(), "how many t-posts for a quarter mile of electric fence with 2 gates?").startswith(
        "1320 ft 3-strand electric fence")
    assert materials_reply(E(), "how much woven wire for a 660 ft goat fence with 3 corners?").startswith(
        "660 ft woven wire fence")
    assert materials_reply(E(), "how much electric fence wire do I need?").startswith("Woven wire goes on T-posts every 10 ft")
    assert materials_reply(E(), "how many fence posts for 200 feet?").startswith("200 ft fence, 6 ft tall")
    assert materials_reply(E(), "how many posts for a 100 foot split rail fence?") is None
    assert farm_fence_reply("a 2 strand electric fence 500 feet").startswith("500 ft 2-strand electric fence")


def test_a_farm_fence_the_review_found():
    """What he has, bought, prices or a charger carries is never a list; the run is the longest length, a mile's
    fraction counted, a spacing used; posts asked with the kind named; gates take T-posts and wire out; one roll."""
    for words in ("how much barbed wire did i buy", "how many rolls of barbed wire do i have",
                  "how much barbed wire is left in the barn", "how much electric fence wire can my charger handle",
                  "how much barbed wire costs at tractor supply"):
        assert materials_reply(E(), words) is None, words
    for words, run in (("a 1/4 mile barbed fence", 1320), ("a 1/2 mile electric fence", 2640),
                       ("a quarter of a mile", 1320), ("three quarters of a mile", 3960), ("two miles", 10560),
                       ("a 2 mile fence with 6 ft t-posts", 10560), ("an 8 foot deer fence 400 feet", 400),
                       ("1,000 ft", 1000)):
        assert _run_feet(words) == run, words
    assert materials_reply(E(), "how many t-posts for 300 feet of barbed wire").startswith("300 ft 4-strand barbed")
    assert materials_reply(E(), "how many t posts for 400 feet of hot wire with 2 wires").startswith(
        "400 ft 2-strand electric")
    assert "every 12 ft" in materials_reply(E(), "how many t posts for a 660 ft fence 12 ft apart")
    assert materials_reply(E(), "how many t-posts for a 4 ft woven fence 300 feet").startswith("300 ft woven wire")
    gated = {i.name: i for i in build_calcs.farm_fence(300, "barbed", gates=2).items}
    assert gated["6 ft studded steel T-posts"].qty == 20 and gated["12.5 ga barbed wire"].unit.startswith("roll (")
    one = build_calcs.farm_fence(200, "electric", strands=1).to_text()
    assert "1 roll (1,320 ft" in one and "(1 strand)" in one and "about 1 coil of 4,000 ft" in one


def test_a_fence_by_the_foot_only_for_a_new_ones_price():
    """Painting, mending, where it runs, his own past one and a fence's foot of ground are never the price table."""
    for words in ("how much does it cost per foot to paint a fence", "how much does it cost to repair a fence per foot",
                  "can i run the fence a foot from my neighbor's", "how much did my fence cost per foot"):
        said = cost_reply(E(), words)
        assert said is None or not said.startswith("A fence by the running foot"), words
    assert cost_reply(E(), "what does fence cost a foot?").startswith("A fence by the running foot")


def test_a_fence_by_the_foot():
    """A fence's cost a foot by kind, yourself and built; outside the US in US dollars written as such."""
    for words in ("what does it cost to put up a fence per foot?", "how much does fencing cost per foot?"):
        said = cost_reply(E(), words)
        assert said.startswith("A fence by the running foot (typical late-2026 figures that vary by region): barbed "
                               "wire, 4 strands on T-posts $1 to $2 yourself, $2.50 to $5 built"), words
    real = region.country_of
    region.country_of = lambda context: "GB"
    try:
        said = cost_reply(E(), "how much does fencing cost per foot?")
    finally:
        region.country_of = real
    assert "(typical late-2026 US figures, in US dollars)" in said and "US$12 to US$20 yourself" in said
    assert cost_reply(E(), "how much would a 10 by 12 shed cost?").startswith("Materials for the 10 x 12 ft gable shed")


def test_posts_apart_stickering_and_drying_lumber():
    """Each reaches its shop rule; a stain's drying never does."""
    for words, start in (("how far apart should fence posts be?", "Fence post spacing"),
                         ("how far apart should t posts be?", "Fence post spacing"),
                         ("what's the t post spacing?", "Fence post spacing"),
                         ("how do I sticker lumber?", "Stickering lumber"),
                         ("how long does green lumber take to dry?", "Air-drying lumber"),
                         ("how long to dry lumber?", "Air-drying lumber"),
                         ("how long does it take to air dry lumber?", "Air-drying lumber"),
                         ("how long does it take lumber to dry?", "Air-drying lumber")):
        assert _route(words) == ("shop_rule", True), words
        assert shop_facts.shop_rule(words).startswith(start), words
    assert _route("how long does stain take to dry?") is None
    for words in ("how far apart are the posts", "how far apart should my posts be", "how far apart do posts go"):
        assert _route(words) is None and shop_facts.shop_rule(words) is None, words  # a deck's or a porch's too
    assert _route("how far apart should posts be for a fence?") == ("shop_rule", True)


def test_land_a_family_garden_and_a_goats_milk():
    """Land to feed a family, a family garden's space and a goat's milk said these ways reach their tools; land for
    goats and a goat's price never do."""
    for words, name in (("how much land to feed a family?", "land_needed"),
                        ("how many acres to feed a family of 4?", "land_needed"),
                        ("how much space for a family garden?", "food_plan"),
                        ("how much does a goat give in milk a day?", "livestock_yield")):
        assert _route(words) == (name, True), words
    assert _route("how much land to feed my goats?") is None
    assert _route("how much does a goat cost?") != ("livestock_yield", True)
