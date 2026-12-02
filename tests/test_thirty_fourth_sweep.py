"""
tests.test_thirty_fourth_sweep
================================

A sweep of the homestead's wood, meat, bees and panels (2026-12-01): the wood a house of his size burns and the
weeks a cord lasts (core/homestead_estimates.cords_a_winter), the room a solar array takes
(core/solar_size.panel_area), a turkey's cost (core/livestock_sums.turkey_cost), the woods for smoking a meat
(core/butchering.smoke_wood), what selling firewood pays and a hive's honey to their answers, rabbits for "my
family" asking how many, and a good he has no recipe for priced at the market's going rate (core/farm_prices).
Placeholder figures only.
"""

from __future__ import annotations

from core import assistant_turn, butchering, homestead_estimates, homestead_sums, livestock_sums, solar_size


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


class _Nobody:
    """A context with no settings: every figure is the typical one."""

    config = None


def test_the_wood_a_house_of_his_size_burns_and_a_cord_s_weeks():
    """A house's square feet set its cords; a cord's weeks at a typical winter or his own cords; a face cord a third."""
    said = homestead_estimates.cords_a_winter(_Nobody(), "how much wood to heat a 1500 square foot house?")
    assert said.startswith("For a 1,500 square foot house: about 2 to 4 cords of seasoned hardwood a winter")
    assert homestead_estimates.cords_a_winter(_Nobody(), "how many cords to heat a 2,000 sq ft house?").startswith(
        "For a 2,000 square foot house: about 3 to 6 cords")
    assert "1 cord lasts about 4 to 7 weeks" in homestead_estimates.cords_a_winter(
        _Nobody(), "how long does a cord of wood last?")
    assert "2 face cords last about 2 to 5 weeks" in homestead_estimates._cord_lasts("how long will 2 face cords last?",
                                                                                     None)
    assert homestead_estimates._cord_lasts("how long does a cord last?", 5.0).startswith(
        "At your 5 cords a winter, 1 cord lasts about 4 weeks")


def test_the_room_an_array_of_his_size_takes():
    """Its kilowatts or its panels, at 21.5 square feet a 400 W panel, and half again on the ground."""
    said = solar_size.panel_area("how many square feet of solar panels do I need for 5 kw?")
    assert said.startswith("13 panels of 400 W (5.2 kW) take about 280 square feet of panel")
    assert "about 419 square feet" in said
    assert solar_size.panel_area("how much roof space for 12 solar panels?").startswith("12 panels of 400 W (4.8 kW)")
    assert solar_size.panel_area("how much room does solar take?").startswith("How big an array?")
    assert solar_size.say(None, "", "how much roof space for 12 solar panels?").startswith("12 panels")


def test_a_turkey_s_cost_and_the_woods_for_a_meat():
    """A broad-breasted turkey's poult, feed and processing, by the bird and the flock; the woods a meat takes."""
    said = livestock_sums.broiler_cost(None, "how much does it cost to raise 6 turkeys?")
    assert said.startswith("A broad-breasted turkey raised to about 18 weeks: the poult $8.00 to $15.00")
    assert "For 6: about $228 to $564." in said
    assert "For " not in livestock_sums.turkey_cost("how much does it cost to raise a turkey?").split("dressed.")[1][:6]
    assert butchering.smoke_time(None, "what's the best wood for smoking pork?").startswith(
        "For that: hickory, apple or cherry")
    assert butchering.smoke_wood("what wood should I use to smoke a brisket?").startswith("For that: oak or hickory")
    assert "never pine" in butchering.smoke_wood("")


def test_rabbits_for_my_family_ask_how_many_of_them_there_are():
    """No count in his words or settings: worked for one and asked; a count said is used and nothing asked."""
    said = homestead_sums.meat_animals(_Nobody(), "how many rabbits do I need to feed my family?")
    assert said.startswith("For 1 person eating rabbit once a week") and said.endswith("(\"for a family of 4\")")
    assert "how many of you" not in homestead_sums.meat_animals(_Nobody(), "how many rabbits for a family of 4?")


def test_the_routes_take_this_sweep_s_questions_and_leave_others():
    """Each question to its answer; a greenhouse's room, a hive he lost and a cord's price stay off the new ones."""
    for words, name in (("how much wood to heat a 1500 square foot house?", "cords_a_winter"),
                        ("how long does a cord of wood last?", "cords_a_winter"),
                        ("how much honey does a hive make?", "hives_for_honey"),
                        ("how much can I make selling firewood?", "firewood_price"),
                        ("how much does it cost to raise a turkey?", "broiler_cost"),
                        ("what's the best wood for smoking pork?", "smoke_time"),
                        ("how many square feet of solar panels do I need for 5 kw?", "size_solar"),
                        ("how many rabbits do I need to feed my family?", "meat_animals")):
        assert _route(words) == name, words
    assert _route("how much space do I need for a greenhouse with solar?") != "size_solar"
    assert _route("how many rabbits did the fox get?") != "meat_animals"
