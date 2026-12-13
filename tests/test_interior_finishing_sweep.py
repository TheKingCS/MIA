"""An interior finishing sweep (2026-12-13): forty everyday questions on walls, paint, floors and trim through whole turns; twenty-five had gone to the model.

What it does: checks each now reaches its own answer in core/house_fixes.py's `INTERIOR` (taping drywall, bathroom
board, a ceiling crack, primer, a dark color, cabinets, cutting in, a house's outside, stripping house paint, lead
paint, laminate and vinyl plank, hardwood, tile, a backsplash, baseboard, a door, crown molding, a heavy mirror,
shelves, a basement wall, a window, popcorn ceiling, wallpaper) or its older peeling paint row; that window screens
and furniture stripping keep their own answers; that lead paint's year follows the country, and that lead and asbestos
are said before any sanding or scraping.
How: `_own_tool_for` for the route, `house_fix` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import house_fixes  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.craft_rules import craft_rule  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402

ROUTED = {
    'how do I tape and mud drywall?': 'Taping and mudding drywall: bed',
    'what drywall should I use in a bathroom?': 'Drywall in a bathroom: moisture',
    'how do I fix a crack in the ceiling?': 'A crack in the ceiling: a hairl',
    'do I need primer before painting?': 'Primer: yes for new drywall or ',
    'how do I paint over a dark color?': 'Painting over a dark color: was',
    'how do I paint kitchen cabinets?': 'Painting cabinets: take the doo',
    'how do I paint trim without tape?': 'Cutting in without tape: a good',
    'how do I keep paint from peeling in the bathroom?': 'Fixing peeling paint: moisture ',
    'how do I paint the outside of my house?': "Painting a house's outside: was",
    'how do I strip old paint?': 'Stripping old house paint: A ho',
    'how do I test for lead paint?': 'A house built before 1978 (the ',
    'how do I install laminate flooring?': 'Laying laminate or vinyl plank:',
    'how do I install vinyl plank flooring?': 'Laying laminate or vinyl plank:',
    'how do I refinish hardwood floors?': 'Refinishing hardwood floors: a ',
    'how do I lay tile?': 'Laying tile: a solid, flat base',
    'how do I install a tile backsplash?': 'A tile backsplash: power off an',
    'how do I install baseboard?': 'Installing baseboard: find and ',
    'how do I hang a door?': 'Hanging a door: a prehung door ',
    'how do I install crown molding?': 'Crown molding: cut it upside do',
    'how do I hang a heavy mirror?': 'Hanging something heavy: into a',
    'how do I hang shelves?': 'Hanging shelves: find the studs',
    'how do I insulate a basement wall?': 'Insulating a basement wall: fix',
    'how do I replace a window?': 'Replacing a window: an insert (',
    'how do I fix popcorn ceiling?': 'A popcorn ceiling: test it for ',
    'how do I remove wallpaper?': 'Removing wallpaper: try peeling',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_wall_paint_and_floor_question_gets_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("house_fix", True)
    assert (house_fix(None, question) or "").startswith(ROUTED[question])


def test_window_screens_and_furniture_stripping_keep_their_own_answers():
    assert house_fix(None, "how do I replace a window screen?").startswith("Rescreening")
    assert house_fix(None, "how do I strip paint off a dresser?") is None
    assert craft_rule(None, "how do I strip paint off a dresser?").startswith("Stripping old finish")


def test_lead_paints_year_is_the_us_one_only_in_the_us(monkeypatch):
    import core.region as region
    monkeypatch.setattr(region, "country_of", lambda context: "US")
    assert "1978" in house_fix(SimpleNamespace(), "how do I test for lead paint?")
    monkeypatch.setattr(region, "country_of", lambda context: "GB")
    said = house_fix(SimpleNamespace(), "how do I test for lead paint?")
    assert "1978" not in said and "your country" in said


def test_lead_and_asbestos_come_before_any_scraping():
    stripping = house_fix(None, "how do I strip old paint?")
    assert stripping.index("lead") < stripping.index("scrape")
    assert "never dry-sand" in stripping
    popcorn = house_fix(None, "how do I fix popcorn ceiling?")
    assert popcorn.index("asbestos") < popcorn.index("scrape")
