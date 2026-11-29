"""
tests.test_build_sequence
===========================

A house build in order with the weather each phase needs (core/build_sequence): the phases and what each needs first,
the forecast read for concrete, wind, shingles and paint, his house-build mission's ticks, and the words.
"""

from datetime import date, timedelta
from types import SimpleNamespace

import pytest

from core import assistant_turn, build_sequence as bs

TODAY = date(2026, 12, 1)  # a Tuesday


def _days(*spec):
    """Forecast days from TODAY: (high, low, rain %, gust mph) each."""
    return [{"date": (TODAY + timedelta(days=i)).isoformat(), "high": h, "low": low, "rain": r, "gust": g}
            for i, (h, low, r, g) in enumerate(spec)]


WEEK = _days((60, 45, 10, 10), (58, 44, 80, 15), (55, 30, 10, 10), (62, 48, 0, 35), (66, 50, 0, 10),
             (70, 52, 10, 12), (72, 55, 0, 8))


class _Missions:
    """A stand-in missions store."""

    def __init__(self):
        """No missions yet."""
        self.kept = []

    def all_missions(self):
        """The missions made."""
        return list(self.kept)

    def add_mission(self, name, **fields):
        """A new mission with no objectives."""
        mission = SimpleNamespace(mission_id=str(len(self.kept)), name=name, status="active", objectives=[], **fields)
        self.kept.append(mission)
        return mission

    def add_objective(self, mission_id, description, metric_type, target):
        """An objective on a mission."""
        self.kept[int(mission_id)].objectives.append(SimpleNamespace(description=description, target=target,
                                                                     progress=0))


def test_the_phases_go_in_order_and_each_needs_what_comes_before():
    ids = [p.id for p in bs.PHASES]
    for phase in bs.PHASES:
        assert all(ids.index(n) < ids.index(phase.id) for n in phase.needs), phase.id
    assert [p.id for p in bs.ready(set())] == ["site"]
    assert {p.id for p in bs.ready({"site", "footings", "foundation", "floor", "walls", "roof", "dry_in"})} == {
        "roofing", "rough_ins", "exterior"}
    assert "rough_ins" in bs.BY_ID["insulation"].needs and "insulation" in bs.BY_ID["drywall"].needs


def test_the_weather_rules_for_each_phase():
    concrete = bs.check(bs.BY_ID["footings"], WEEK)
    assert not concrete[0]["ok"] and "below 40 F" in concrete[0]["why"][0]  # Thursday's 30 within three days
    assert not concrete[1]["ok"] and any("80% chance of rain" in w for w in concrete[1]["why"])
    assert concrete[3]["ok"] and concrete[4]["ok"]
    walls = bs.check(bs.BY_ID["walls"], WEEK)
    assert not walls[3]["ok"] and "gusts to 35 mph" in walls[3]["why"][0] and walls[1]["ok"]  # 80% rain: framing ok
    cold = _days((35, 20, 0, 5))
    assert "sealant strips won't seal" in bs.check(bs.BY_ID["roofing"], cold)[0]["why"][0]
    celsius = [{"date": TODAY.isoformat(), "high": 2, "low": -5, "rain": 0, "gust": 20}]
    assert not bs.check(bs.BY_ID["roofing"], celsius, "°C")[0]["ok"]  # 2 C is under 40 F


def test_whats_next_from_his_mission_with_the_week(monkeypatch):
    monkeypatch.setattr(bs, "_forecast", lambda context: (WEEK, "°F"))
    context = SimpleNamespace(missions=_Missions())
    said = bs.say_next(context, TODAY)
    assert said.startswith("From the start") and "Next: Permits, 811 and the site" in said
    assert bs.make_mission(context).startswith("Made the mission \"Build the house\" with 14 phases")
    for objective in context.missions.kept[0].objectives[:2]:
        objective.progress = 1
    said = bs.say_next(context, TODAY)
    assert said.startswith("Next: Foundation walls or the slab") and "Good days for it: Friday, Saturday" in said
    assert "Not: today (below 40 F" in said and "Until the next phase: A slab cures moist" in said
    assert bs.make_mission(context).startswith("Your house build is already in Missions")


def test_the_words_reach_it(monkeypatch):
    monkeypatch.setattr(bs, "_forecast", lambda context: (WEEK, "°F"))
    ask = lambda words: assistant_turn._own_tool_reply(SimpleNamespace(), words)  # noqa: E731
    assert ask("what's next on the house?").startswith("From the start")
    assert ask("what order do I build a house in?").startswith("In order: 1. Permits, 811")
    assert ask("how long can the frame sit open?").startswith("An open frame can take rain")
    can = bs.say_can(SimpleNamespace(), "can I pour the footings thursday", TODAY)
    assert can.startswith("Not Thursday: below 40 F")
    assert bs.say_can(SimpleNamespace(), "can I pour the footings friday", TODAY).startswith("Not Friday") is False
    assert bs.say_can(SimpleNamespace(), "is it a good week to shingle", TODAY).startswith("Good days for it")
    assert bs.say_can(SimpleNamespace(), "can we drywall saturday", TODAY).startswith("Hang, tape and finish")
    assert ask("can I have a cookie") is None and ask("what's next on my reading list") is None
    assert bs.reply(SimpleNamespace(), "should I paint the shed") is None
