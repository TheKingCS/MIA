"""
tests.test_hundred_sixtieth_sweep
===================================

A whole-turn sweep (2026-12-04, after DEC-0299 to DEC-0303): "how many steps this week?", "what did the greenhouse
produce this year?", "is anything wrong in the greenhouse?", "pair my 3DS" and "turn on MIA Pocket" went to the
model. Now steps this week are his health record's (get_health), the greenhouse's produce is the year's harvest (the
node's included, harvest_this_year), "anything wrong" is the greenhouse's status, and MIA Pocket's switch and pairing
are their cards (pocket_access, pair_device), each for his press; "pair my 3DS" with no code says how to get one.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, greenhouse_link


def _tool(said: str):
    """Which of her own tools a sentence reaches by its words alone (None: none)."""
    return (assistant_turn._own_tool_for(E(assistant_actions=None), said) or (None,))[0]


def test_steps_this_week_and_the_greenhouse_s_year():
    """Steps this week to his health record; the greenhouse's produce to the year's harvest; a greenhouse's price or
    the weather never."""
    found = assistant_turn._WATER_STEPS_ASK.match("how many steps this week?")
    assert found and (found.group("steps") or found.group("steps2"))
    for said in ("what did the greenhouse produce this year?", "how much did the greenhouse harvest?",
                 "how much has our greenhouse produced so far?"):
        assert _tool(said) == "harvest_this_year", said
    for said in ("how much does a greenhouse cost?", "what did the greenhouse cost?"):
        assert _tool(said) != "harvest_this_year", said


def test_anything_wrong_in_the_greenhouse_is_its_status():
    """Asked plainly, it's the node's status (said honestly when she isn't watching it)."""
    for said in ("is anything wrong in the greenhouse?", "is something wrong with the greenhouse",
                 "is the greenhouse ok?"):
        assert greenhouse_link._HOW.search(said.lower()), said
    assert not greenhouse_link._HOW.search("what's wrong with my tomatoes?")


def test_mia_pocket_by_voice():
    """Its switch on and off, pairing with a code (spaced or not), and pairing with none; nothing else pairs."""
    assert assistant_turn._POCKET_SWITCH.match("turn on MIA Pocket").group("on") == "on"
    assert assistant_turn._POCKET_SWITCH.match("switch mia pocket off").group("on2") == "off"
    assert assistant_turn._POCKET_PAIR.match("pair the device 482915").group("code") == "482915"
    assert assistant_turn._POCKET_PAIR.match("pair my 3ds with code 482 915").group("code") == "482 915"
    assert assistant_turn._POCKET_PAIR.match("pair my 3DS").group("code") is None
    for said in ("pair the socks", "turn on the pocket light", "pair the device 12345"):
        assert not (assistant_turn._POCKET_PAIR.match(said) or assistant_turn._POCKET_SWITCH.match(said)), said


def test_pocket_said_reaches_its_card(monkeypatch):
    """Through _told_reply: "turn off MIA Pocket" runs pocket_access with on false; "pair the device 482 915" runs
    pair_device with the digits; "pair my 3DS" says how, running nothing."""
    ran = []
    actions = E(_actions={"pocket_access": 1, "pair_device": 1},
                execute=lambda c, name, args: ran.append((name, args)) or "card")
    context = E(assistant_actions=actions)
    assert assistant_turn._told_reply(context, "turn off MIA Pocket") == "card"
    assert assistant_turn._told_reply(context, "pair the device 482 915") == "card"
    assert ran == [("pocket_access", {"on": False}), ("pair_device", {"code": "482915"})]
    assert "6-digit code" in assistant_turn._told_reply(context, "pair my 3DS") and len(ran) == 2
