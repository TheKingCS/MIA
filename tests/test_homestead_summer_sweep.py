"""The summer sweep: a homestead's garden, stock, bees, house and truck in the heat, in code.

What it is: the tests for a homestead summer sweep (2026-12-13), in which 12 of 30 everyday summer questions went
to the model, two questions asking how to prevent one ("how do I prevent heat stroke working outside?", "how do I
stop my hay from catching fire?") got an emergency's steps, and the watering time got the forecast's answer.
What it does: checks each one has a route and the answer recorded (the `SUMMER_GARDEN`, `SUMMER_STOCK`
and `SUMMER_CAR` tables, a heat-stroke row in fix_rules, an egg row and older rows); that a prevention
question asked alone is no emergency for the floor (first_aid_floor's `_PREVENT_ASKED`), while one said with
anything under way, after a pause or without one, still is; and that the teaching answer leaves prevention alone.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; the floor through
`kinds()` and `teach()`; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402
from core.first_aid_floor import kinds, teach  # noqa: E402
from core.fix_rules import fix_rule  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402
from core.land_rules import land_rule  # noqa: E402
from core.truck_facts import truck_rule  # noqa: E402
from core.water_system import water_rule  # noqa: E402

TOOLS = {"grow_rule": grow_rule, "animal_facts": say, "fix_rule": fix_rule, "house_fix": house_fix,
         "making_food": making_food, "land_rule": land_rule,
         "truck_rule": lambda _c, said: truck_rule(said), "water_rule": lambda _c, said: water_rule(said)}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'how do I keep my garden alive in a drought?': ('grow_rule', 'Keeping a garden alive in a dro'),
    'when is the best time of day to water the garden?': ('grow_rule', 'The best time to water is early'),
    'why are my tomatoes not setting fruit in the heat?': ('grow_rule', 'Tomatoes not setting fruit in t'),
    'how do I keep my bees from overheating?': ('animal_facts', 'Bees in the heat: bees cooling '),
    'how do I prevent heat stroke working outside?': ('fix_rule', 'Preventing heat stroke when you'),
    'how do I keep my barn cool?': ('animal_facts', 'Keeping a barn cool: air moving'),
    'how do I stop my hay from catching fire?': ('land_rule', 'Wet hay catches fire because mi'),
    'how do I know if hay is dry enough to bale?': ('land_rule', 'Drying hay before baling: usual'),
    'how do I keep ticks off my dog?': ('animal_facts', 'Keeping ticks off a dog: a vet-'),
    'how do I keep mosquitoes away from the house?': ('house_fix', 'Fewer mosquitoes in a yard: tip'),
    'how do I keep my well from running dry in summer?': ('water_rule', 'A well running low: sputtering '),
    'how do I save water on the homestead in a drought?': ('water_rule', 'Saving water at home: fix leaks'),
    'how do I keep my compost pile from drying out?': ('grow_rule', 'Compost drying out: it should f'),
    'how do I store eggs in hot weather?': ('making_food', 'Eggs in hot weather: collect th'),
    'how do I keep my car from overheating in summer?': ('truck_rule', 'Keeping a car from overheating '),
}

# asked ahead of time, alone: no emergency
AHEAD = ["how do I prevent heat stroke working outside?", "how do I stop my hay from catching fire?",
         "how do I prevent a chimney fire?", "how do I avoid carbon monoxide poisoning?", "how do I avoid heat exhaustion?"]
# the same openings with one under way: still the floor's
REAL = ["my hay is smoking, how do I stop it from catching fire?", "how do I prevent him from bleeding out?",
        "help, how do I prevent the fire spreading?", "how do I prevent heat stroke, he's collapsed",
        "how do I avoid choking, I can't breathe", "how do I prevent heat stroke? my friend is confused and not sweating",
        "how do I prevent the fire from spreading the kitchen is on fire", "how do I avoid choking I can't breathe",
        "how do I prevent heat stroke my friend is confused", "how do I avoid carbon monoxide the alarm is going off",
        "how do I prevent a chimney fire there are flames coming out"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_summer_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


@pytest.mark.parametrize("said", AHEAD)
def test_a_prevention_question_asked_alone_is_no_emergency(said):
    assert kinds(said) == []


@pytest.mark.parametrize("said", REAL)
def test_a_prevention_opening_with_one_under_way_is_still_an_emergency(said):
    assert kinds(said)


def test_the_teaching_answer_leaves_prevention_to_its_own_row():
    assert teach("how do I prevent heat stroke working outside?") is None
    assert teach("how do you treat heat stroke?")


def test_a_heat_lamp_in_the_barn_stays_off_the_cool_barn_row():
    assert not (say(SimpleNamespace(), "is a heat lamp safe in my barn?") or "").startswith("Keeping a barn cool")
