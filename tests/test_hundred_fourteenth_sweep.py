"""
tests.test_hundred_fourteenth_sweep
=====================================

A project of his finished, said as he goes (a whole-turn sweep, 2026-12-03): "I finished the garage rewire" was kept
as a generic note and "the garage rewire is done" went to the model. Now core/assistant_turn._told_reply sets one of
his own projects Complete through project.edit (as the Projects page does: undoable, its skill credited by the store),
says when it already is, and leaves "half done", another's thing or something that isn't a project alone.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, project_time


def _context(monkeypatch, status="Active"):
    """His one project, the Garage Rewire, and a stand-in for project.edit."""
    import core.actions as actions

    project = E(name="Garage Rewire", project_id="p1", status=status)
    monkeypatch.setattr(project_time, "project_named", lambda context, words, whole=False: (
        project if "garage rewire" in words.lower() else None))
    ran = []
    monkeypatch.setattr(actions, "run_as_tool", lambda context, kind, params: ran.append((kind, params)) or
                        "Garage Rewire is updated.")
    monkeypatch.setitem(actions.ACTION_TYPES, "project.edit", object())
    return E(assistant_actions=E(_actions={}, execute=lambda *a: "x"), projects=object()), ran


def test_a_project_finished(monkeypatch):
    """Finished or done: Complete through project.edit, said plainly."""
    for words in ("I finished the garage rewire", "the garage rewire is done", "we finally finished the garage rewire"):
        context, ran = _context(monkeypatch)
        said = assistant_turn._told_reply(context, words)
        assert said.startswith("Marked Garage Rewire complete. Well done."), words
        assert ran == [("project.edit", {"project_id": "p1", "status": "Complete"})], words


def test_what_is_never_finished(monkeypatch):
    """Already complete is said; half done, his coffee or the laundry never changes anything."""
    context, ran = _context(monkeypatch, status="Complete")
    assert assistant_turn._told_reply(context, "I finished the garage rewire") == "Garage Rewire is already marked complete."
    context, ran = _context(monkeypatch)
    for words in ("the garage rewire is half done", "I finished my coffee", "the laundry is done",
                  "the garage rewire is almost done"):
        assistant_turn._told_reply(context, words)
    assert ran == []


def test_what_the_review_found(monkeypatch):
    """The project named whole ("the garage" is never the Garage Rewire), and the change recorded so "undo that"
    puts it back."""
    context, ran = _context(monkeypatch)
    asked = []
    monkeypatch.setattr(project_time, "project_named", lambda ctx, words, whole=False: asked.append(whole) or None)
    assistant_turn._told_reply(context, "I finished the garage")
    assert asked == [True] and ran == []
    from core.undo_log import UndoLog

    context, ran = _context(monkeypatch)
    context.undo = UndoLog()
    kept = []
    monkeypatch.setattr(context.undo, "add", lambda change: kept.append(change))
    assistant_turn._told_reply(context, "I finished the garage rewire")
    assert ran and kept and kept[0].summary == "marked Garage Rewire complete"
