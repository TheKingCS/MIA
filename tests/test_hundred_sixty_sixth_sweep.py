"""
tests.test_hundred_sixty_sixth_sweep
======================================

Sweep 165's open misses (2026-12-07), now answered from his own records: "what did I sell at the market last week?"
the period's sales (core/money_periods.sold_in), "what materials do I need for the shed?", "do I have enough lumber
for the coop?", "what tools do I need to borrow for the shed?" and "how far along is the shed?" from that project's
list (core/build_questions, saying so when no project has the name), and "how much hay do I have?" or "how long will
my hay last?" from the inventory (core/hay_said, never a rate it wasn't told).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from types import SimpleNamespace

from core import build_questions, hay_said, money_periods


@dataclass
class _Sale:
    """A ledger revenue entry with what sold_in reads."""
    amount: float
    description: str = ""
    date: str = ""
    product_id: str = ""
    quantity_sold: float = 0


@dataclass
class _Need:
    """A requirement line with what build_questions reads."""
    project_id: str
    item: str
    quantity: float = 1.0
    unit: str = ""
    status: str = "needed"
    have: float = 0.0


def _builds(*needs):
    """A context with his Chicken Coop and Shed projects and these needs."""
    projects = [SimpleNamespace(project_id="p1", name="Chicken Coop", status="Active", due_date=""),
                SimpleNamespace(project_id="p2", name="Shed", status="Planning", due_date="")]
    return SimpleNamespace(
        projects=SimpleNamespace(all_projects=lambda: projects),
        requirements=SimpleNamespace(for_project=lambda pid: [n for n in needs if n.project_id == pid]))


def test_last_week_s_sales_listed_by_product_then_other_income():
    """Last week's products by units and money, other income by what it was for, and the total."""
    eggs = SimpleNamespace(name="Eggs (dozen)")
    ctx = SimpleNamespace(
        ledger=SimpleNamespace(all_revenue=lambda: [
            _Sale(15, date="2026-12-02", product_id="e", quantity_sold=3),
            _Sale(10, date="2026-12-05", product_id="e", quantity_sold=2),
            _Sale(40, "Honey at the market", date="2026-12-05"),
            _Sale(99, date="2026-11-20", product_id="e", quantity_sold=9)]),
        products=SimpleNamespace(get_product=lambda pid: eggs if pid == "e" else None))
    said = money_periods.sold_in(ctx, " last week", today=date(2026, 12, 9))
    assert said.startswith("You sold last week: 5 Eggs (dozen)") and "Honey at the market" in said
    assert "65" in said and "99" not in said
    assert "No sales logged this month" in money_periods.sold_in(
        SimpleNamespace(ledger=SimpleNamespace(all_revenue=lambda: []), products=None), " this month",
        today=date(2026, 12, 9))
    assert money_periods.SOLD_ASK.match("what did I sell at the market last week?")
    assert not money_periods.SOLD_ASK.match("what did I sell?")


def test_a_build_s_materials_lumber_and_tools_from_its_own_list():
    """The coop's open needs, its lumber against what he has, its tools not on hand; "the coop" is his Chicken Coop."""
    ctx = _builds(_Need("p1", "2x4 x 8 ft", 20, have=12, status="partial"), _Need("p1", "metal roof panels", 4),
                  _Need("p1", "framing nailer"), _Need("p2", "plywood", 6, "sheets", status="got", have=6))
    assert "Chicken Coop still needs" in build_questions.said(ctx, "what materials do I need for the coop?")
    enough = build_questions.said(ctx, "do I have enough lumber for the coop?")
    assert enough.startswith("Not yet") and "8 2x4 x 8 ft (have 12 of 20)" in enough
    assert build_questions.said(ctx, "do I have enough lumber for the shed?").startswith("Yes")
    assert "framing nailer" in build_questions.said(ctx, "what tools do I need to borrow for the chicken coop?")
    assert "No tools on Shed's needs list" in build_questions.said(ctx, "what tools do I need for the shed?")


def test_a_build_with_no_project_says_so_and_other_things_pass():
    """No project by the name: how to start one; "how's the weather going?" is never a build."""
    ctx = _builds()
    said = build_questions.said(ctx, "how far along is the barn?")
    assert "don't have a project called barn" in said and "material list for a 10 by 12 barn" in said
    assert build_questions.said(ctx, "how's the weather going?") is None
    assert build_questions.said(ctx, "how's my run going?") is None
    assert build_questions.said(ctx, "what's for dinner?") is None


def test_hay_on_hand_and_how_long_only_at_a_rate_he_said():
    """Hay summed from the inventory with where; how long asks the rate unless said, then works it out."""
    items = [SimpleNamespace(name="Hay bales", quantity=40, location="barn"),
             SimpleNamespace(name="Straw", quantity=10, location=""), SimpleNamespace(name="M3 bolts", quantity=5,
                                                                                      location="")]
    ctx = SimpleNamespace(inventory=SimpleNamespace(all_items=lambda: items))
    assert hay_said.said(ctx, "how much hay do I have?") == "You have 40 bales of hay (Hay bales: 40 (barn))."
    asks = hay_said.said(ctx, "how long will my hay last?")
    assert "How many bales a day" in asks
    assert "20 days" in hay_said.said(ctx, "how long will my hay last at 2 a day?")
    assert "No hay in your inventory" in hay_said.said(SimpleNamespace(inventory=SimpleNamespace(all_items=list)),
                                                       "how many bales of hay do I have left?")
    assert hay_said.said(ctx, "how much hay does a goat eat?") is None
