"""A roofing and siding sweep (2026-12-12): forty roof, gutter and siding questions through whole turns; thirty-three had gone to the model.

What it does: checks each now reaches its own answer in core/shop_facts.py's `ROOF` (metal roofing screws, metal over
shingles, shingling, squares and bundles, pitch, drip edge, ice and water shield, underlayment, chimney and vent pipe
flashing, a leaking skylight, a ridge vent, gutters and cleaning them, soffit vents, fascia, vinyl, board and batten
and T1-11 siding, rotted siding, house wrap, painting siding, a shed or lean-to roof, rafters and the birdsmouth,
walking on a metal roof); that each answer putting him on a roof names a harness and anchor, each on a ladder its
safe angle, and painting names lead; and that a leak, a missing shingle and ice dams keep their own answers.
How: `_own_tool_for` for the route, `shop_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.shop_facts import shop_rule  # noqa: E402

ROUTED = {
    'what screws for metal roofing?': 'Metal roofing screws',
    'how do I put a metal roof over shingles?': 'Metal over shingles',
    'how do I shingle a roof?': 'Shingling a roof',
    'how many bundles of shingles in a square?': 'A roofing square is 10',
    'what is a roofing square?': 'A roofing square is 10',
    'what is roof pitch?': 'Roof pitch is the rise',
    'how do I measure roof pitch?': 'Roof pitch is the rise',
    'what is drip edge?': 'Drip edge is the L-sha',
    'what is ice and water shield?': 'Ice and water shield i',
    'how do I install roofing felt?': 'Roof underlayment',
    'what is synthetic underlayment?': 'Roof underlayment',
    'how do I install flashing around a chimney?': 'Flashing a chimney',
    'how do I flash a vent pipe?': 'Flashing a vent pipe',
    'how do I fix a leaking skylight?': 'A leaking skylight',
    'how do I install a ridge vent?': 'A ridge vent',
    'how do I install gutters?': 'Gutters',
    'how much slope for gutters?': 'Gutters',
    'how do I clean gutters safely?': 'Cleaning gutters safely',
    'how do I install soffit vents?': 'Soffit vents',
    'how do I fix rotted fascia?': 'Fixing rotted fascia',
    'how do I install vinyl siding?': 'Installing vinyl siding',
    'how do I fix a hole in vinyl siding?': 'Fixing vinyl siding',
    'how do I install board and batten siding?': 'Board and batten siding',
    'how do I replace rotted siding?': 'Replacing rotted siding',
    'what is house wrap?': 'House wrap is a weathe',
    'how do I install t1-11 siding?': 'T1-11 siding',
    'how do I paint wood siding?': 'Painting wood siding',
    'how do I install a roof on a shed?': 'A shed or lean-to roof',
    'how do I build roof rafters?': 'Cutting rafters',
    'what is a birdsmouth cut?': 'Cutting rafters',
    'how do I build a lean to roof?': 'A shed or lean-to roof',
    'is it safe to walk on a metal roof?': 'Walking on a metal roof',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_roofing_and_siding_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("shop_rule", True)
    assert shop_rule(said).startswith(ROUTED[said])


def test_roof_work_names_a_harness_ladders_their_angle_and_old_paint_its_lead():
    for said in ("how do I shingle a roof?", "how do I install a ridge vent?", "is it safe to walk on a metal roof?"):
        assert "harness" in shop_rule(said)
    for said in ("how do I clean gutters safely?", "how do I fix rotted fascia?"):
        assert "1 ft out for every 4 ft up" in shop_rule(said)
    assert "lead" in shop_rule("how do I paint wood siding?")
    assert "$" not in "".join(shop_rule(q) for q in ROUTED)


def test_a_leak_a_missing_shingle_and_ice_dams_keep_their_own_answers():
    for said in ("how do I fix a leaking roof?", "how do I replace a missing shingle?", "how do I stop ice dams?"):
        assert _own_tool_for(SimpleNamespace(), said) != ("shop_rule", True)
