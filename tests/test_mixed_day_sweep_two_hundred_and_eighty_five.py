"""A two-hundred-and-eighty-fifth mixed day (2026-12-21): the dog.

What it is: sweep 285 found "Biscuit's rabies shot is due in March", "when is Biscuit's rabies shot due", "when did
I last give Biscuit flea medicine" (no "his" before the dose), "what pets do I have" and "what does Biscuit eat"
going to the model, which has none of his pet's records.
What it does: checks a shot's due date he says is kept and given back (and never taken for a shot given), the last
dose is found without "his", his pets are listed, and what a pet eats is kept and asked. How: core/pet_said on the
test's own pet, with a stand-in update_pet that writes the dated note the real one does.
"""

from datetime import date
from types import SimpleNamespace

from core import pet_said
from core.relationships_manager import Pet


class _Pets:
    """A household's pets and nothing else."""

    def __init__(self, *pets):
        """Keeps the pets given."""
        self.pets = list(pets)

    def all_pets(self):
        """Every pet given."""
        return list(self.pets)


class _Actions:
    """update_pet as the real tool does it: a dated line on the pet's notes or medical notes."""

    def __init__(self, pets):
        """Keeps the pets it updates."""
        self.pets = pets

    def execute(self, context, name, args):
        """Adds today's dated note to the named pet and says "Updated"."""
        pet = next(p for p in self.pets.all_pets() if p.name == args["name"])
        line = f"{date.today().isoformat()}: " + (args.get("medical_note") or args.get("note"))
        if "medical_note" in args:
            pet.medical_notes = (pet.medical_notes + "\n" + line).strip()
        else:
            pet.notes = (pet.notes + "\n" + line).strip()
        return f"Updated {pet.name}."


def _context():
    """A household with one dog, Quillmutt, and one cat, and the stand-in update_pet."""
    pets = _Pets(Pet(pet_id="p1", name="Quillmutt", species="Dog"), Pet(pet_id="p2", name="Quillwhisk", species="Cat"))
    return SimpleNamespace(relationships=pets, assistant_actions=_Actions(pets))


def test_a_shot_s_due_date_is_kept_and_given_back():
    context = _context()
    assert pet_said.answer(context, "Quillmutt's rabies shot is due in March") == (
        "Kept: Quillmutt's rabies shot is due in March.")
    said = pet_said.answer(context, "when is Quillmutt's rabies shot due")
    assert said.endswith("Quillmutt's rabies shot is due in March.")
    said = pet_said.answer(context, "when is Quillmutt due for shots")
    assert "last shots I have" not in said and "is due in March" in said


def test_the_last_dose_is_found_without_his():
    context = _context()
    pet_said.answer(context, "I gave Quillmutt his flea medicine")
    said = pet_said.answer(context, "when did I last give Quillmutt flea medicine")
    assert said.startswith("Quillmutt's flea medicine: ") and "(today)" in said


def test_his_pets_are_listed_and_what_one_eats_is_kept():
    context = _context()
    assert pet_said.answer(context, "what pets do I have") == "You have 2 pets: Quillmutt (dog) and Quillwhisk (cat)."
    assert pet_said.answer(context, "what does Quillmutt eat").startswith("I don't have what Quillmutt eats.")
    assert pet_said.answer(context, "Quillmutt eats Purina Pro Plan") == "Kept: Quillmutt eats Purina Pro Plan."
    assert pet_said.answer(context, "what does Quillmutt eat").startswith("Quillmutt eats Purina Pro Plan (as of ")
    assert pet_said.answer(context, "Quillmutt eats 3 cups a day") is None
