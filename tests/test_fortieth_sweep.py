"""
tests.test_fortieth_sweep
===========================

A sweep of making things (2026-12-01): paint for a room and stain for a fence or deck, candle wax, a cutting board's
food-safe finish (core/shop_sums.py), a board's board feet from "a 2x6x8" (core/assistant_toolbox_actions), a soap
bar's cure (core/soap_said.CURE), firewood bundles to the firewood price, and a build's cost asked with no size naming
his own structure, never "a chicken coop" for a shed (core/assistant_plan_actions.cost_reply).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, shop_sums, soap_said
from core.assistant_plan_actions import cost_reply
from core.assistant_toolbox_actions import _board_feet


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_paint_for_a_room_and_stain_for_a_fence_or_deck():
    """The walls less a door and a window, two coats; the ceiling only when asked; a fence's one side unless both."""
    assert shop_sums.paint_needed(None, "how much paint for a 10x12 room?").startswith(
        "A 10 by 12 room with 8 ft ceilings: about 317 square feet of wall")
    said = shop_sums.paint_needed(None, "how much paint for a 12 by 14 room with 9 foot ceilings and the ceiling?")
    assert "9 ft ceilings" in said and "The ceiling too" in said
    assert "The ceiling too" not in shop_sums.paint_needed(None, "how much paint for a 12 by 14 room with 9 foot ceilings?")
    assert shop_sums.paint_needed(None, "how much stain for a 200 foot fence?").startswith(
        "A 200 ft fence 6 ft tall, one side: 1,200 square feet, about 6 to 8 gallons")
    assert shop_sums.paint_needed(None, "how much stain for a 150 ft fence 4 ft tall, both sides?").startswith(
        "A 150 ft fence 4 ft tall, both sides: 1,200 square feet")
    assert shop_sums.paint_needed(None, "how much paint do I need?").startswith("How big is the room?")


def test_candle_wax_a_board_s_finish_and_a_soap_s_cure():
    """Wax by weight for the jars counted; mineral oil and beeswax, never cooking oil; soap 4 to 6 weeks, pH checked."""
    assert shop_sums.candle_wax(None, "how much wax for 12 candles?").startswith(
        "For 12 candles in 8 oz jars (say yours): about 70.2 oz of soy wax (4.39 lb)")
    assert shop_sums.candle_wax(None, "how much wax for 24 4 oz tins?").startswith("For 24 candles in 4 oz jars:")
    finish = shop_sums.food_safe_finish(None, "")
    assert "food-grade mineral oil" in finish and "Never a vegetable or olive oil" in finish
    cure = soap_said.say(None, "how long do soap bars need to cure?")
    assert cure.startswith("Cold-process soap cures 4 to 6 weeks") and "pH strips" in cure and "tongue" not in cure


def test_board_feet_from_his_words_and_a_log_stays_the_log_s():
    """"A 2x6x8" is 8 board feet; five 2x4x10s 33.3; a log goes to the log rule."""
    assert shop_sums.board_feet_said("board feet in 5 2x4x10s") == (2.0, 4.0, 10.0, 5.0)
    assert _board_feet(None, {"question": "how many board feet in a 2x6x8?"}) == "8 board feet."
    assert _route("how many board feet in a 2x6x8?") == "calculate_board_feet"
    assert _route("how many board feet in a 16 inch log 10 feet long?") != "calculate_board_feet"


def test_the_routes_and_a_build_s_cost_named_for_his_own_structure():
    """Each question to its tool; a truck's paint stays off a room's; "a shed" is asked as a shed."""
    for words, name in (("how much wax for 12 candles?", "candle_wax"),
                        ("what's the best finish for a cutting board?", "food_safe_finish"),
                        ("how long do soap bars need to cure?", "soap_lye_said"),
                        ("how much paint for a 10x12 room?", "paint_needed"),
                        ("how much stain for a 200 foot fence?", "paint_needed"),
                        ("how much can I make selling firewood bundles?", "firewood_price")):
        assert _route(words) == name, words
    assert _route("how much paint do I need for my truck?") != "paint_needed"
    assert cost_reply(SimpleNamespace(), "how much does a shed cost to build?") == \
        "Tell me its size and I'll price it, like \"a 10 by 12 shed\"."
    assert "how many hens" in cost_reply(SimpleNamespace(), "how much does it cost to build a chicken coop?")
