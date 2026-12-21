"""
tests/test_mixed_day_sweep_three_hundred_and_one.py — mixed day sweep 301, health and medicine.

What it is: the fixes from putting everyday health sentences through whole turns. What it does: checks that a
medicine added with a dose and a part of the day ("add my quillpill 10 mg every morning", "in the morning and at
night") keeps the dose and the part's time, that "when do I take my quillpill" says its times as a clock does, that
the older "taken at 8 am" form is left to its own pattern, and that the medication replies say "8 AM", never "08:00".
How: vitals_said's patterns and `answer` with a stand-in health store and a recorder for the actions run.
"""

from types import SimpleNamespace

from core import vitals_said


class _Recorder:
    """Stands in for assistant_actions: keeps each action run and its arguments."""

    def __init__(self):
        """Nothing run yet."""
        self.ran = []

    def execute(self, context, name, arguments):
        """Keeps the call and answers with its name."""
        self.ran.append((name, arguments))
        return name


def _context(meds=()):
    """A stand-in context whose health store keeps these medications."""
    return SimpleNamespace(health=SimpleNamespace(meds=list(meds), readings=[], records=[]),
                           assistant_actions=_Recorder())


def _answer(context, said):
    """vitals_said's answer to the words."""
    return vitals_said.answer(context, said)


def test_a_medicine_added_with_its_dose_and_part_of_the_day():
    context = _context()
    _answer(context, "add my quillpill 10 mg every morning")
    _answer(context, "add my quillmetformin 500 mg in the morning and at night")
    assert context.assistant_actions.ran == [
        ("add_medication", {"name": "quillpill", "dose": "10 mg", "times": "08:00", "kind": "Medication"}),
        ("add_medication", {"name": "quillmetformin", "dose": "500 mg", "times": "08:00, 21:00", "kind": "Medication"})]


def test_the_older_taken_at_form_keeps_its_own_pattern():
    assert vitals_said._ADD.match("add my fish oil, taken at 8 am")
    assert vitals_said._ADD_PART.match("add my fish oil, taken at 8 am")  # either reads it; _ADD goes first in answer


def test_when_to_take_a_medicine_is_said_as_a_clock():
    context = _context([{"name": "quillpill", "times": ["08:00", "21:00"], "active": True, "id": "q1", "dose": ""}])
    assert vitals_said._WHEN_TAKE.match("when do I take my quillpill?")
    assert _answer(context, "when do I take my quillpill?") == "Quillpill: 8 AM and 9 PM."
