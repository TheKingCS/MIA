"""
tests.test_hundred_seventeenth_sweep
======================================

Homestead questions through a whole turn (a sweep, 2026-12-03): "how much salt to cure bacon?", "how many eggs did
we get this week?", "how many batteries do I need for 3 days of backup?", "what's the best cash crop for an acre?",
"how do I start a sourdough starter?" and "how much does a solar system cost for a house?" went to the model. Each
now reaches the code that answers it (core/meat_cure with a 5 lb example when no weight is said, get_eggs,
amp_hours_needed, best_bets, core/making_facts, and core/solar_size priced).
"""

from __future__ import annotations

from core import assistant_turn, making_facts, meat_cure, solar_size


def _routes(said):
    """The routes whose words match, in order."""
    return [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]


def test_each_question_reaches_its_route():
    """Each question's route, first among those its own words reach."""
    for said, name in (("how much salt to cure bacon?", "meat_cure"),
                       ("how much cure for 5 lb of pork belly?", "meat_cure"),
                       ("how many eggs did we get this week?", "get_eggs"),
                       ("how many batteries do I need for 3 days of backup?", "amp_hours_needed"),
                       ("what's the best cash crop for an acre?", "best_bets"),
                       ("how do I start a sourdough starter?", "making_rule"),
                       ("how much is a solar system for my home?", "size_solar")):
        assert name in _routes(said), said
    assert "meat_cure" not in _routes("how much salt for sauerkraut?")
    assert "amp_hours_needed" not in _routes("how many batteries do I have?")


def test_a_cure_with_no_weight_is_worked_for_five_pounds():
    """No weight said: the cure for 5 lb, his unit first and its grams beside it, with the ask for his own."""
    said = meat_cure.say("how much salt to cure bacon?")
    assert said.startswith("It goes by the meat's weight; tell me yours")
    assert "For 5 lb (2268 g) of meat at 120 ppm nitrite" in said
    assert meat_cure.say("cure 2 kg of ham").startswith("For 2 kg (2000 g) of meat at 156 ppm")
    assert meat_cure.say("cure 900 g of ham").startswith("For 900 g of meat")


def test_starting_a_sourdough_starter():
    """"how do I start a sourdough starter?" is the starter's rule."""
    assert any(__import__("re").search(pattern, "how do I start a sourdough starter?", __import__("re").I)
               and "sourdough starter takes" in answer for pattern, answer in making_facts.RULES)


def test_a_solar_systems_price():
    """Its cost asked: priced installed and as panels; with no use known, a typical house's, said as typical; a size
    asked stays unpriced."""
    said = solar_size.say(None, "", "how much does a solar system cost for a house?")
    assert said.startswith("From a typical US house (900 kWh a month, the EIA's average")
    assert "Grid-tied and installed, that's about $24,700 to $34,500" in said
    assert "Grid-tied" not in solar_size.say(None, "", "how much solar do I need for 900 kwh a month?")
    assert solar_size.say(None, "", "how much solar do I need?").startswith("How much power does the house use?")


def test_salt_for_sausage_stays_its_seasoning():
    """Plain salt for sausage is its seasoning (the suite); a cure word or a cured meat is the cure's."""
    assert "meat_cure" not in _routes("how much salt for sausage?")
    for said in ("how much salt for bacon?", "how much salt to cure sausage", "how much pink salt for 10 lb of sausage?"):
        assert "meat_cure" in _routes(said), said
