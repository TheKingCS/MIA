"""
tests/test_mixed_day_sweep_three_hundred.py — mixed day sweep 300, the shop's materials by voice.

What it is: the fix from putting everyday project and shop sentences through whole turns, where every materials
sentence went to the model. What it does: checks that "what materials do I have" lists them, "how much quillmaple do
I have" reads one of his materials, "I used 2 boards of quillmaple" takes them off, "add 4 boards of quillmaple to my
materials" adds to it (or adds a new material with its amount and unit), and that a word naming none of his
materials ("how much flour do I have", "I used 3 cups of flour") is left for the pantry. How: _materials_said with a
stand-in materials store and a recorder for the actions run.
"""

from types import SimpleNamespace

from core import assistant_turn


class _Recorder:
    """Stands in for assistant_actions: keeps each action run and its arguments."""

    def __init__(self):
        """Nothing run yet."""
        self.ran = []

    def execute(self, context, name, arguments):
        """Keeps the call and answers with its name."""
        self.ran.append((name, arguments))
        return name


def _context():
    """A stand-in context with two materials, Quillmaple boards and Quillpine sheets."""
    maple = SimpleNamespace(name="Quillmaple", unit="boards", quantity_on_hand=6, reorder_threshold=6)
    pine = SimpleNamespace(name="Quillpine plywood", unit="sheets", quantity_on_hand=3, reorder_threshold=0)
    return SimpleNamespace(materials=SimpleNamespace(all_materials=lambda: [maple, pine]),
                           assistant_actions=_Recorder())


def test_the_materials_list_is_asked_for():
    context = _context()
    assert assistant_turn._materials_said(context, "what materials do I have?") == "list_materials"
    assert assistant_turn._materials_said(context, "show me my materials") == "list_materials"


def test_how_much_of_one_material_is_on_hand():
    said = assistant_turn._materials_said(_context(), "how much quillmaple do I have")
    assert said == "Quillmaple: 6 boards on hand. That's at or below your reorder level."
    assert assistant_turn._materials_said(_context(), "how many sheets of quillpine do I have left") == \
        "Quillpine plywood: 3 sheets on hand."


def test_material_used_comes_off():
    context = _context()
    assistant_turn._materials_said(context, "I used 2 boards of quillmaple on the bench")
    assert context.assistant_actions.ran == [("adjust_material_quantity", {"name": "Quillmaple", "delta": -2.0})]


def test_material_added_goes_on_or_is_kept_new():
    context = _context()
    assistant_turn._materials_said(context, "add 4 boards of quillmaple to my materials")
    assistant_turn._materials_said(context, "add 10 boards of cherry to my materials")
    assert context.assistant_actions.ran == [
        ("adjust_material_quantity", {"name": "Quillmaple", "delta": 4.0}),
        ("add_material", {"name": "Cherry", "unit": "boards", "quantity_on_hand": 10.0})]


def test_words_naming_none_of_his_materials_are_left_alone():
    context = _context()
    for said in ("how much flour do I have", "I used 3 cups of flour", "how many eggs do we have"):
        assert assistant_turn._materials_said(context, said) is None, said
    assert context.assistant_actions.ran == []
