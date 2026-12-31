"""
tests.test_fact_clash
=======================

A fact that contradicts a kept one is asked about before it replaces it (core/fact_clash.py, Zac's pick of
2026-12-31 for D-016): which facts clash and which can both be true; remember_this asks and keeps nothing, then on his
yes replaces the old one; and a memory no longer current is never handed to the model as a current fact.
"""

from types import SimpleNamespace

from core import fact_clash
from tests.test_passing_mentions import ctx  # noqa: F401 - the fixture: her stores on temporary files


def _kept(*texts):
    """Memories with these texts, all current."""
    return [SimpleNamespace(text=t, holds_until="", memory_id=str(i)) for i, t in enumerate(texts)]


def test_the_same_kind_of_thing_said_differently_about_one_subject_clashes():
    assert fact_clash.clashing("My barn is green.", _kept("My barn is red.")).text == "My barn is red."
    assert fact_clash.clashing("Our well is 220 feet deep.", _kept("Our well is 180 feet deep.")) is not None
    assert fact_clash.clashing("My cat is called Pepper.", _kept("My cat is called Salt.")) is not None
    assert fact_clash.clashing("My mower takes 10W-30.", _kept("My mower takes SAE 30.")) is None  # not a figure each


def test_facts_that_can_both_be_true_are_kept_as_before():
    assert fact_clash.clashing("My barn is red.", _kept("My barn is a pole barn.")) is None
    assert fact_clash.clashing("My well is 180 feet deep.", _kept("My well pump is 1 hp.")) is None  # another subject
    assert fact_clash.clashing("My barn is red.", _kept("My barn is red.")) is None  # the same, not a clash
    old = SimpleNamespace(text="My barn is red.", holds_until="2025-01-01", memory_id="1")
    assert fact_clash.clashing("My barn is green.", [old]) is None  # no longer current: nothing to replace


def _memories(ctx, tmp_path):
    """Her memories store on a temporary folder, for this life."""
    from core.actions import ActionCenter
    from core.user_memory_manager import UserMemoryManager

    ctx.user_memories = UserMemoryManager(ctx, data_dir=tmp_path)
    if getattr(ctx, "actions", None) is None:
        ctx.actions = ActionCenter()
    return ctx.user_memories


def test_remember_this_asks_first_and_replaces_only_on_his_yes(ctx, tmp_path):  # noqa: F811
    _memories(ctx, tmp_path)
    run = ctx.assistant_actions.execute
    run(ctx, "remember_this", {"fact": "My canoe is green."})
    asked = run(ctx, "remember_this", {"fact": "My canoe is yellow."})
    assert "Should \u201cMy canoe is yellow.\u201d replace what you told me before?" in asked
    assert [m.text for m in ctx.user_memories.all_memories() if "canoe" in m.text] == ["My canoe is green."]
    run(ctx, "remember_this", {"fact": "My canoe is yellow.", "replaces": "yes"})
    assert [m.text for m in ctx.user_memories.all_memories() if "canoe" in m.text] == ["My canoe is yellow."]


def test_a_memory_no_longer_current_is_never_a_turns_current_fact(ctx, tmp_path):  # noqa: F811
    from core.assistant_chat import turn_memories

    _memories(ctx, tmp_path)
    ctx.assistant_actions.execute(ctx, "remember_this", {"fact": "My canoe is green."})
    kept = next(m for m in ctx.user_memories.all_memories() if m.text == "My canoe is green.")
    kept.holds_until = "2020-05-01"
    assert all(m.text != "My canoe is green." for m in turn_memories(ctx, "What color is my canoe?"))
