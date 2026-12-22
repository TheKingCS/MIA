"""
tests/test_mixed_day_sweep_three_hundred_and_four.py — mixed day sweep 304, the vehicles' parts.

What it is: the fixes from putting everyday vehicle and equipment sentences through whole turns. What it does:
checks that "what parts does the mower take" and "what parts do I need for the mower" reach list_asset_parts with the
asset's words, and that "the quillrover uses the oil filter" (the way list_asset_parts says to say it) reaches
add_asset_part for an asset of his, while "my dog takes a pill" (no such asset) and "the mower needs a new blade" (an
upkeep job) never do. How: _own_tool_reply with a stand-in Garage and a recorder for the actions run.
"""

from types import SimpleNamespace

from core import assistant_turn


class _Recorder:
    """Stands in for assistant_actions: keeps each action run and its arguments."""

    _actions = {"list_asset_parts": 1, "add_asset_part": 1}

    def __init__(self):
        """Nothing run yet."""
        self.ran = []

    def execute(self, context, name, arguments):
        """Keeps the call and answers with its name."""
        self.ran.append((name, arguments))
        return name


def _context():
    """A stand-in context whose Garage holds one asset, the Quillrover."""
    rover = SimpleNamespace(name="Quillrover", asset_id="a1")
    return SimpleNamespace(maintenance=SimpleNamespace(all_assets=lambda: [rover]), assistant_actions=_Recorder())


def test_parts_questions_reach_list_asset_parts():
    for said, named in (("what parts does the quillrover take?", "quillrover"),
                        ("what parts do I need for the quillrover", "quillrover"),
                        ("show me the parts for my quillrover", "quillrover")):
        found = assistant_turn._ASSET_PARTS_ASK.match(said)
        assert found and (found.group("a") or found.group("b") or found.group("c")) == named, said
    context = _context()
    assert assistant_turn._own_tool_reply(context, "what parts does the quillrover use") == "list_asset_parts"
    assert context.assistant_actions.ran[-1] == ("list_asset_parts", {"asset": "quillrover"})


def test_a_part_said_for_his_asset_is_kept():
    context = _context()
    assert assistant_turn._own_tool_reply(context, "the quillrover uses the oil filter") == "add_asset_part"
    assert context.assistant_actions.ran[-1] == ("add_asset_part", {"asset": "Quillrover", "part": "oil filter"})


def test_words_that_are_no_part_of_his_assets_are_left_alone():
    assert not assistant_turn._ASSET_USES.match("the quillrover needs a new blade")
    context = _context()
    assistant_turn._own_tool_reply(context, "my dog takes a pill")
    assert "add_asset_part" not in [n for n, _ in context.assistant_actions.ran]
