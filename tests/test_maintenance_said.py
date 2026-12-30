"""
tests.test_maintenance_said
=============================

A sixteenth live sweep (2026-12-01): "I need to change the oil in the truck" is never marked done
(core/assistant_turn._NOT_DONE), "when did I last change the truck's oil?" and "what maintenance is due?" are read
from his records (core/maintenance_said.py); a verb never names a task, and saying it's done lets a completion run.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, maintenance_said


def _maint():
    """A truck with an oil change done in September every 180 days, and a mower task never logged."""
    truck = E(asset_id="t", name="Truck")
    mower = E(asset_id="m", name="Riding Mower")
    tasks = {"t": [E(title="Oil change", last_completed="2026-09-01", interval_days=90, starts_on="")],
             "m": [E(title="Sharpen blades", last_completed=None, interval_days=60, starts_on="")]}
    return E(all_assets=lambda: [truck, mower], tasks_for_asset=lambda aid: tasks[aid])


def test_when_it_was_last_done_and_whats_due():
    context = E(maintenance=_maint())
    said = maintenance_said.last_done(context, "when did I last change the truck's oil?", date(2026, 12, 1))
    assert said.startswith("The Truck's oil change was last done Sep 1, 2026 (91 days ago); next due Nov 30, 1 days "
                           "overdue")
    due = maintenance_said.due(context, date(2026, 12, 1))
    assert due.startswith("Due: Truck's oil change 1 days overdue.") and "Riding Mower's sharpen blades" in due


def test_needing_to_do_it_is_never_doing_it():
    assert assistant_turn._NOT_DONE.search("I need to change the oil in the truck")
    assert not assistant_turn._NOT_DONE.search("I changed the oil in the truck")
    assert assistant_turn._DID_IT.search("I paid the electric bill but need to pay water next")


def test_his_words_reach_each():
    def first(words):
        """The first code route these words reach."""
        return next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search(words)), None)

    for words, name in (("when did I last change the truck's oil?", "maintenance_last_done"),
                        ("what maintenance is due?", "maintenance_due")):
        assert first(words) == name, words


def test_a_verb_never_names_a_task_and_saying_its_done_lets_it_run():
    """The review (2026-12-01): "when did I last check my email" is never the smoke detectors' check; "I want to mark
    the oil change done" and "oil change done, I'm going to do the filter next week" are completions; "gotta change
    the oil" and "the electric bill is due friday" aren't."""
    house = E(asset_id="h", name="House")
    maint = E(all_assets=lambda: [house], tasks_for_asset=lambda a: [E(title="Check smoke detectors",
                                                                       last_completed="2026-11-21", interval_days=180, starts_on="")])
    assert maintenance_said.task_named(E(maintenance=maint), "when did I last check my email")[0] is None
    for words in ("I want to mark the oil change done", "oil change done, I'm going to do the filter next week",
                  "I've paid the electric bill, remind me next month"):
        assert assistant_turn._DID_IT.search(words), words
    for words in ("gotta change the oil", "the electric bill is due friday", "the oil needs changing"):
        assert assistant_turn._NOT_DONE.search(words) and not assistant_turn._DID_IT.search(words), words
