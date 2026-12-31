"""
tests.test_hundred_sixty_fifth_sweep
======================================

A whole-turn sweep of fifty homestead questions (2026-12-07): what fell to the model and is now answered from his own
records. "How many hens do I have?" and "how old are my chickens?" his flocks (core/flock.hens_said, never an age it
doesn't know); "how many tomatoes did we get this year?" and "when did I plant the tomatoes?" that crop
(core/harvest_log.crop_said); "what did I get done this week?" and "last week" the week's wins
(core/reminders_view.week); "how much meat is in the freezer?" the freezer; "how many jars of salsa do I have?" the
pantry (core/pantry_said, asked last). "How much money did I get this year?" or "do I have any appointments?" never.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from types import SimpleNamespace

from core import assistant_turn, flock, harvest_log, pantry_said, reminders_view


@dataclass
class _Batch:
    """A grow lab batch with what crop_said reads."""
    batch_id: str
    crop: str
    planted: str = ""
    variety: str = ""
    asset_id: str = ""
    system: str = ""
    status: str = "Growing"
    cost: float = 0.0
    harvests: list = field(default_factory=list)


def _lab(*batches):
    """A grow lab holding these batches, its places named by their id."""
    return SimpleNamespace(batches=list(batches), place_name=lambda pid: pid)


def test_his_hens_counted_and_never_aged_by_a_guess():
    """Each flock's hens and roosters, and when they came said as that, never as their age."""
    book = SimpleNamespace(flocks=[flock.Flock("f1", "Layers", breed="Buff Orpington", hens=8, roosters=1,
                                               started="2025-04-01"),
                                   flock.Flock("f2", "Pullets", hens=4)])
    ctx = SimpleNamespace(flock=book)
    said = flock.hens_said(ctx, "how many hens do I have?")
    assert said.startswith("12 hens in all") and "Layers: 8 hens and 1 rooster (Buff Orpington)" in said
    aged = flock.hens_said(ctx, "how old are my chickens?", today=date(2026, 12, 7))
    assert "came to you April 1, 2025, 20 months ago" in aged and "not when they hatched" in aged
    assert "Pullets: no date they came is recorded" in aged
    assert flock.hens_said(SimpleNamespace(flock=None), "how many chickens do we have?") == flock.NO_FLOCK
    assert flock.hens_said(ctx, "how many eggs do I have?") is None


def test_one_crop_s_year_and_its_planting_from_his_grow_lab():
    """A crop's harvests this year added up, its plantings with their dates; honey says where it's kept."""
    ctx = SimpleNamespace(grow_lab=_lab(
        _Batch("b1", "Tomatoes", planted="2026-05-10", asset_id="Bed 2",
               harvests=[{"date": "2026-08-01", "amount": 5, "unit": "lb"},
                         {"date": "2026-08-15", "amount": 7.5, "unit": "lb"}]),
        _Batch("b2", "Potatoes", planted="2026-04-20")), prices=None)
    today = date(2026, 12, 7)
    said = harvest_log.crop_said(ctx, "how many tomatoes did we get this year?", today)
    assert said.startswith("Tomatoes so far in 2026: 12.5 lb") and "2 pickings" in said
    planted = harvest_log.crop_said(ctx, "when did I plant the tomatoes?", today)
    assert "tomatoes on May 10, 2026" in planted and "Bed 2" in planted
    assert "No potato harvest logged in 2026" in harvest_log.crop_said(ctx, "how many potatoes did we harvest?", today)
    assert "no year's total" in harvest_log.crop_said(ctx, "how much honey did we get this year?", today)
    for never in ("how much money did I get this year?", "how many eggs did we get?", "when did I plant the seed?",
                  "how many tomatoes should I plant?"):
        assert harvest_log.crop_said(ctx, never, today) is None, never


def test_the_week_s_wins_this_week_and_last():
    """The week runs Monday to today; last week its Monday to Sunday, said by its days when nothing's kept."""
    ctx = SimpleNamespace()
    said = reminders_view.week(ctx, last=True, today=date(2026, 12, 9))
    assert "last week (Nov 30 to Dec 6)" in said
    assert "this week" in reminders_view.week(ctx, today=date(2026, 12, 9))


def test_the_routes_reach_their_answers():
    """The week's, the freezer's words reach theirs; the hens' and crops' words are their own asks."""
    for said in ("what did I get done this week?", "what did we do last week?", "what did I do yesterday?"):
        assert assistant_turn._YESTERDAY.match(said), said
    assert "whats_in_the_freezer" in [n for n, r, *_ in assistant_turn._OWN_TOOLS
                                      if r.search("how much meat is in the freezer?")]
    assert flock.HENS_ASK.match("how many chickens do we have?") and flock.HENS_ASK.match("how old are the hens?")
    assert harvest_log.PLANTED_ASK.match("when did we plant the potatoes?")


def test_the_pantry_asked_plainly_and_nothing_else():
    """A container named is the pantry's, said as none when it isn't there (meat never); without one, only an item
    of his."""
    items = [SimpleNamespace(name="Salsa (pint jars)", quantity=6, unit="jars", expiration_date=""),
             SimpleNamespace(name="Flour", quantity=10, unit="lb", expiration_date="")]
    ctx = SimpleNamespace(kitchen=SimpleNamespace(all_pantry_items=lambda: items))
    assert pantry_said.said(ctx, "how many jars of salsa do I have?") == "In the pantry: Salsa (pint jars): 6 jars."
    assert pantry_said.said(ctx, "do we have any salsa left?").startswith("In the pantry: Salsa")
    assert "add 6 boxes of crackers" in pantry_said.said(ctx, "how many boxes of crackers do I have?")
    assert pantry_said.said(ctx, "how many pounds of venison do I have?") is None
    assert pantry_said.said(ctx, "how much money do I have?") is None
    assert pantry_said.said(ctx, "do I have any appointments today?") is None
