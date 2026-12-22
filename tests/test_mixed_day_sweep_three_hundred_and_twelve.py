"""
tests/test_mixed_day_sweep_three_hundred_and_twelve.py — mixed day sweep 312, outdoors.

What it is: the fixes from putting everyday hunting and fishing sentences through whole turns. What it does: checks
that where his outdoor gear is kept ("the tree stand is on the north ridge") is recognised and asked back ("where did
I put my tree stand"), that "what did I catch last time" says his last day's catch from his own log (or that none is
logged), and that "is it a good day to fish" reaches the fishing-time answer. How: the patterns directly, and
catch_log.last_said with stand-in catches.
"""

from datetime import date, datetime

from core import assistant_turn, catch_log


def test_his_outdoor_gear_kept_and_asked():
    found = assistant_turn._KEPT_IN.match("the tree stand is on the north ridge")
    assert found.group("thing") == "tree stand" and found.group("place") == "on the north ridge"
    assert assistant_turn._KEPT_IN.match("I put the trail cam on the oak by the creek")
    assert assistant_turn._WHERE_IS.match("where did I put my tree stand").group("what") == "tree stand"
    assert assistant_turn._WHERE_IS.match("where do we keep the tackle box").group("what") == "tackle box"
    assert not assistant_turn._KEPT_IN.match("the dog is in the yard")


def test_the_last_catch_from_his_own_log(monkeypatch):
    rows = [{"species": "catfish", "length": 18.0, "weight": None, "where": "Quillbrook", "at": datetime(2026, 12, 20, 7)},
            {"species": "bass", "length": None, "weight": None, "where": "", "at": datetime(2026, 12, 20, 6)},
            {"species": "bass", "length": None, "weight": None, "where": "", "at": datetime(2026, 12, 20, 6)},
            {"species": "crappie", "length": None, "weight": None, "where": "", "at": datetime(2026, 11, 2, 6)}]
    monkeypatch.setattr(catch_log, "catches", lambda c: rows)
    assert catch_log.last_said(None, date(2026, 12, 22)) == (
        "Your last catch was on Sunday, December 20 (2 days ago): 1 catfish, 2 bass at Quillbrook (catfish 18 in).")
    monkeypatch.setattr(catch_log, "catches", lambda c: [])
    assert catch_log.last_said(None).startswith("No catches logged yet.")


def test_the_fishing_questions_are_recognised():
    assert assistant_turn._LAST_CATCH.match("what did I catch last time?")
    assert assistant_turn._LAST_CATCH.match("what was my last catch")
    assert assistant_turn._FISH_WHEN.search("is it a good day to fish")
    assert not assistant_turn._LAST_CATCH.match("what did I catch at the pond")
