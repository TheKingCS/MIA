"""
tests/test_mixed_day_sweep_three_hundred_and_thirty_four.py — mixed day sweep 334, the dog.

What it is: the fixes from putting a week with the dog through whole turns. What it does: checks that "when did
Quillbo last get his heartworm pill" (asked of the pet, not of him) reads the dated medical line he kept (it went to
the model), and that "how much have I spent on the dog this year" with nothing naming the dog says so (it went to the
model). How: pet_said.answer with a stand-in pet, and _spent_on_reply with an empty budget.
"""

from datetime import date
from types import SimpleNamespace

from core import assistant_turn, pet_said


def test_the_last_dose_asked_of_the_pet_is_read():
    assert pet_said._LAST_GOT.match("when did Quillbo last get his heartworm pill").group("what") == "heartworm pill"
    pet = SimpleNamespace(name="Quillbo", species="Dog", medical_notes="2026-12-01: Gave heartworm pill")
    context = SimpleNamespace(relationships=SimpleNamespace(all_pets=lambda: [pet]))
    said = pet_said.answer(context, "when did Quillbo last get his heartworm pill", today=date(2026, 12, 22))
    assert said.startswith("Quillbo's heartworm pill: December 1"), said


def test_spending_on_something_nothing_names_is_said_so(monkeypatch):
    book = SimpleNamespace(total_expenses_by_category=lambda *a: {}, all_expenses=lambda: [])
    context = SimpleNamespace(budget=book)
    monkeypatch.setattr(assistant_turn, "_spent_by_words", lambda *a, **k: None)
    from core import homestead_costs

    monkeypatch.setattr(homestead_costs, "asset_named", lambda c, w: None)
    said = assistant_turn._spent_on_reply(context, "how much have I spent on the dog this year")
    assert said.startswith("Nothing logged this year names the dog in what it was for."), said
