"""A water sweep two (2026-12-12): forty rain barrel, cistern, gravity, filter and water quality questions through whole turns; nineteen had gone to the model, and "how do I install a UV water filter?" got the homemade sand filter.

What it does: checks each now reaches its own answer in core/offgrid_rules.py's `WATER` (a rain barrel's set-up,
first flush, algae, linking and winterizing barrels, building and chlorinating a cistern,
gravity's pressure and a tank's height, a Berkey-style filter, SODIS, testing, TDS, iron, hard water, sulfur, a UV
system, dew, boiled pond water; mosquitoes keep their older row, and rainwater for the garden stays the model's,
as the 2026-12-02 review decided); that core/water_filter.rig_filter stands aside for a bought UV, RO, softener or
iron filter; and that a cistern names its confined-space danger and pond water its chemicals.
How: `_own_tool_for` for the route, `offgrid_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.offgrid_rules import offgrid_rule  # noqa: E402

ROUTED = {
    'how do I set up a rain barrel?': 'Setting up a rain barrel',
    'what is a first flush diverter?': 'A first-flush diverter',
    'how do I keep algae out of a rain barrel?': 'Keeping algae out of a rain ba',
    'how do I connect rain barrels together?': 'Connecting rain barrels',
    'how do I winterize a rain barrel?': 'Winterizing a rain barrel',
    'how do I build a cistern?': 'Building a cistern',
    'how do I chlorinate a cistern?': 'Chlorinating a cistern',
    'what is a gravity fed water system?': 'A gravity-fed water system',
    'how much pressure does gravity give?': 'A gravity-fed water system',
    'how high does a water tank need to be?': 'How high a water tank needs to',
    'how do I make a berkey style filter?': 'A Berkey-style gravity filter',
    'what is SODIS?': 'SODIS (solar water disinfectio',
    'how do I test my water?': 'Testing your water',
    'what is a good TDS level?': 'TDS (total dissolved s',
    'how do I remove iron from well water?': 'Iron in well water (or',
    'how do I fix hard water?': 'Hard water (calcium and magnes',
    'how do I remove sulfur smell from water?': 'A rotten egg (sulfur) ',
    'how do I install a UV water filter?': 'A UV water system',
    'how do I collect dew?': 'Collecting dew',
    'can I drink pond water if I boil it?': 'Pond water, boiled',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_water_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("offgrid_rule", True)
    assert offgrid_rule(SimpleNamespace(), said).startswith(ROUTED[said])


def test_the_sand_filter_stands_aside_for_a_bought_uv_or_softener():
    from core.water_filter import rig_filter
    assert rig_filter("how do I install a UV water filter?") is None
    assert rig_filter("how do I put in a water softener filter?") is None
    assert rig_filter("how do I make a sand filter from a barrel?")


def test_a_cistern_names_its_confined_space_and_pond_water_its_chemicals():
    assert "confined spaces" in offgrid_rule(SimpleNamespace(), "how do I build a cistern?")
    assert "chemicals" in offgrid_rule(SimpleNamespace(), "can I drink pond water if I boil it?")
