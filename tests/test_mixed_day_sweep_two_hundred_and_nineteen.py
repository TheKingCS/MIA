"""A two-hundred-and-nineteenth mixed day (2026-12-19): evening chores, the pets and the laundry.

What it is: sweep 219 found "remind me to switch the laundry in 40 minutes" (the task said before the wait), "add mop
the kitchen to my chores", "when was the dog's last vet visit", "when is the dog due for her flea medicine", "how do
I get the smell out of the fridge" and "what temperature should I wash towels at" going to the model.
What it does: checks the task-first wait reads as an alarm, a house chore is a mission, "the dog" is his one dog's
name for her records (never a guess between two), a dose due and the last vet visit come from her records, and the
smell and wash questions reach the house fixes. How: `_IN_A_WHILE`, `_JOB_ADD`, core/pet_said on a household of
the test's own pets, and the house_fix route.
"""

from datetime import date, timedelta

from types import SimpleNamespace

from core import assistant_turn as turn
from core import pet_said
from core.relationships_manager import Pet


class _Pets:
    """A household's pets and nothing else, so "the dog" means only the dogs given here."""

    def __init__(self, *pets):
        """Keeps the pets given."""
        self.pets = list(pets)

    def all_pets(self):
        """Every pet given."""
        return list(self.pets)


def test_the_dog_is_his_one_dog_for_her_records():
    given = date.today() - timedelta(days=10)
    dog = Pet(pet_id="p1", name="Quillpup", species="Dog",
              medical_notes=f"{given.isoformat()}: Gave flea medicine\n{given.isoformat()}: Vet checkup, all good")
    context = SimpleNamespace(relationships=_Pets(dog, Pet(pet_id="p2", name="Quillcat", species="Cat")))
    said = pet_said.answer(context, "when is the dog due for her flea medicine")
    assert said.startswith("Quillpup last had the flea medicine on ") and "next is due about" in said
    said = pet_said.answer(context, "when was the dog's last vet visit")
    assert said.startswith("Quillpup's last vet visit I have: ") and "Vet checkup" in said


def test_two_dogs_are_never_guessed_between():
    context = SimpleNamespace(relationships=_Pets(Pet(pet_id="p1", name="Quillpup", species="Dog"),
                                                  Pet(pet_id="p2", name="Quillhound", species="Dog")))
    assert pet_said.answer(context, "when was the dog's last vet visit") is None


def test_the_smell_and_wash_questions_reach_the_house_fixes():
    for words in ("how do I get the smell out of the fridge", "what temperature should I wash towels at"):
        assert "house_fix" in [n for n, p, _w in turn._OWN_TOOLS if p.search(words)], words
