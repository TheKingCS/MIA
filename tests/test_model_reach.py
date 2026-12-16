"""
tests.test_model_reach
========================

When no model answers a turn, MIA says what didn't (core/model_reach.py, 2026-12-16): on the phone, whether its own
model isn't there, isn't started, is loading or stopped; on a computer, that its own model isn't running.
"""

from types import SimpleNamespace

from core import model_reach as m


def _phone(state="stopped", downloaded=False, note="", error=""):
    """A phone's model state, as core/local_model.LocalModels.status() gives it."""
    status = {"server": {"state": state, "error": error}, "models": [{"downloaded": downloaded}]}
    return SimpleNamespace(local_models=SimpleNamespace(status=lambda: status, note=note), llm=None)


def test_a_phone_without_its_own_model_says_how_to_set_one_up():
    assert m.unavailable_reply(_phone()) == m.NO_PHONE_MODEL
    assert m.unavailable_reply(_phone(downloaded=True)) == m.PHONE_NOT_STARTED


def test_a_phone_model_loading_or_stopped_says_so_and_why():
    assert m.unavailable_reply(_phone("starting")) == m.PHONE_LOADING
    stopped = m.unavailable_reply(_phone("error", True, error="It took too long to load."))
    assert "stopped (it took too long to load)" in stopped
    assert "stopped (mia closed while loading" in m.unavailable_reply(_phone(note="MIA closed while loading Qwen last "
                                                                                   "time, so it didn't load again."))
    assert m.unavailable_reply(_phone("ready", True)) == m.PHONE_READY


def test_a_computer_says_its_own_model_isnt_running_and_a_linked_one_the_home_computer():
    assert m.unavailable_reply(SimpleNamespace(llm=SimpleNamespace(home=None))) == m.THIS_COMPUTER
    assert m.unavailable_reply(SimpleNamespace(llm=SimpleNamespace(home=object()))) == m.GENERAL


def test_a_state_it_cannot_read_falls_back_to_the_general_words():
    def broken():
        """A status that fails."""
        raise OSError("gone")
    assert m.unavailable_reply(SimpleNamespace(local_models=SimpleNamespace(status=broken, note=""))) == m.GENERAL
