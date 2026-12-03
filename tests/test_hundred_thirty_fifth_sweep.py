"""
tests.test_hundred_thirty_fifth_sweep
=======================================

Off-grid days, through a whole turn (a sweep, 2026-12-03): "what should I do before the storm?", "how do I prepare for
a winter storm?", "how long will my firewood last?", "what uses the most power in my house?" and "can my generator run
the well pump?" went to the model; each reaches the code that answers it (the storm checklist from his records, the
firewood check, his biggest loads, the generator's size against the load). "How prepared am I for a power outage?"
keeps its outage plan.
"""

from __future__ import annotations

from core import assistant_turn


def _routes(said):
    """The routes whose words match, in order."""
    return [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]


def test_the_storm_said_any_way():
    """What to do before it, how to prepare, and how prepared he is."""
    for said, kind in (("what should I do before the storm?", "storm"), ("how do I prepare for a winter storm?", "winter storm"),
                       ("how prepared am I for a power outage?", "power outage")):
        found = assistant_turn._STORM_READY.match(said)
        assert found and found.group("kind").lower() == kind, said


def test_each_reaches_its_route():
    """The woodpile, the biggest loads and the generator's load."""
    for said, name in (("how long will my firewood last?", "firewood_check"),
                       ("what uses the most power in my house?", "biggest_loads"),
                       ("can my generator run the well pump?", "generator_size"),
                       ("can a 3500 watt generator run the freezer?", "generator_size")):
        assert name in _routes(said), said
