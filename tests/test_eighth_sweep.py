"""
tests.test_eighth_sweep
=========================

An eighth live sweep, of what he tells MIA (2026-12-01), kept in code (core/assistant_turn._told_reply): eggs
collected to the egg log (never nine dozen in the pantry), a hen lost through the flock's own count with a word on the
predator, one of his products sold to the ledger, cords of firewood to his firewood record; and a gasoline fill never
answered as a propane tank. And a ninth's: a harvest to the harvest log, hens added to the flock, meat chicks to
their dated batch.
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
    assert actions.ran[0] == ("record_sale", {"product_name": "Cutting Board", "quantity": 1.0, "amount": 45.0,
                                              "where": "the market"})  # where it sold is kept (sweep 251)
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


def test_harvests_new_hens_and_meat_chicks_reach_their_own_records():
    """The ninth sweep: a harvest to the harvest log (only a crop, with the bed he names), hens bought to the flock's
    count, and a batch of meat chicks to its dated mission; each only with its record on this MIA."""
    actions = _Actions("log_harvest", "hens_added", "start_broilers")
    context = E(assistant_actions=actions, grow_lab=E(batches=[]), flock=E(flocks=[E(name="The hens")]),
                missions=object())
    assistant_turn._told_reply(context, "picked 5 lb of green beans")
    assistant_turn._told_reply(context, "picked 4 tomatoes from bed 3")
    assistant_turn._told_reply(context, "I got 8 hens from the feed store")
    assistant_turn._told_reply(context, "bought 25 cornish cross chicks")
    assert actions.ran == [("log_harvest", {"crop": "green beans", "amount": 5.0, "unit": "lb", "where": ""}),
                           ("log_harvest", {"crop": "tomatoes", "amount": 4.0, "unit": "", "where": "bed 3"}),
                           ("hens_added", {"count": 8, "where": "the feed store"}),
                           ("start_broilers", {"birds": 25, "breed": "cornish cross"})]


def test_a_fight_weeds_post_holes_hens_he_has_and_grocery_broilers_are_never_these():
    """The review (2026-12-01): only a crop is a harvest, "we got 12 hens" may be what he has, grocery broilers are
    meat already, and yesterday's harvest is the model's (a day it doesn't log)."""
    actions = _Actions("log_harvest", "hens_added", "start_broilers")
    context = E(assistant_actions=actions, grow_lab=E(batches=[]), flock=E(flocks=[E(name="The hens")]),
                missions=object())
    for words in ("I picked a fight with my brother", "pulled 3 weeds", "dug 2 holes for posts",
                  "harvested 3 ideas from the meeting", "harvested 4 tilapia", "picked 1 lb", "we got 12 hens",
                  "I bought 3 broilers", "picked 5 lb of beans yesterday"):
        assert assistant_turn._told_reply(context, words) is None, words
    assert actions.ran == []
