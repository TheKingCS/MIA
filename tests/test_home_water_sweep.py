"""The home water sweep: everyday questions about a house's water answered in code.

What it is: the tests for a home water sweep (2026-12-13), in which 10 of 40 everyday questions about wells,
rainwater, treating water and household water went to the model.
What it does: checks each of those questions now has a route to water_rule and the answer recorded (water_system's
`RULES_TWO`, checked after `RULES`, and the older softener row), that the filter answers never let a filter stand
in for killing viruses, that a well's depth is never found by dropping something down it and starts with the
water level he gave MIA when there is one (`water_system.answer`), and that pump wiring is left to a professional.
How: `_own_tool_for` picks the tool and `water_system.water_rule` is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

from core import water_system
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how do I get rid of iron in well water?': 'Iron in well water: test first,',
    'how do I know if my well is going dry?': 'A well running low: sputtering ',
    'how deep is my well?': "A well's depth: the driller's w",
    'what is a berkey filter?': 'A Berkey is a brand of gravity ',
    'do water filters remove viruses?': 'Water filters and viruses: most',
    'what is a water softener?': 'A water softener swaps hard wat',
    'how do I know if I have hard water?': 'Hard water: white crusty scale ',
    'how much water does my household use?': 'How much water a household uses',
    'how do I save water at home?': 'Saving water at home: fix leaks',
    'why does my well pump keep turning on?': 'A well pump that keeps turning ',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_home_water_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("water_rule", True)
    assert water_system.water_rule(question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ["what is a berkey filter?", "do water filters remove viruses?"])
def test_a_filter_never_stands_in_for_killing_viruses(question):
    """Most filters pass viruses, so both answers send untreated water through a boil or disinfection too."""
    answer = water_system.water_rule(question)
    assert "boil" in answer and "virus" in answer.lower()


def test_a_wells_depth_is_never_found_by_dropping_something_down_it():
    """A dropped weight can foul the pump and the water, so the answer says not to."""
    assert "Don't drop anything down a well" in water_system.water_rule("how deep is my well?")


def test_a_short_cycling_pump_starts_with_the_breaker_off_and_leaves_wiring_to_a_pro():
    """A well pump is wired to mains power, so the answer turns it off first and leaves the switch's wiring alone."""
    answer = water_system.water_rule("why does my well pump keep turning on?")
    assert "pump's breaker off" in answer
    assert "Leave wiring and the pressure switch to an electrician" in answer


def test_his_wells_depth_starts_with_the_water_level_he_gave(monkeypatch):
    """When he has told MIA his well's water level, the depth answer says it first, as the water's level, not the depth."""
    from core import improvise

    monkeypatch.setattr(improvise, "land_records", lambda context: {"well_depth_ft": 35.0})
    answer = water_system.answer(SimpleNamespace(), "how deep is my well?")
    assert answer.startswith("You told me the water in your well sits about 35 ft down; the well itself goes deeper.")
    assert "driller's well log" in answer


def test_without_a_water_level_the_depth_answer_is_the_general_one(monkeypatch):
    """With nothing kept, the answer is water_rule's own; other questions are never changed."""
    from core import improvise

    monkeypatch.setattr(improvise, "land_records", lambda context: {})
    assert water_system.answer(SimpleNamespace(), "how deep is my well?").startswith("A well's depth:")
    monkeypatch.setattr(improvise, "land_records", lambda context: {"well_depth_ft": 35.0})
    assert water_system.answer(SimpleNamespace(), "what is a berkey filter?").startswith("A Berkey")
