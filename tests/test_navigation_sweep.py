"""A navigation sweep (2026-12-12): forty map, compass, finding-north, signalling and getting-home questions through whole turns; thirty-three had gone to the model.

What it does: checks each now reaches its own answer in core/woods_rules.py (`NAV`: declination, following a
bearing, orienting a map, triangulating, UTM, latitude and longitude, north by the stars, south below the equator,
a watch and a shadow stick, a pace count and ranger beads, signalling, a signal fire and mirror, the distress
signal, ground-to-air signs, a whistle, a trip plan, night and fog, handrailing, aiming off, GPS with no service,
offline maps, the horizon, time and daylight by the sun, crossing a river and a storm's distance; topo maps and not
getting lost keep their older rows), and that crossing a river and a storm keep their safety.
How: `_own_tool_for` for the route, `woods_rule` for the answer. The compass's own use, a bearing taken and
declination set stay with the bushcraft lesson, which runs first.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

ROUTED = {
    'how do I read a topographic map?': 'Reading a topo map: contour li',
    'what is magnetic declination?': 'Magnetic declination is the an',
    'how do I follow a bearing?': 'Following a bearing: set the b',
    'how do I orient a map?': 'Orienting a map: lay it flat, ',
    'how do I triangulate my position?': 'Finding your position (triangu',
    'what do contour lines mean?': 'Reading a topo map: contour li',
    'how do I read UTM coordinates?': 'Reading UTM coordinates: the m',
    'how do I read latitude and longitude?': 'Latitude and longitude: latitu',
    'how do I find north without a compass?': 'Finding north without a compas',
    'how do I find north with the stars?': 'Finding north by the stars: fi',
    'how do I find south in the southern hemisphere?': 'Finding south in the southern ',
    'how do I use a watch as a compass?': 'A watch as a compass (an analo',
    'how do I use the shadow stick method?': 'The shadow-stick method: push ',
    'how do I estimate distance walking?': 'A pace count measures distance',
    'how do I count paces?': 'A pace count measures distance',
    'what is a pace count?': 'A pace count measures distance',
    'how do I make a ranger bead pace counter?': 'Ranger beads (a pace counter):',
    'what should I do if I get lost in the woods?': 'Lost in the woods: STOP. Stop ',
    'how do I signal for help in the woods?': 'Signalling for help: threes me',
    'how do I make a signal fire?': 'A signal fire: build it in an ',
    'how do I use a signal mirror?': 'A signal mirror: hold it under',
    'what is the international distress signal?': 'The international distress sig',
    'what is the ground to air signal for help?': 'Ground-to-air signals: make th',
    'how do I use a whistle for help?': 'A whistle for help: three long',
    'how do I avoid getting lost hiking?': 'Not getting lost: tell someone',
    'how do I leave a trip plan?': 'A trip plan: leave it with som',
    'how do I navigate at night?': 'Navigating at night: better no',
    'how do I navigate in fog?': 'Navigating in fog or a whiteou',
    'what is handrailing in navigation?': 'Handrailing is following a lon',
    'what is aiming off?': 'Aiming off: when heading for a',
    'how do I use a GPS without cell service?': 'GPS without cell service: your',
    'how do I download offline maps?': 'Offline maps: before you go, w',
    'how far can I see to the horizon?': 'How far you can see to the hor',
    'how do I tell time by the sun?': 'Telling time by the sun: the s',
    'how many hours of daylight are left by hand?': 'Daylight left by hand: stretch',
    'how do I cross a river safely?': "Crossing a river: not if it's ",
    'how do I estimate how far away a storm is?': 'How far away a storm is: count',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_navigation_question_reaches_its_own_answer(question):
    """Routed to woods_rule, and answered by its own row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("woods_rule", True)
    assert woods_rule(SimpleNamespace(), question).startswith(ROUTED[question])


def test_a_fast_river_above_the_knees_is_not_crossed():
    """Knee-deep moving water knocks people down: the answer says wait, find another spot or turn back."""
    said = woods_rule(SimpleNamespace(), "how do I cross a river safely?")
    assert "above your knees" in said and "turn back" in said and "flooded water" in said


def test_a_storm_inside_thirty_seconds_sends_you_indoors():
    """Flash to bang under 30 seconds is within lightning's reach."""
    said = woods_rule(SimpleNamespace(), "how do I estimate how far away a storm is?")
    assert "get indoors" in said and "30 minutes after the last thunder" in said
