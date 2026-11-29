"""
tests.test_build_sequence
===========================

A house build in order with the weather each phase needs (core/build_sequence): the phases and what each needs first,
the forecast read for concrete (frozen ground, the nights after, the forecast's end), roof work in rain or ice, wind,
shingles and paint, each reason a no or a care, missing figures never a yes, his own unit, his house-build mission's
ticks (a slab house skipping the floor, a finished mission), the days his words name, and the words (a building part
named, never "frame a picture").
"""

from datetime import date, timedelta
from types import SimpleNamespace

import pytest

from core import assistant_turn, build_sequence as bs

TODAY = date(2026, 12, 1)  # a Tuesday


def _days(*spec, start=TODAY):
    """Forecast days from `start`: (high, low, rain %, gust) each."""
    return [{"date": (start + timedelta(days=i)).isoformat(), "high": h, "low": low, "rain": r, "gust": g}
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


def _tick(context, *ids):
    """Ticks his mission's steps for these phases."""
    for objective in context.missions.kept[0].objectives:
        if bs._phase_of(objective.description).id in ids:
            objective.progress = 1


def test_the_phases_go_in_order_and_each_needs_what_comes_before():
    ids = [p.id for p in bs.PHASES]
    for phase in bs.PHASES:
        assert all(ids.index(n) < ids.index(phase.id) for n in phase.needs), phase.id
    assert [p.id for p in bs.ready(set())] == ["site"]
    assert "roofing" in bs.BY_ID["insulation"].needs and "rough_ins" in bs.BY_ID["insulation"].needs
    assert bs.BY_ID["walls"].needs == ("foundation",)  # a slab house frames on the slab
    assert "framing and rough-in inspections" in bs.BY_ID["rough_ins"].inspection
    assert bs.BY_ID["dry_in"].name.index("house wrap") < bs.BY_ID["dry_in"].name.index("windows")


def test_the_reviews_unsafe_days_are_never_a_yes():
    ice = _days((33, 28, 100, 24))
    assert not bs.check(bs.BY_ID["roof"], ice)[0]["ok"]
    frozen = _days((20, 5, 0, 5), (25, 10, 0, 5), (45, 41, 0, 5), (50, 42, 0, 5), (52, 44, 0, 5))
    pour = bs.check(bs.BY_ID["footings"], frozen)[2]
    assert not pour["ok"] and "concrete never goes on frozen ground" in pour["why"][0]
    last = bs.check(bs.BY_ID["footings"], WEEK)[-1]
    assert not last["ok"] and "aren't in the forecast yet" in last["why"][0]
    missing = [{"date": TODAY.isoformat(), "high": None, "low": None, "rain": 0, "gust": 0}]
    assert bs.check(bs.BY_ID["roofing"], missing)[0]["why"] == ["the forecast is missing that day's figures"]
    hot = _days((95, 70, 0, 30), (95, 70, 0, 5), (95, 70, 0, 5))
    paint = bs.check(bs.BY_ID["paint_out"], hot)[0]
    assert paint["ok"] and len(paint["care"]) == 2
    assert bs.check(bs.BY_ID["roofing"], _days((41, 10, 0, 5)))[0]["care"]


def test_the_weather_rules_for_each_phase():
    concrete = bs.check(bs.BY_ID["footings"], WEEK)
    assert not concrete[0]["ok"] and "below 40 F" in concrete[0]["why"][0]
    assert not concrete[1]["ok"] and concrete[3]["ok"] and "gusts to 35 mph" in concrete[3]["care"][0]
    walls = bs.check(bs.BY_ID["walls"], WEEK)
    assert not walls[3]["ok"] and "gusts to 35 mph" in walls[3]["why"][0] and walls[1]["ok"]
    assert bs.check(bs.BY_ID["siding"], _days((30, 10, 0, 5)))[0]["ok"]  # siding isn't held by paint's 50 F
    celsius = [{"date": TODAY.isoformat(), "high": 2, "low": -5, "rain": 0, "gust": 41}]
    said = bs.week_for(bs.BY_ID["roofing"], celsius, "°C", TODAY)
    assert "4 C" in said and "41 km/h" in said and "F" not in said.replace("Friday", "")


def test_whats_next_from_his_mission_with_the_week(monkeypatch):
    monkeypatch.setattr(bs, "_forecast", lambda context: (WEEK, "°F"))
    context = SimpleNamespace(missions=_Missions())
    assert bs.say_next(context, TODAY).startswith("From the start")
    assert bs.make_mission(context).startswith('Made the mission "Build the house" with 17 phases')
    _tick(context, "site", "utilities", "footings")
    said = bs.say_next(context, TODAY)
    assert said.startswith("Next: Foundation walls or the slab") and "Not: today (below 40 F" in said
    _tick(context, "foundation", "walls")
    assert bs.say_next(context, TODAY).startswith("Next: Dampproof the foundation")  # a slab house: the floor skipped
    context.missions.kept[0].status = "completed"
    assert bs.say_next(context, TODAY).startswith("Your house build mission is finished")
    context.missions.kept.append(SimpleNamespace(name="Build the housewarming playlist", status="active",
                                                 objectives=[]))
    assert bs._mission(context) is None


@pytest.mark.parametrize("words, start", [
    ("can I pour the footings thursday", "Not Thursday: below 40 F"),
    ("can I dig the footings thursday", "Yes, Thursday suits it"),
    ("can I set the trusses friday", "Not Friday: gusts to 35 mph"),
    ("is it a good week to shingle the roof", "Good days for it"),
    ("can we hang drywall saturday", "Hang, tape and finish the drywall is inside work"),
    ("can I paint the walls thursday", "Interior paint, cabinets"),
    ("can I pour the slab this weekend", "Good days for it: Saturday"),
    ("can I pour the slab the day after tomorrow", "Not Thursday"),
])
def test_can_i_by_the_days_he_names(monkeypatch, words, start):
    monkeypatch.setattr(bs, "_forecast", lambda context: (WEEK, "°F"))
    assert bs.say_can(SimpleNamespace(), words, TODAY).startswith(start), words


def test_the_days_his_words_name():
    assert bs.days_meant("today or tomorrow", TODAY) == {"2026-12-01", "2026-12-02"}
    assert bs.days_meant("this weekend", TODAY) == {"2026-12-05", "2026-12-06"}
    assert bs.days_meant("next tuesday", TODAY) == {"2026-12-08"}
    assert bs.days_meant("tonight", TODAY) == {"2026-12-01"} and bs.days_meant("sometime", TODAY) is None


@pytest.mark.parametrize("words", [
    "can I frame a picture this weekend", "can I pour a drink tonight", "can I paint my nails tomorrow",
    "can I tape the game Sunday", "can I dig into this today", "can I roof the doghouse tomorrow",
    "should I paint the shed", "make the house build missionary work", "what's next on my reading list",
])
def test_words_that_arent_a_build_question_are_left_alone(words):
    assert bs.reply(SimpleNamespace(), words) is None, words


def test_the_words_reach_it(monkeypatch):
    monkeypatch.setattr(bs, "_forecast", lambda context: (WEEK, "°F"))
    ask = lambda words: assistant_turn._own_tool_reply(SimpleNamespace(), words)  # noqa: E731
    for words in ("what's next on the house?", "whats next on the house", "where are we on the house",
                  "what's the next phase of the house"):
        assert ask(words).startswith("From the start"), words
    assert ask("how do I build a house?").startswith("In order: 1. Permits, 811")
    assert ask("how long can the frame sit open?").startswith("An open frame takes rain")
    assert ask("can the osb get wet?").startswith("Sheathing rated Exposure 1")
    assert ask("can the drywall get wet?").startswith("Drywall must never get wet")
    assert ask("how long can the trusses sit out?").startswith("Brace trusses as they go up")
    assert ask("what if it rains on the slab?").startswith("A slab cures moist")
    assert ask("what comes after framing?").startswith("After frame, raise and sheathe the walls")
    can = lambda words: bs.say_can(SimpleNamespace(), words, TODAY)  # noqa: E731
    assert can("is it too cold to pour concrete").startswith("Not today: below 40 F")
    assert can("when can I pour the footings").startswith("Good days for it")
    assert can("can I put up siding tomorrow").startswith("Yes, tomorrow suits it")
    for words in ("is it too cold to pour concrete?", "when can I pour the footings?", "can I put up siding tomorrow?"):
        assert bs.reply(SimpleNamespace(), words), words
