"""
tests.test_junk_pile
======================

What he could build with what he's got (core/junk_pile.py, DEC-0310): his parts read from his words and his
inventory (each once, with where it was read); the builds he's ready for and one part short of, a part filling one
role only and a part two builds share said; his land's say (too little wind, no creek measured); dangerous parts said
first; how to tell her what he has when there's nothing; every part's spoken name finds that part and every suggested
question reaches its tool; and the route takes two parts or his junk, never one part (salvage_part's), dinner, scrap wood, or "what can I build with
what I have?" (the plans shelf's).
Also the parts finder's longest-match rule (core/salvage_parts.find).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn
from core import junk_pile as jp
from core import salvage_parts as sp


def _inventory(*items):
    """A context whose household inventory holds these (name, notes, quantity)."""
    made = [SimpleNamespace(name=n, notes=notes, quantity=q) for n, notes, q in items]
    return SimpleNamespace(inventory=SimpleNamespace(all_items=lambda: made))


def test_his_parts_come_from_his_words_and_his_inventory_each_once_with_where_they_were_read():
    context = _inventory(("Old treadmill", "motor still works", 1), ("Car battery", "", 1), ("Bike", "", 0))
    have = jp.on_hand(context, "I've got an old bike and a car battery")
    assert [(p.key, where) for p, where in have] == [("bicycle", "you said"), ("car_battery", "you said"),
                                                      ("treadmill_motor", "your inventory's Old treadmill")]
    assert jp.on_hand(SimpleNamespace(), "") == []


def test_the_builds_he_is_ready_for_and_one_part_short_of_never_one_part_in_two_roles():
    found = {b.key: (filled, missing) for b, filled, missing in jp.matches(["bicycle", "treadmill_motor", "car_battery"])}
    assert found["pedal"] == ([("a bike", "bicycle"), ("a generator", "treadmill_motor"), ("a battery", "car_battery")],
                              [])
    assert found["wind"][1] == ["blade stock"] and found["creek"][1] == []
    assert "rocket" not in found and "filter" not in found
    assert [b.key for b, _, _ in jp.matches(["treadmill_motor"])] == ["creek"]  # a windmill would be two short
    order = [b.key for b, _, m in jp.matches(["bicycle", "treadmill_motor", "car_battery", "barrel"]) if not m]
    assert order[0] == "pedal" and order[-1] == "filter"  # the bigger builds first


def test_the_whole_answer_reads_plainly_with_his_land_and_shared_parts():
    said = jp.say(SimpleNamespace(), "I've got an old bike, a treadmill motor, a car battery and some bricks",
                  records={"average_wind_mph": 5})
    assert said.startswith("What you have: a bicycle, a treadmill motor, a car battery and bricks.")
    assert ("Ready: a pedal generator, from your bicycle, treadmill motor and car battery; you'd also want a diode, a "
            "fuse and a stand. Say \"teach me to build a bike generator\" for the step-by-step build. Ask \"could I "
            "make a bike generator with a treadmill motor\" for the numbers.") in said
    assert "Ask \"could I build a rocket stove out of bricks\"" in said
    assert "One part short: a windmill: you have your treadmill motor and car battery, and need blade stock." in said
    assert "average wind of 5 mph is below about 7" in said
    assert "Only if you have a creek: measure its fall and flow first." in said
    assert "Some of these share your car battery and treadmill motor" in said


def test_dangerous_parts_come_first_and_nothing_says_how_to_tell_her():
    said = jp.say(SimpleNamespace(), "I have some 18650 cells and a microwave transformer", records={})
    assert said.splitlines()[1].startswith("Careful first: ")
    assert "can't be put out with water" in said
    assert jp.say(SimpleNamespace(), "", records={}).startswith("I don't see any salvage parts yet.")


def test_every_parts_spoken_name_finds_it_and_every_suggested_question_reaches_its_tool():
    by = {p.key: p for p in sp.PARTS}
    for part in sp.PARTS:
        assert sp.find(jp.short(part))[0].key == part.key, part.key
    for build in jp.BUILDS:
        for key in sorted(build.roles[min(build.ask_role, len(build.roles) - 1)][1]):
            ask = build.ask.format(part=jp._a(jp.short(by[key])))
            ask += ", the water is 30 ft down" if build.key == "water" else ""
            assert assistant_turn._own_tool_for(SimpleNamespace(), ask), ask


def test_the_longest_name_he_said_wins_whatever_its_patterns_length():
    assert [p.key for p in sp.find("a windshield washer pump and a car battery")] == ["washer_pump_12v", "car_battery"]
    assert [p.key for p in sp.find("a deep-well submersible pump")] == ["well_submersible"]
    assert [p.key for p in sp.find("a washer pump")] == ["washer_drain_pump"]


def test_the_route_takes_two_parts_or_his_junk_never_one_part_dinner_or_scrap_wood():
    def route(words):
        found = assistant_turn._own_tool_for(SimpleNamespace(), words)
        return found[0] if found else None

    for words in ("I have a bike, a treadmill motor and a car battery, what can I build?",
                  "what can I build with my junk?", "what could I make out of the scrap pile?",
                  "what can I build with a treadmill motor and a car battery?",
                  "what can I do with the scrap in the barn?",
                  "I've got an old water heater and a sliding glass door. what could I make with them?"):
        assert route(words) == "salvage_from_parts", words
    assert route("what can I build with a treadmill motor?") == "salvage_part"
    assert route("what can I build with what I have?") != "salvage_from_parts"  # the plans shelf's (core/buildable.py)
    for words in ("what can I make for dinner?", "what can I do with my time?", "what can I make with chicken and rice?",
                  "what can I make with my 3d printer?", "what could I build with scrap wood?"):
        assert route(words) != "salvage_from_parts", words
