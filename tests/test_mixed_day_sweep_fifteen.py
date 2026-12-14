"""The fifteenth mixed day sweep: 30 troubles said like things done, each to its answer, none kept as done.

What it is: the tests for a fifteenth mixed sweep (2026-12-14), in which all 30 troubles said with the opening of
something done ("I put diesel in my gas truck", "I bought chicks and they're dying", "I put bleach and ammonia
together") went to the model, and many had been kept as done ("Noted": core/did_it.py), since a sentence starting
"I put", "I added" or "I bought" is taken as a command or a thing done.
What it does: checks each trouble has a route and its answer; that did_it keeps none of them (`_TROUBLE` after
`_TROUBLE_LEAD`) and still keeps the everyday ones, mended things included ("I fixed the leaking faucet"); that the
command check lets a trouble go on to its answer; that bleach mixed with ammonia or vinegar gets the shelter floor's
"leave the room" (and asking about it ahead doesn't); and that "I need to stop the bleeding" is the person floor's.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; did_it, the command check
and the floors are called directly; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_care, craft_rules, did_it, equipment_rules, first_aid_floor, fix_rules, house_fixes  # noqa: E402
from core import kitchen_making, land_rules, shelter_floor, truck_facts  # noqa: E402
from core.assistant_turn import _COMMAND_FIRST, _own_tool_for  # noqa: E402

TOOLS = {"fix_rule": lambda w: fix_rules.fix_rule(None, w), "truck_rule": truck_facts.truck_rule,
         "equipment_rule": lambda w: equipment_rules.equipment_rule(None, w),
         "making_food": lambda w: kitchen_making.making_food(None, w),
         "animal_care": lambda w: animal_care.care_rule(None, w), "land_rule": lambda w: land_rules.land_rule(None, w),
         "house_fix": lambda w: house_fixes.house_fix(None, w), "craft_rule": lambda w: craft_rules.craft_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'I put my back out': ('fix_rule', 'A pulled back muscle: keep mov'),
    'I put diesel in my gas truck': ('truck_rule', "Diesel in a gas engine: don't "),
    'I put gas in my diesel truck': ('truck_rule', "Gas in a diesel: don't start i"),
    'I put too much salt in the soup': ('making_food', 'Too much salt: add more of ever'),
    'I put the wrong oil in the mower': ('equipment_rule', 'The wrong oil in a small engin'),
    "I bought a used chainsaw and it won't start": ('fix_rule', "A small engine that won't star"),
    "I bought a goat and she's not eating": ('animal_care', 'A goat off its feed is serious'),
    "I bought chicks and they're dying": ('animal_care', 'Chicks dying: check the broode'),
    'I did something to my knee': ('fix_rule', 'A hurt knee: rest it, ice 15 t'),
    "I did the canning and the jars didn't seal": ('making_food', "Jars that didn't seal: check t"),
    'I put my hand on the electric fence': ('fix_rule', 'A jolt from an electric fence:'),
    'I added too much yeast': ('making_food', 'Too much yeast: the dough rise'),
    'I bought a house with a septic tank': ('house_fix', 'Living with a septic system: h'),
    'I put new tires on and the truck shakes': ('truck_rule', 'A shake after new tires is usu'),
    'I put the wrong fuel in my generator': ('equipment_rule', 'Wrong fuel in a small engine: '),
    "I did the oil change and now it's leaking": ('truck_rule', 'An oil leak: put cardboard und'),
    "I packed the wheel bearings and they're hot": ('truck_rule', 'A wheel bearing running hot: w'),
    'I put salt on the steps and the concrete is flaking': ('house_fix', 'Concrete flaking after salt is'),
    'I need to get the water out of my basement': ('house_fix', 'Water in the basement: stay ou'),
    "I put my chickens in the new coop and they won't go in": ('animal_care', "Chickens that won't go into a "),
    'I added a rooster and now the hens are bald': ('animal_care', 'Hens bald on the back and the '),
    'I got a tick on my dog': ('animal_care', 'A tick on your dog: grip it cl'),
    'I put too much fertilizer on the garden': ('land_rule', 'Too much fertilizer: water dee'),
    "I added lye to the water and it's getting hot": ('craft_rule', 'Lye getting hot in the water i'),
    'I need to know if this snake is venomous': ('house_fix', 'Snakes: treat any snake you ca'),
    "I bought a pressure canner and I'm scared to use it": ('making_food', 'A modern pressure canner used '),
    'I put a frozen turkey in the fryer': ('making_food', 'A frozen turkey in hot oil can'),
}

# everyday things done that must still be kept, the mended ones too
EVERYDAY = ["i put the kids to bed", "i did the canning",
            "i put new tires on the truck", "i did the oil change", "i fixed the leaking faucet",
            "i fixed the gate that won't close", "i repaired the smoking chimney cap",
            "i picked up the sick goat's medicine", "i put salt on the steps"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_trouble_said_like_a_thing_done_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", sorted(ROUTED) + ["I put bleach and ammonia together", "I added bleach to vinegar",
                                                   "I need to stop the bleeding"])
def test_a_trouble_is_never_kept_as_done(said):
    assert did_it.activities(said.lower())[0] == []


@pytest.mark.parametrize("said", EVERYDAY)
def test_everyday_things_done_are_still_kept(said):
    assert did_it.activities(said)[0] != []


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_a_trouble_passes_the_command_check(said):
    low = said.lower()
    assert not _COMMAND_FIRST.match(said) or did_it._HURT.search(low) or         (did_it._TROUBLE_LEAD.match(low) and did_it._TROUBLE.search(low))


@pytest.mark.parametrize("said", ["I put bleach and ammonia together", "I added bleach to vinegar",
                                  "I mixed bleach and ammonia", "I poured vinegar into the bleach"])
def test_cleaners_mixed_get_leave_the_room(said):
    assert (shelter_floor.answer(said) or "").startswith("Leave the room now")


@pytest.mark.parametrize("said", ["never mix bleach and ammonia?", "how do I clean with bleach?",
                                  "can I mix bleach and vinegar?", "I mixed bleach and water",
                                  "I added vinegar to the laundry", "I used bleach on the coop"])
def test_bleach_said_any_other_way_is_not_the_shelter_floors(said):
    assert shelter_floor.answer(said) is None


def test_i_need_to_stop_the_bleeding_is_the_person_floors():
    assert "bleeding" in first_aid_floor.kinds(first_aid_floor.normalised("I need to stop the bleeding"))


@pytest.mark.parametrize("said", ["I bled the brakes", "I need to stop the bleeding on the paint job"])
def test_bleeding_said_of_things_stays_quiet(said):
    assert first_aid_floor.kinds(first_aid_floor.normalised(said)) == []


def test_no_fifteenth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
