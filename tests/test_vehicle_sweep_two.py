"""A vehicle sweep (2026-12-11): forty upkeep, trouble and towing questions about a car or truck went through whole
turns with a stubbed model; 25 had gone to the model. Each now reaches core/truck_facts' TRUCK_HOW rows (a car that
won't start, brake fluid and pads, a headlight, wipers, coolant, an alternator's sounds, a battery tested and its
life, pulling to one side, getting unstuck, tire chains, hooking up and towing a trailer, its lights and bearings,
shaking and shaking when braking, an engine air filter, a tire plug, a syrup smell, winterizing, battery
terminals), checked before the older rows (whose tire change took "put on tire chains"). A bare "change my air
filter" may be the furnace's, so it stays away.
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn as at, truck_facts  # noqa: E402

VEHICLE = [
    "what tire pressure should I run?",
    "why won't my car start?",
    "how do I check my brake fluid?",
    "how do I change brake pads?",
    "how do I replace a headlight bulb?",
    "how do I replace wiper blades?",
    "how do I add coolant?",
    "how do I check my coolant?",
    "what does a bad alternator sound like?",
    "how do I test a car battery?",
    "how long does a car battery last?",
    "why is my car pulling to one side?",
    "how do I get unstuck from mud?",
    "how do I get unstuck in snow?",
    "how do I put on tire chains?",
    "how do I tow a trailer?",
    "how do I hook up a trailer?",
    "how do I check trailer lights?",
    "how do I grease trailer bearings?",
    "why is my truck shaking?",
    "how do I change my car's air filter?",
    "how do I fix a tire plug?",
    "what does it mean when my car smells like syrup?",
    "how do I winterize my truck?",
    "how do I clean battery terminals?",
    "why does my car shake when I brake?"
]
AWAY = [
    "how do I change my air filter?",
    "how do I get my truck?",
    "how do I test my patience?",
    "how do I get out of a bad mood?",
    "why won't my computer start?",
    "how do I replace my phone battery?",
    "how long does a phone battery last?",
    "why is my dog shaking?",
    "how do I tow the line at work?"
]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_vehicle_question_from_the_sweep_reaches_the_truck_table_and_gets_an_answer():
    for said in VEHICLE:
        assert _routed(said) == "truck_rule", said
        assert truck_facts.truck_rule(said), said


def test_questions_that_only_sound_like_them_stay_away():
    for said in AWAY:
        assert _routed(said) != "truck_rule", said


def test_each_question_gets_its_own_row_not_a_neighbour():
    rule = truck_facts.truck_rule
    assert rule("how do I put on tire chains?").startswith("Putting on tire chains")
    assert rule("why does my car shake when I brake?").startswith("Shaking when you brake")
    assert rule("why is my truck shaking?").startswith("A shaking truck")


def test_the_vehicle_answers_put_their_dangers_in():
    rule = truck_facts.truck_rule
    assert "jack stands" in rule("how do I change brake pads?")
    assert "Never open a hot radiator" in rule("how do I add coolant?")
    assert "deadly to children" in rule("how do I add coolant?")
    assert "hydrogen" in rule("how do I test a car battery?")
    assert "never a bumper" in rule("how do I get unstuck from mud?")
    assert "never the sidewall" in rule("how do I fix a tire plug?")
    assert "Coolant is poison" in rule("what does it mean when my car smells like syrup?")
    assert "safety chains" in rule("how do I hook up a trailer?")
