"""
tests.test_wood_plans
=======================

Furniture plans with lettered parts and an exploded drawing (core/wood_plans, Zac 2026-11-29, from the Woodsense app):
every plan's parts fit inside the piece and their board at every size it allows (or are said as edge-glued), the
letters run in order and the steps name them, sizes outside a plan's range are kept in it and said, the drawing has
three faces a box and one label a part, and the plans sit on the Library's shelf with their parts, steps and drawing.
The Fable review's: no two parts in the same space and every part touching the rest, the grain up a leg, the
planter's whole courses and floor on cleats with no interior screws, the shelf heights said, a size that isn't a number
refused, and the drawing seen from the front right with paired parts pulled apart.
"""

import itertools

import pytest

from core import plan_library, wood_plans as w


def _sizes(plan):
    """The plan's least, default and most sizes, every mix of them."""
    return set(itertools.product(*zip(plan.least, plan.size, plan.most)))


@pytest.mark.parametrize("plan", w.PLANS, ids=[p.id for p in w.PLANS])
def test_every_part_fits_inside_the_piece_at_every_size(plan):
    for W, D, H in _sizes(plan):
        got = w.worked(plan.id, W, D, H)
        for item in got["boxes"]:
            x, y, z, dx, dy, dz = item["box"]
            assert dx > 0 and dy > 0 and dz > 0, (plan.id, W, D, H, item)
            assert x >= -0.01 and y >= -0.01 and z >= -0.01, (plan.id, W, D, H, item)
            assert x + dx <= W + 0.01 and y + dy <= D + 0.01 and z + dz <= H + 0.01, (plan.id, W, D, H, item)


@pytest.mark.parametrize("plan", w.PLANS, ids=[p.id for p in w.PLANS])
def test_every_part_is_its_boards_thickness_and_fits_its_board_or_is_said_as_glued(plan):
    for W, D, H in _sizes(plan):
        got = w.worked(plan.id, W, D, H)
        for part, kind in zip(got["parts"], plan.parts):
            name, thick, board = w.STOCK[kind.stock]
            assert part["thickness"] == thick and part["stock"] == name
            if board is not None and part["width"] > board + 0.01:
                assert part["glued"] and any(f"({part['letter']})" in n and "edge-glue" in n for n in got["notes"])
            else:
                assert not part["glued"]
            if board is None:
                assert max(part["width"], part["length"]) <= 96 and min(part["width"], part["length"]) <= 48


def test_at_its_own_size_no_plan_needs_glued_boards_or_a_note():
    for plan in w.PLANS:
        got = w.worked(plan.id)
        assert got["notes"] == [] and not any(p["glued"] for p in got["parts"]), plan.id


def test_the_letters_run_in_order_and_every_step_names_parts_by_letter():
    for plan in w.PLANS:
        got = w.worked(plan.id)
        letters = [p["letter"] for p in got["parts"]]
        assert letters == [w.letter(i) for i in range(len(letters))]
        assert all("{" not in s for s in got["steps"]), plan.id
        named = {m for s in got["steps"] for m in letters if f"({m})" in s}
        assert named == set(letters), (plan.id, set(letters) - named)
    assert w.letter(0) == "A" and w.letter(25) == "Z" and w.letter(26) == "AA"


def test_a_size_outside_the_plan_is_kept_inside_it_and_said():
    got = w.worked("nightstand", 100, 2, 24)
    assert got["size"] == (30, 12, 24)
    assert got["notes"][0].startswith("Sized to 30 x 12 x 24 in: this plan works from 12 x 12 x 18 to 30 x 24 x 32")
    with pytest.raises(KeyError):
        w.worked("rocket-ship")


def test_a_wide_bench_says_to_edge_glue_and_buys_the_boards():
    narrow, wide = w.worked("entry-bench"), w.worked("entry-bench", 48, 18, 18)
    assert any("edge-glue 2 boards" in n for n in wide["notes"])
    bought = lambda got: sum(q * int(name.split(" x ")[1].split()[0])  # noqa: E731
                             for name, q, _ in got["buy"] if name.startswith("1x12"))  # feet of 1x12
    assert bought(wide) > bought(narrow)


def test_what_to_buy_has_the_wood_screws_and_finish():
    got = w.worked("coffee-table")
    names = [name for name, _, _ in got["buy"]]
    assert any(n.startswith("wood screws") for n in names) and any(n.startswith("sandpaper") for n in names)
    assert all(q > 0 for _, q, _ in got["buy"])
    assert ("3/4 in plywood 4x8", 1, "sheet") in w.worked("nightstand")["buy"]


def test_the_exploded_drawing_has_three_faces_a_box_and_one_label_a_part():
    for plan in w.PLANS:
        got = w.worked(plan.id)
        dw = w.exploded(got)
        assert len(dw["polygons"]) == 3 * len(got["boxes"])
        assert all(len(p["points"]) == 4 and p["face"] in ("top", "front", "side") for p in dw["polygons"])
        assert sorted(l["letter"] for l in dw["labels"]) == sorted(p["letter"] for p in got["parts"])
        x0, y0, x1, y1 = dw["box"]
        assert all(x0 <= x <= x1 and y0 <= y <= y1 for p in dw["polygons"] for x, y in p["points"])


def test_the_plans_sit_on_the_library_shelf_with_their_room():
    ids = {p["id"] for p in plan_library.BUILT_IN}
    assert {f"wood-{p.id}" for p in w.PLANS} <= ids
    assert all(p.room in w.ROOMS for p in w.PLANS)
    listed = w.shelf_entries()[0]
    assert listed["kind"] == "woodworking" and listed["calc"] == "wood:nightstand" and listed["room"] == "Bedroom"


