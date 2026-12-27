"""
tests/test_mixed_day_sweep_four_hundred_and_fifty_four.py — mixed day sweep 454, the generator and the outage.

What it is: the fixes from putting a power outage through whole turns. What it does: checks that staying warm with
the power out reaches core/fix_rules' older row (widened; it got the outage plan's fridge steps, and core/outage_plan
now stands aside for it), keeping the freezer cold the outage plan's freezer answer, storing gas core/offgrid_rules' answer (no
route reached it) and an outage kit the 72-hour kit; the outage plan still answers getting ready for an outage. How:
the route list, fix_rules.fix_rule, outage_plan.reply, offgrid_rules.offgrid_rule and the tools offered.
"""

from core import assistant_turn, fix_rules, offgrid_rules, outage_plan


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_staying_warm_with_the_power_out_gets_its_own_answer():
    said = "how do I keep warm if the power goes out"
    assert "fix_rule" in _routes(said)
    assert fix_rules.fix_rule(None, said).startswith("Keeping warm without power")
    assert outage_plan.reply(None, said) is None
    assert outage_plan.reply(None, "how do I prepare for a power outage").startswith("Keep the fridge and freezer shut")


def test_the_freezer_and_stored_gas_reach_their_answers():
    assert outage_plan.reply(None, "how do I keep the freezer cold in a power outage").startswith("Kept shut, a full freezer")
    for said in ("should I store gas for the generator", "how do I keep gas from going bad"):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith("Storing gasoline"), said


def test_an_outage_kit_is_the_72_hour_kit():
    from tests.assistant_registry import build_desktop_registry, demo_context, offered_tools

    assert "emergency_kit" in offered_tools(build_desktop_registry(), "what should be in an outage kit", demo_context())
