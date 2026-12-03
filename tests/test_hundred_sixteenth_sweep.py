"""
tests.test_hundred_sixteenth_sweep
====================================

Everyday sentences through a whole turn (a sweep, 2026-12-03): "I slept 6 hours last night", "how did I sleep this
week?", "we burned a cord of wood", "how much propane will I use this winter?", "how much lye for 2 pounds of oil?"
and "how much does a cow eat a day?" all went to the model. Now a night's sleep goes to log_sleep and the week's to
get_health (core/assistant_turn._everyday_reply, only with a health store), a cord burned comes off his one woodpile
record (`_told_reply`), the winter's propane is core/winter_house.propane_winter, an unnamed oil's lye is each oil's
(core/soap_said._each_oil), and a grazer's day without "hay" is the hay route's.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, soap_said, winter_house


class _Actions:
    """A stand-in action registry that keeps what it ran."""

    def __init__(self, names):
        """The tools it has."""
        self._actions = {n: 1 for n in names}
        self.ran = []

    def execute(self, context, name, args):
        """Keeps the call and says it back."""
        self.ran.append((name, args))
        return f"ran {name}"


def test_a_nights_sleep_said_is_logged():
    """"slept" with hours, or "got" with "of sleep", goes to log_sleep; overtime, 20 hours or no health store don't."""
    for words, hours in (("I slept 6 hours last night", 6.0), ("slept about seven and a half hours", 7.5),
                         ("I got 5 hours of sleep", 5.0)):
        actions = _Actions(["log_sleep", "get_health"])
        assert assistant_turn._everyday_reply(E(assistant_actions=actions, health=object()), words) == "ran log_sleep"
        assert actions.ran == [("log_sleep", {"hours": hours})], words
    for words in ("I got 6 hours of overtime", "I slept 20 hours"):
        actions = _Actions(["log_sleep"])
        assistant_turn._everyday_reply(E(assistant_actions=actions, health=object()), words)
        assert actions.ran == [], words
    actions = _Actions(["log_sleep"])
    assistant_turn._everyday_reply(E(assistant_actions=actions, health=None), "I slept 6 hours last night")
    assert actions.ran == []


def test_the_weeks_sleep_asked_reads_his_health():
    """"how did I sleep this week?" is get_health's sleep."""
    for words in ("how did I sleep this week?", "how have I been sleeping lately", "how much sleep did I get this week?"):
        actions = _Actions(["get_health"])
        assistant_turn._everyday_reply(E(assistant_actions=actions, health=object()), words)
        assert actions.ran == [("get_health", {"what": "sleep"})], words


def _woodpile(cords):
    """His one firewood record by the cord, and an adjuster that changes it."""
    item = E(name="Firewood (cords)", quantity=cords)
    inventory = E(all_items=lambda: [item])

    class Actions(_Actions):
        """Adjusts the woodpile, never below zero."""

        def execute(self, context, name, args):
            """The quantity changed as the real tool does."""
            self.ran.append((name, args))
            item.quantity = max(0, item.quantity + args["delta"])
            return "adjusted"

    return E(assistant_actions=Actions(["adjust_inventory_quantity"]), inventory=inventory), item


def test_a_cord_burned_comes_off_his_woodpile(monkeypatch):
    """One cord burned off three; two burned off one is said as only one counted."""
    from core import firewood

    monkeypatch.setattr(firewood, "cords_on_hand", lambda items: (float(sum(i.quantity for i in items)), []))
    context, item = _woodpile(3)
    said = assistant_turn._told_reply(context, "we burned a cord of wood this month")
    assert item.quantity == 2 and said.startswith("Took 1 cord off your firewood: 2 on hand now.")
    context, item = _woodpile(1)
    said = assistant_turn._told_reply(context, "we went through 2 cords of firewood")
    assert item.quantity == 0 and "only 1 was counted" in said


def test_a_cord_burned_with_no_woodpile_is_the_models():
    """No record counted by the cord: nothing taken, the model asks."""
    context = E(assistant_actions=_Actions(["adjust_inventory_quantity"]), inventory=E(all_items=lambda: []))
    assert assistant_turn._told_reply(context, "we burned a cord of wood") is None
    assert context.assistant_actions.ran == []


def test_a_winters_propane():
    """A winter's heat in gallons and money, routed by its own words, never a grill's."""
    said = winter_house.propane_lasts(None, "how much propane will I use this winter?")
    assert said.startswith("Heating a house with propane through a winter takes about 460 to 920 gallons")
    routes = [rx for name, rx, *rest in assistant_turn._OWN_TOOLS if name == "propane_lasts"]
    assert any(rx.search("how much propane will I use this winter?") for rx in routes)
    assert any(rx.search("how much propane does a house use a year?") for rx in routes)
    assert not any(rx.search("how much propane will I need for the grill?") for rx in routes)


def test_lye_for_an_unnamed_oil_is_each_oils():
    """Each oil's lye at his weight; beside a named oil, an unnamed one is refused, never left out."""
    said = soap_said.say(None, "how much lye for 2 pounds of oil?")
    assert said.startswith("It depends on the oil: 2 lb of one oil at 5% superfat")
    assert "coconut 0.35 lb (157.7 g)" in said and "olive 0.26 lb (116.3 g)" in said
    assert soap_said.say(None, "how much lye for 8 oz lard and 2 lb of oil?").startswith("I can only work out")
    route = next(rx for name, rx, *rest in assistant_turn._OWN_TOOLS if name == "soap_lye_said")
    assert route.search("how much lye for 2 pounds of oil?")


def test_a_grazers_day_without_hay_said():
    """"how much does a cow eat a day?" is the hay route's; a pig's isn't."""
    route = next(rx for name, rx, *rest in assistant_turn._OWN_TOOLS if name == "hay_needed")
    for words in ("how much does a cow eat a day?", "how much do 3 goats eat a day?", "how much does my horse eat a day"):
        assert route.search(words), words
    assert not route.search("how much does a pig eat a day?")


def test_how_much_weight_a_joist_spans():
    """"how much weight can a 2x6 span?" is the span rule, said at its load."""
    route = next(rx for name, rx, *rest in assistant_turn._OWN_TOOLS if name == "span_for")
    assert route.search("how much weight can a 2x6 span?")
    assert not route.search("how much weight can a 2x6 shelf hold?")
