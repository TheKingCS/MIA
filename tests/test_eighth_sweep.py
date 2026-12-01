"""
tests.test_eighth_sweep
=========================

An eighth live sweep, of what he tells MIA (2026-12-01), kept in code (core/assistant_turn._told_reply): eggs
collected to the egg log (never nine dozen in the pantry), a hen lost through the flock's own count with a word on the
predator, one of his products sold to the ledger, cords of firewood to his firewood record; and a gasoline fill never
answered as a propane tank.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, homestead_estimates


class _Actions:
    """A stand-in tool registry that keeps what was run."""

    def __init__(self, *names):
        """The tools there are."""
        self._actions = {n: 1 for n in names}
        self.ran = []

    def execute(self, context, name, args):
        """Keeps the call and answers "ok"."""
        self.ran.append((name, args))
        return "ok"


def test_eggs_collected_go_to_the_egg_log():
    actions = _Actions("log_eggs")
    assistant_turn._told_reply(E(assistant_actions=actions), "the hens laid 9 eggs")
    assistant_turn._told_reply(E(assistant_actions=actions), "collected 11 eggs this morning")
    assert actions.ran == [("log_eggs", {"count": 9}), ("log_eggs", {"count": 11})]


def test_a_hen_lost_to_a_fox_goes_through_its_own_tool_so_undo_takes_it_back(monkeypatch):
    """One hen lost is the hen_lost tool (through execute, so undo records it); a plural, broodiness or eggs bought
    at the store are never these."""
    actions = _Actions("hen_lost", "log_eggs")
    context = E(assistant_actions=actions)
    assistant_turn._told_reply(context, "a fox got one of my hens last night")
    assert actions.ran == [("hen_lost", {"by": "fox"})]
    for words in ("the hens died", "a fox got the chickens", "one of the hens is broody", "I got 12 eggs",
                  "I stacked 2 cords of firewood"):
        assert assistant_turn._told_reply(context, words) is None, words


def test_the_hen_lost_tool_says_whats_left_and_never_takes_from_an_empty_flock(monkeypatch):
    from core import assistant_goods_actions as g

    flock = E(flock_id="f", name="The hens", hens=6)
    book = E(flocks=[flock], get_flock=lambda fid: flock)

    def run(context, kind, params):
        """The flock.birds action: one fewer."""
        flock.hens += params["change"]
        return "done"

    monkeypatch.setattr(g, "_run", run)
    said = g._hen_lost(E(flock=book), {"by": "fox"})
    assert said.startswith("Sorry. The hens: 5 hens left. A fox that's found the flock comes back")
    flock.hens = 0
    assert g._hen_lost(E(flock=book), {}).startswith("Sorry. The hens has no hens in your records")


def test_a_product_sold_and_cords_cut_are_kept():
    actions = _Actions("record_sale", "add_inventory_item")
    products = E(all_products=lambda: [E(name="Cutting Board")])
    assistant_turn._told_reply(E(assistant_actions=actions, products=products, craft_recipes=None),
                               "sold a cutting board for $45 at the market")
    assert actions.ran[0] == ("record_sale", {"product_name": "Cutting Board", "quantity": 1.0, "amount": 45.0})
    items = []
    inventory = E(all_items=lambda: items)
    real = actions.execute

    def execute(context, name, args):
        """The stand-in, adding the record as the real tool would."""
        if name == "add_inventory_item":
            items.append(E(name=args["name"], quantity=args["quantity"]))
        return real(context, name, args)

    actions.execute = execute
    said = assistant_turn._told_reply(E(assistant_actions=actions, inventory=inventory), "I cut 2 cords of firewood")
    assert actions.ran[1] == ("add_inventory_item", {"name": "Firewood (cords)", "quantity": 2})
    assert said.startswith("Added 2 cords of firewood")


def test_a_gasoline_fill_is_never_a_propane_tank():
    said = homestead_estimates.propane_tank(E(), "I filled the generator with 5 gallons of gas")
    assert "BTU" not in said
