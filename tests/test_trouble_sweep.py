"""A sweep of homestead trouble (2026-12-10): forty "something's wrong on the place" questions went through whole
turns with a stubbed model. A smell of rotten eggs in the well water had been taken for a gas leak ("leave now"), gas
heard hissing had no words at all, and the trouble her tables already had first steps for went to the model.

The emergency floor (core/first_aid_floor) stays wide: only the water's own smell is taken out, and the hissing is
added; the well water's two troubles are core/fix_rules'; the animals' (something killing the hens, a pecked hen, a
snake in the coop, a dog after the goats) core/animal_care's, by a route that never takes a request; a tornado
warning is shelter now (core/storm_ready.TORNADO_NOW) and "a storm is coming" the storm checklist. A second round:
a battery or inverter smoking is a fire on the floor, and a hot battery, solar not charging, an electric fence, a
septic backing up (core/fix_rules), an egg still good and bees swarming (core/animal_facts) reach code.
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_care, animal_facts, assistant_turn as at, first_aid_floor, fix_rules, storm_ready  # noqa: E402

ROUTED = [
    ("my well water smells like rotten eggs", "fix_rule"),
    ("my well water is cloudy after the rain", "fix_rule"),
    ("why does my hot water smell like rotten eggs?", "fix_rule"),
    ("something is killing my chickens at night, what is it?", "animal_care"),
    ("a chicken has blood on its back, the others are pecking it", "animal_care"),
    ("how do I tell if a hen is egg bound?", "animal_care"),
    ("a dog keeps chasing my goats", "animal_care"),
    ("a snake is in my coop", "animal_care"),
    # the second round
    ("the battery bank is getting hot", "fix_rule"),
    ("my solar panels aren't charging", "fix_rule"),
    ("my electric fence isn't working", "fix_rule"),
    ("my septic is backing up", "fix_rule"),
    ("how do I tell if eggs are still good?", "animal_facts"),
    ("my bees are swarming", "animal_facts"),
]

REQUESTS = ["the batteries are full", "my battery is at 80 percent", "how much should I sell eggs for?",
            "remind me to vaccinate the goats tomorrow", "add trim goat hooves to my list",
            "schedule worming the goats for friday", "how many eggs did my chickens lay this week?"]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_trouble_question_from_the_sweep_reaches_the_tool_with_its_first_steps():
    for said, tool in ROUTED:
        assert _routed(said) == tool, said


def test_a_request_or_a_reading_is_never_taken_for_a_trouble_question():
    for said in REQUESTS:
        assert _routed(said) not in ("animal_care", "fix_rule", "animal_facts"), said


def test_the_waters_own_smell_of_rotten_eggs_is_sulfur_and_a_rooms_is_still_gas():
    for said in ("my well water smells like rotten eggs", "the hot water smells like rotten eggs"):
        assert first_aid_floor.detect(said) is None, said
    for said in ("the kitchen smells like rotten eggs", "the water heater smells like rotten eggs",
                 "the stove is hissing gas", "I hear gas hissing"):
        assert first_aid_floor.detect(said) == "gas", said
    answer = fix_rules.fix_rule(None, "my well water smells like rotten eggs")
    assert "hydrogen sulfide" in answer and "anode rod" in answer and "treat it as gas" in answer


def test_cloudy_well_water_after_rain_is_not_drunk_until_tested():
    answer = fix_rules.fix_rule(None, "my well water is cloudy after the rain")
    assert "Don't drink it" in answer and "coliform" in answer


def test_the_animals_trouble_answers_put_the_first_step_first():
    assert animal_care.care_rule(None, "a chicken has blood on its back, the others are pecking it").startswith(
        "A pecked, bleeding hen: take her out")
    assert "6 ft" in animal_care.care_rule(None, "a snake is in my coop")
    assert "animal control" in animal_care.care_rule(None, "a dog keeps chasing my goats")
    assert "raccoon" in animal_care.care_rule(None, "something is killing my chickens at night, what is it?")


def test_a_tornado_warning_is_shelter_now_and_a_storm_coming_is_the_checklist():
    assert at._TORNADO_NOW.match("there's a tornado warning") and at._TORNADO_NOW.match("the sirens are going off")
    assert not at._TORNADO_NOW.match("the tornado warning was scary last year")
    assert storm_ready.TORNADO_NOW.startswith("Take shelter now") and "mobile home" in storm_ready.TORNADO_NOW
    storm = at._STORM_READY.match("a storm is coming, what should I do to get ready?")
    assert storm and storm.group("coming") == "storm"


def test_a_smoking_battery_is_a_fire_and_a_hot_one_gets_its_dangers_first():
    for said in ("the battery is smoking", "the battery bank is smoking", "the inverter is smoking"):
        assert first_aid_floor.detect(said) == "fire", said
    hot = fix_rules.fix_rule(None, "the battery bank is getting hot")
    assert hot.startswith("A battery that's hot: if it's swelling") and "never water on a lithium fire" in hot
    assert "connect the battery first" in fix_rules.fix_rule(None, "my solar panels aren't charging")
    assert "Turn the charger off" in fix_rules.fix_rule(None, "my electric fence isn't working")
    assert "stop using water now" in fix_rules.fix_rule(None, "my septic is backing up")


def test_eggs_and_a_swarm_get_their_fixed_answers():
    assert "floats, throw it out" in animal_facts.say(SimpleNamespace(), "how do I tell if eggs are still good?")
    assert "Don't spray them" in animal_facts.say(SimpleNamespace(), "my bees are swarming")
