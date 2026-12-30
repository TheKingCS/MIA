"""
tests.test_crash_leftovers
============================
What a forced stop part way through a save leaves, and how MIA deals with it (the certification checks C11-T05,
C14-T05 and C15-T01, docs/qa/DEFECT_REGISTER.md D-019, D-020, D-021): an atomic write's leftover temporary file is
swept once it's old enough, and at MIA's start however fresh it is, an upload is written whole before it gets its name, and with no model
answering the readiness check says so instead of naming the model from the settings, and the health report says
whether every store file reads.
"""

import os
import time

import pytest

from core import atomic_write
from core.my_files import MyFiles


def _aged(path, seconds):
    """Backdates a file's change time by `seconds`."""
    then = time.time() - seconds
    os.utime(path, (then, then))
    return path


def test_an_old_leftover_temp_file_is_swept_and_a_fresh_one_or_a_store_is_left(tmp_path):
    store = tmp_path / "tasks.json"
    store.write_text("[]", encoding="utf-8")
    old = tmp_path / ".tasks.json.ab12cd_9.tmp"
    old.write_text("half", encoding="utf-8")
    _aged(old, 3600)
    deep = tmp_path / "profiles" / "p1"
    deep.mkdir(parents=True)
    nested = deep / ".notes.json.zz99yy00.tmp"
    nested.write_text("half", encoding="utf-8")
    _aged(nested, 3600)
    fresh = tmp_path / ".tasks.json.qq11ww22.tmp"
    fresh.write_text("in progress", encoding="utf-8")
    other = tmp_path / ".notes.tmp"  # not an atomic write's name: left alone
    other.write_text("mine", encoding="utf-8")
    _aged(other, 3600)
    assert atomic_write.sweep_leftovers(tmp_path) == 2
    assert not old.exists() and not nested.exists()
    assert fresh.exists() and store.exists() and other.exists()


def test_the_sweep_of_a_folder_that_isnt_there_removes_nothing(tmp_path):
    assert atomic_write.sweep_leftovers(tmp_path / "nowhere") == 0


def test_an_upload_is_written_whole_under_a_hidden_name_first_and_a_left_part_is_never_listed(tmp_path, monkeypatch):
    files = MyFiles(tmp_path)
    (tmp_path / ".song.mp3.part").write_bytes(b"x" * 10)  # what a forced stop part way would leave
    saved = files.save("", "song.mp3", b"y" * 1000)
    names = [f["name"] for f in files.listing("")["files"]]
    assert saved == "song.mp3" and names == ["song.mp3"]
    assert (tmp_path / "song.mp3").read_bytes() == b"y" * 1000

    def broken_replace(src, dst):
        """A stop between writing and putting in place."""
        raise OSError("stopped")

    monkeypatch.setattr("core.my_files.os.replace", broken_replace)
    with pytest.raises(OSError):
        files.save("", "photo.jpg", b"z" * 500)
    assert not (tmp_path / "photo.jpg").exists() and not (tmp_path / ".photo.jpg.part").exists()


def test_with_no_model_answering_the_readiness_check_doesnt_name_the_settings_model(monkeypatch):
    from core import inspection, model_registry

    monkeypatch.setattr(model_registry, "runtime_info", lambda context: {
        "runtime": "Ollama", "model": "qwen2.5:14b", "loaded": None, "source": "MIA's settings",
        "problem": "Ollama isn't answering"})
    evidence, gaps = inspection._ai_runtime(object())
    facts = {e.fact: e.value for e in evidence}
    assert "ai.model" not in facts and "ai.configured_model" in facts
    assert gaps and "answering" in str(gaps[0])


def test_with_the_model_answering_the_readiness_check_names_it(monkeypatch):
    from core import inspection, model_registry

    monkeypatch.setattr(model_registry, "runtime_info", lambda context: {
        "runtime": "Ollama", "model": "qwen2.5:14b", "loaded": True, "source": "Ollama"})
    evidence, gaps = inspection._ai_runtime(object())
    assert any(getattr(e, "fact", None) == "ai.model" for e in evidence) and gaps == []


def test_the_health_reports_store_line_says_ok_counts_sealed_and_names_a_broken_file(tmp_path):
    from core.runtime import stores_health

    (tmp_path / "tasks.json").write_text("[]", encoding="utf-8")
    (tmp_path / "profiles" / "p1").mkdir(parents=True)
    (tmp_path / "profiles" / "p1" / "notes.json").write_text("MIA-SEALED-1:abc", encoding="utf-8")
    (tmp_path / ".hidden.json").write_text("{", encoding="utf-8")
    assert stores_health(tmp_path) == {"state": "ok", "files": 2, "sealed": 1, "unreadable": []}
    (tmp_path / "budget.json").write_text('{"bills": [', encoding="utf-8")
    found = stores_health(tmp_path)
    assert found["state"] == "unreadable" and found["unreadable"] == ["budget.json"] and found["files"] == 3


def test_at_start_every_leftover_goes_however_fresh(tmp_path):
    fresh = tmp_path / ".tasks.json.qq11ww22.tmp"
    fresh.write_text("half", encoding="utf-8")
    assert atomic_write.sweep_leftovers(tmp_path, older_than=0) == 1 and not fresh.exists()
