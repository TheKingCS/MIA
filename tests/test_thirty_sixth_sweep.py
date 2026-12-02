"""
tests.test_thirty_sixth_sweep
===============================

A sweep of what's left from the last two (2026-12-01): the vinegar for pickles to the preserving course's own lesson
(core/lesson_answer), how deep a water line is buried (core/homestead_estimates.water_line_depth, on the well tool)
and the seeds a cell (core/garden_facts.SEEDS_A_CELL, on the planting depth tool), and what microgreens bring
(core/farm_prices.microgreens_income).
"""

from __future__ import annotations

from core import assistant_turn, garden_facts, homestead_estimates, lesson_answer


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_the_vinegar_for_pickles_is_the_course_s_lesson_never_a_salad_s():
    """Pickles' vinegar and brine reach the Pickles lesson (5% acidity, never diluted); a dressing's vinegar doesn't."""
    for words in ("how much vinegar for pickles?", "what ratio of vinegar to water for pickles?",
                  "how much brine do I need for pickles?"):
        assert lesson_answer.find(words) == ("preserving", "pickle"), words
    assert lesson_answer.find("how much vinegar do I put in my salad dressing?") is None


def test_a_water_line_goes_below_the_frost_line_his_county_sets():
    """The depth is his building department's; the usual depths by climate, the call before digging, the hydrant."""
    said = homestead_estimates.well_cost(None, "how deep should I bury a water line?")
    assert said.startswith("Below your frost line") and "811" in said and "frost-free hydrant" in said
    assert homestead_estimates.well_cost(None, "how much does a well cost?").startswith("A drilled well")


def test_the_seeds_a_cell_and_the_thinning():
    """Two or three a cell, snipped to one; onions in a clump; a beet's seed a cluster."""
    said = garden_facts.depth(None, "how many seeds per cell?")
    assert said.startswith("Two or three seeds a cell for most crops") and "snip" in said
    assert garden_facts.depth(None, "how deep should I plant garlic?") != said


def test_the_routes_take_this_sweep_s_questions_and_leave_a_post():
    """Each to its tool; a fence post's depth stays off the seed's."""
    for words, name in (("how deep should I bury a water line?", "well_cost"),
                        ("how deep do I bury a pex line to the barn?", "well_cost"),
                        ("how many seeds per cell?", "planting_depth"),
                        ("how many tomato seeds per cell?", "planting_depth")):
        assert _route(words) == name, words
    assert _route("how deep should I plant a fence post?") is None


def test_what_a_rack_of_microgreens_brings_if_it_all_sells():
    """A tray and a week of trays from the price table, less seed and soil, said as if it all sells."""
    from core import farm_prices

    said = farm_prices.say(None, "how much can I make selling microgreens?")
    assert "about $12 to $34 a tray" in said and "12 trays a week" in said and "if it all sells" in said
    assert "24 trays a week" in farm_prices.microgreens_income("what about 24 trays?")
    assert farm_prices.say(None, "how much do microgreens sell for?").startswith("Microgreens usually sell")
    for words in ("how much do microgreens make?", "are microgreens profitable?"):
        price = next(p for n, p, _ in assistant_turn._OWN_TOOLS if n == "farm_price")
        assert price.search(words) and farm_prices.named(words) == "microgreens", words

