"""A home-repair sweep two (2026-12-11): forty everyday house repairs through whole turns; ten had gone to the model, and a house door that won't latch went to a car's latch.

What it does: checks each now reaches core/house_fixes.py with its own answer (a door that won't latch, a nail pop,
old caulk, painting a room and its finish, a loose stair railing, a shingle, a sagging gutter, a cracked concrete
step, sealing a driveway, peeling paint), that a car's or truck's door still gets the car's latch, that peeling paint
warns of lead, and that a car's peeling paint is never the house's. How: `_own_tool_for` for the route, `house_fix`
for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402

ROUTED = {
    "how do I fix a nail pop?": "Fixing a nail",
    "how do I remove old caulk?": "Removing old caulk:",
    "how do I paint a room?": "Painting a room:",
    "what paint finish for a bathroom?": "Paint finishes: flat",
    "how do I fix a loose stair railing?": "Fixing a loose",
    "how do I replace a shingle?": "Replacing a shingle:",
    "how do I fix a sagging gutter?": "Fixing a sagging",
    "how do I fix a cracked concrete step?": "Fixing a cracked",
    "how do I seal a driveway?": "Sealing an asphalt",
    "how do I fix peeling paint on the porch?": "Fixing peeling paint:",
    "how do I fix a door that won't latch?": "A door that"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_home_repair_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("house_fix", True)
    assert house_fix(None, said).startswith(ROUTED[said])


def test_a_car_or_truck_door_still_gets_the_cars_latch():
    assert _own_tool_for(SimpleNamespace(), "how do I fix a car door that won't latch?") == ("truck_rule", True)
    assert _own_tool_for(SimpleNamespace(), "how do I fix a truck door that won't close?") == ("truck_rule", True)


def test_peeling_paint_warns_of_lead_and_a_cars_paint_is_not_the_houses():
    assert "lead" in house_fix(None, "how do I fix peeling paint on the porch?")
    assert house_fix(None, "how do I fix peeling paint on my car?") is None
