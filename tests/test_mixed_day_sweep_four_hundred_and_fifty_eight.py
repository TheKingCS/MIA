"""
tests/test_mixed_day_sweep_four_hundred_and_fifty_eight.py — mixed day sweep 458, the chainsaw.

What it is: the fixes from putting a day with the chainsaw through whole turns. What it does: checks that a saw
bogging down and chaps reach core/craft_rules' answers, a saw (or a mower, after sitting all winter, which went to
the root cellar's route) that won't start core/fix_rules' small engine answer, and what size of saw for firewood the
firewood saw (its row widened); a bare "the chain keeps coming off" (a bike's, maybe) gets no route of its own. How:
the route list, craft_rules.craft_rule and fix_rules.fix_rule.
"""

from core import assistant_turn, craft_rules, fix_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_chainsaw_reaches_its_answers():
    for said, start in (("my chainsaw keeps bogging down", "A chainsaw bogging in the cut"),
                        ("should I wear chaps", "Chainsaw chaps"),
                        ("what size chainsaw do I need for firewood", "A chainsaw for firewood")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said


def test_an_engine_that_wont_start_after_sitting_gets_the_small_engine_answer():
    for said in ("my chainsaw won't start after sitting", "my mower won't start after sitting all winter"):
        assert _routes(said)[0] == "fix_rule", said
        assert fix_rules.fix_rule(None, said).startswith("A small engine that won't start"), said


def test_a_bare_chain_coming_off_gets_no_chainsaw_route():
    assert "craft_rule" not in _routes("the chain keeps coming off")
