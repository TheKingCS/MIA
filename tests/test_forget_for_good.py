"""
tests.test_forget_for_good
============================
Forgetting a memory is for good (Zac, 2026-12-30: "Erase it everywhere"; benchmark C02-T03): the forget leaves no
undo, and the copies of the memories file that held it go from "undo that" and from the lasting history, so a new
backup can't hold its words. Only that memory's copies go.
"""

from types import SimpleNamespace

import pytest

from core import change_history as ch
from core.undo_log import UndoLog, _holds, recording
from core.user_memory_manager import UserMemoryManager


@pytest.fixture
def mia(tmp_path, monkeypatch):
    """A memories store in a temp data folder, with an undo log, and the history kept there."""
    monkeypatch.setattr(ch, "DATA_DIR", tmp_path)
    ch._pruned.clear()
    context = SimpleNamespace(undo=UndoLog())
    return SimpleNamespace(dir=tmp_path, context=context, memories=UserMemoryManager(context, data_dir=tmp_path))


def kept_change(mia, label, do):
    """One change made the way MIA's tools make one: recorded, then kept in "undo that" and the history."""
    with recording(label, None) as c:
        made = do()
    c.summary = label
    mia.context.undo.add(c)
    return made


def blobs_holding(mia, needle: str) -> int:
    """How many kept copies in the history hold `needle` (opened when sealed, as the suite seals with its test key)."""
    return sum(1 for blob in (mia.dir / "history" / "blobs").glob("*.blob")
               if _holds(ch._get_blob(mia.dir / "history", blob.stem), [needle]))


def test_a_forgotten_memory_leaves_the_undo_log_and_the_history_and_nothing_else_does(mia):
    kept_change(mia, "remember_this text=My dog is called Rex", lambda: mia.memories.add_memory("My dog is called Rex"))
    secret = kept_change(mia, "remember_this text=My locker code is 4417",
                         lambda: mia.memories.add_memory("My locker code is 4417"))
    kept_change(mia, "remember_this text=I like oat milk", lambda: mia.memories.add_memory("I like oat milk"))
    assert blobs_holding(mia, secret.memory_id) == 1  # the copy taken before the oat milk was added

    mia.memories.delete_memory(secret.memory_id)

    assert mia.memories.get_memory(secret.memory_id) is None
    assert blobs_holding(mia, secret.memory_id) == 0
    assert blobs_holding(mia, "My dog is called Rex") == 1  # the copy from before it was kept stays
    log = (mia.dir / "history" / ch.LOG_NAME).read_text(encoding="utf-8")
    assert all("4417" not in e.summary for e in ch.entries(None)) and "4417" not in log
    assert [e.what for e in ch.entries(None)][-1] == "remember_this text=I like oat milk"  # the forget isn't a change
    assert not any(_holds(b, [secret.memory_id]) for c in mia.context.undo.recent(None) for b in c.files.values())
    # Undoing a change from before the forget is refused (the file changed since, and its copy is gone), never a way
    # back to the memory.
    found = ch.find(None, *ch.window("today"), "oat milk")
    done = ch.undo(mia.context, None, found)
    assert not done["undone"] and done["left"]
    assert mia.memories.get_memory(secret.memory_id) is None


def test_clearing_every_memory_is_for_good_too(mia):
    kept_change(mia, "remember_this text=My locker code is 4417", lambda: mia.memories.add_memory("My locker code is 4417"))
    first = mia.memories.all_memories()[0]
    kept_change(mia, "remember_this text=My dog is called Rex", lambda: mia.memories.add_memory("My dog is called Rex"))
    mia.memories.clear_all()
    assert mia.memories.all_memories() == [] and blobs_holding(mia, first.memory_id) == 0
    assert not any(_holds(b, [first.memory_id]) for c in mia.context.undo.recent(None) for b in c.files.values())


def test_the_forget_action_says_it_cant_be_undone():
    from core.action_effects import effect_of

    assert effect_of("memory.forget") == ("records", "irreversible")
