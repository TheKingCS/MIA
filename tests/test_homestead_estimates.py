"""
tests.test_homestead_estimates
================================

A sixth live sweep's questions, worked out in code (core/homestead_estimates.py, 2026-12-01): canning plants, a
generator's and a battery's size from his loads, a wood stove's cords a winter, a propane tank, his hens in winter, a
pig, a well and chickens on an acre; and his words reach each.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, food_plan, homestead_estimates as h, power_picture


def _loads(monkeypatch):
    """Two loads of his: a well pump and a freezer."""
    monkeypatch.setattr(power_picture, "loads", lambda c: ([
        {"name": "well pump", "watts": 1000.0, "hours": 1.0, "kwh_day": 1.0},
        {"name": "freezer", "watts": 150.0, "hours": 24.0, "kwh_day": 3.6}], True))


def test_canning_tomatoes_for_four_people_or_for_forty_quarts(monkeypatch):
    monkeypatch.setattr(food_plan, "_people", lambda c, said: said or 4)
    assert h.plants_for_canning(E(), "how many tomato plants for canning?").startswith(
        "To put up a year's worth for 4 people: about 24 tomato plants")
    assert h.plants_for_canning(E(), "tomato plants for 40 quarts").startswith("For 40 quarts, about 12 tomato plants")


def test_a_generator_covers_his_loads_and_the_pumps_start(monkeypatch):
    _loads(monkeypatch)
    said = h.generator_size(E())
    assert "about 1,150 watts running, 1,438 with 25% headroom, and about 3,150 for a moment while the well pump " \
           "starts" in said and "rated about 1,500 running and 3,500 starting watts" in said


def test_a_battery_carries_his_loads_through_the_days_said(monkeypatch):
    _loads(monkeypatch)
    assert h.battery_size(E(), "for 3 days").startswith("For your essentials (4.6 kWh a day) through 3 days without "
                                                        "sun: about 17 kWh of lithium iron phosphate")


def test_a_wood_stove_a_propane_tank_and_hens_in_winter_are_estimated():
    assert h.cords_a_winter(E()).startswith("Heating a whole house with a wood stove takes about 3 to 6 cords a winter")
    assert h.propane_tank(E(), "500 gallon").startswith("A 500 gallon tank is filled to 80%, 400 gallons: about 29 "
                                                        "to 35 million BTU")
    assert h.winter_eggs(E(flock=E(flocks=[E(hens=6)])), "").startswith("Your 6 hens: about 30 eggs a week in the long "
                                                                       "days, and about 15 in winter's")


def test_a_pig_and_a_well():
    assert "about $579 to $854, for about 130 lb of meat to take home, $4.45 to $6.57 a pound" in h.pig_cost(E())
    assert "at 200 ft" in h.well_cost(E(), "200 feet") and "about $7,000 to $17,500" in h.well_cost(E(), "200 feet")


def test_his_words_reach_each():
    def first(words):
        """The first code route these words reach."""
        return next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search(words)), None)

    for words, name in (("how many tomato plants for canning?", "plants_for_canning"),
                        ("what size generator do I need?", "generator_size"),
                        ("how much wood does a wood stove burn?", "cords_a_winter"),
                        ("how long will a 500 gallon propane tank last?", "propane_tank"),
                        ("how many eggs will my hens lay this winter?", "winter_eggs"),
                        ("how much does it cost to raise a pig?", "pig_cost"),
                        ("how much does a well cost to drill?", "well_cost"),
                        ("how much battery storage do I need?", "battery_size"),
                        ("how many chickens can I keep on an acre?", "chickens_an_acre")):
        assert first(words) == name, words


def test_the_reviews_fixes(monkeypatch):
    """The review (2026-12-01): pickles have their own pounds a quart, a named load is sized alone with the carbon
    monoxide rule, a grill tank is burner hours, a gasoline generator never runs on the propane tank, and the hens he
    names come first."""
    _loads(monkeypatch)
    assert h.plants_for_canning(E(), "how many cucumber plants for pickles 20 quarts").startswith(
        "For 20 quarts, about 8 cucumber plants")
    said = h.generator_size(E(), "how many watts generator do I need for my freezer")
    assert said.startswith("For the freezer: about 150 watts running") and "carbon monoxide kills" in said
    assert h.propane_tank(E(), "how long will a 20 lb propane tank last").startswith("A 4.7 gallon tank (20 lb)")
    from core import person_settings

    monkeypatch.setattr(person_settings, "get", lambda c, k, d=None: {"prepared.generator_fuel": "gasoline",
                                                                      "prepared.generator_gph": 0.5}.get(k, d))
    assert "On your generator" not in h.propane_tank(E(), "500 gallon")
    assert h.winter_eggs(E(flock=E(flocks=[E(hens=10)])), "how many eggs will 6 hens lay").startswith("6 hens")