def test_the_library_works_the_list_and_the_page_for_a_wood_plan():
    made = plan_library.calculate("wood:toy-box", width_in=30, depth_in=16, height_in=18)
    assert made.title.startswith("Toy box with a safe lid, 30 x 16 x 18 in") and made.cuts
    assert plan_library.calculate("wood:nightstand").title.startswith("Nightstand, 18 x 16 x 24 in")
    plan = next(p for p in plan_library.BUILT_IN if p["id"] == "wood-nightstand")
    extra = plan_library._wood(plan, {"width_in": 20})
    assert extra["room"] == "Bedroom" and extra["drawing"]["polygons"]
    assert extra["parts"][0]["letter"] == "A" and extra["parts"][0]["size"] == "3/4 in x 15 3/4 in x 23 1/4 in"
    assert plan_library._wood({"calc": "shed"}, {}) == {}


def _overlap(a, b):
    """How far two boxes share space along each axis (all three above zero: they're in the same space)."""
    return [min(a[k] + a[k + 3], b[k] + b[k + 3]) - max(a[k], b[k]) for k in range(3)]


@pytest.mark.parametrize("plan", w.PLANS, ids=[p.id for p in w.PLANS])
def test_no_two_parts_are_in_the_same_space_and_every_part_touches_the_rest(plan):
    for W, D, H in _sizes(plan):
        boxes = w.worked(plan.id, W, D, H)["boxes"]
        for i, j in itertools.combinations(range(len(boxes)), 2):
            shared = _overlap(boxes[i]["box"], boxes[j]["box"])
            assert not all(s > 0.01 for s in shared), (plan.id, (W, D, H), boxes[i], boxes[j])
        joined, reach = {0}, [0]
        while reach:
            i = reach.pop()
            for j in range(len(boxes)):
                if j not in joined and all(s > -0.01 for s in _overlap(boxes[i]["box"], boxes[j]["box"])):
                    joined.add(j)
                    reach.append(j)
        assert len(joined) == len(boxes), (plan.id, (W, D, H), [b for k, b in enumerate(boxes) if k not in joined])


def test_a_leg_panels_grain_runs_up_however_wide_it_is():
    stool = w.worked("step-stool")["parts"][0]
    assert (stool["name"], stool["width"], stool["length"]) == ("leg panel", 11, 8.25)
    bench = w.worked("entry-bench", 24, 20, 16)["parts"][0]
    assert (bench["width"], bench["length"], bench["glued"]) == (18, 15.25, True)
    assert w.size_of((0, 0, 0, 0.75, 11, 8.25), "1x12", "z") == (0.75, 11, 8.25)


def test_the_planter_is_whole_courses_on_a_floor_over_cleats_with_outdoor_screws():
    got = w.worked("planter-box")
    assert got["size"] == (24, 12, 11) and got["notes"] == []
    tall = w.worked("planter-box", 24, 12, 14)
    assert tall["size"] == (24, 12, 16.5) and tall["notes"][0].startswith("Sized to 24 x 12 x 16.5 in: whole")
    assert sum(1 for b in tall["boxes"] if b["letter"] == "A") == 6  # three courses a side, never a sliver
    names = [p["name"] for p in got["parts"]]
    assert names == ["long side", "end", "corner post", "floor cleat", "floor slat"]
    slats = [b["box"] for b in got["boxes"] if b["letter"] == "E"]
    assert abs(sum(s[3] for s in slats) + 0.25 * (len(slats) - 1) - (24 - 1.5)) < 0.01  # the floor filled
    bought = [name for name, _, _ in got["buy"]]
    assert "exterior screws (1 5/8 in)" in bought and not any(n.startswith("wood screws") for n in bought)
    assert not any("finish" in n for n in bought) and "never pressure-treated" in got["steps"][0]


def test_the_steps_say_the_heights_the_shelves_sit_at():
    assert "at the bottom, 14 5/8 in and 29 1/4 in up" in w.worked("over-toilet-shelf")["steps"][1]
    assert "(B) at 3 in up and the shelf (C) at 12 in up" in w.worked("nightstand")["steps"][1]
    assert w._at([0.0]) == "at the bottom"


def test_a_size_that_isnt_a_finite_number_is_the_plans_own_or_refused():
    assert w.worked("nightstand", float("nan"), 16, float("inf"))["size"] == (18, 16, 24)
    plan = next(p for p in plan_library.BUILT_IN if p["id"] == "wood-nightstand")
    for bad in ("nan", "inf", "-inf"):
        with pytest.raises(ValueError):
            plan_library.read_sizes(plan, {"width_in": bad})


def test_the_drawing_is_seen_from_the_front_right_and_pairs_pull_apart():
    assert w._project(1, 0, 0)[0] > 0 and w._project(0, 1, 0)[0] < 0  # right is right, the front comes toward you
    assert w._project(0, 1, 0)[1] > w._project(0, 0, 0)[1]  # the front is lower on the page: nearer
    got = w.worked("nightstand")
    dw = w.exploded(got)
    sides = [p for p in dw["polygons"] if p["letter"] == "A" and p["face"] == "top"]
    left, right = sorted(sides, key=lambda p: min(q[0] for q in p["points"]))
    assert max(q[0] for q in left["points"]) < min(q[0] for q in right["points"])
    moved = {b["box"][0] for b in got["boxes"] if b["letter"] == "A"}
    assert moved == {0, 18 - 0.75}  # the boxes themselves stay where they go; only the drawing pulls them apart
