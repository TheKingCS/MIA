"""
tests.test_fifty_seventh_sweep
================================

A winter house sweep (2026-12-02): whether to drip the faucets tonight from his forecast's low, keeping the pipes
and the well from freezing, when pipes freeze, how long propane lasts and banking a wood stove
(core/winter_house), each in code where the model had answered; and a fresh review's cases: tonight's low from the
hours until morning, Celsius thresholds, a grill's pounds, a tank's percent, shelf life and prices left alone.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, weather, winter_house


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_drip_tonight_reads_the_forecast(monkeypatch):
    """Below 20 F (either unit) yes, tonight's being tomorrow's low and never this morning's; freezing but above it,
    not needed; above freezing no; no forecast, his town asked for."""
    for card, start in (({"low": 15, "unit": "°F", "tomorrow": {"low": 18}}, "Yes: tonight's low is about 18°F"),
                        ({"low": -10, "unit": "°C"}, "Yes: tonight's low is about -10°C"),
                        ({"low": 28, "unit": "°F"}, "Tonight's low is about 28°F: freezing, but above"),
                        ({"low": 40, "unit": "°F"}, "No: tonight's low is about 40°F"),
                        ({}, "I don't have tonight's forecast")):
        monkeypatch.setattr(weather, "card", lambda context, card=card: card)
        assert winter_house.drip_tonight(None).startswith(start), card


def test_propane_s_days_and_a_heater_s_hours():
    """A house's 3 to 6 gallons a day, a tank filled to 80%, a 20 lb tank on a 30,000 BTU heater."""
    assert winter_house.propane_lasts(None, "how long will 100 gallons of propane last?").startswith(
        "100 gallons of propane last a house's furnace about 17 to 33 days")
    assert "about 14 hours at 30,000 BTU" in winter_house.propane_lasts(None, "a 20 lb tank on a 30000 btu heater")


def test_the_winter_house_questions_route():
    """Each to its own tool; thawing a pipe stays the urgent answer."""
    for words, name in (("should I drip my faucets tonight?", "drip_tonight"),
                        ("how do I keep my pipes from freezing?", "keep_pipes"),
                        ("how do I keep my well pump from freezing?", "keep_well"),
                        ("what temperature do pipes freeze?", "freeze_point"),
                        ("how long will 100 gallons of propane last?", "propane_lasts"),
                        ("how do I bank a wood stove overnight?", "bank_stove")):
        assert _route(words) == (name, True), words
    assert (_route("how do I thaw a frozen pipe?") or ("",))[0] not in ("keep_pipes", "drip_tonight")


def test_the_review_s_cases():
    """Tonight from the hours until morning; Celsius thresholds; a grill's pounds never a furnace's; a 1 lb bottle in
    minutes; a tank's percent; shelf life, a price and a percent with no size left alone; a bare fire never a stove's;
    no heat lamp in the well house (the review, 2026-12-02)."""
    from datetime import datetime

    card = {"low": 15, "unit": "°F", "tomorrow": {"low": 30},
            "hours": [{"time": "2026-12-02T%02d:00" % h, "temp": 40 - h} for h in range(24)]
            + [{"time": "2026-12-03T%02d:00" % h, "temp": 31} for h in range(24)]}
    assert winter_house.tonight_low(card, datetime(2026, 12, 2, 19, 0)) == 17
    assert winter_house.tonight_low({"low": True}, datetime(2026, 12, 2, 19, 0)) is None
    assert "gas grill" in winter_house.propane_lasts(None, "how long will 20 lbs of propane last on my grill?")
    assert "52 minutes" in winter_house.propane_lasts(None, "how long would propane go on a 1 lb bottle?")
    assert winter_house.propane_lasts(None, "how long will my 500 gallon propane tank at 40% last?").startswith(
        "200 gallons of propane (40% of a 500 gallon tank)")
    for words in ("how long does propane last?", "how long does propane last in storage?",
                  "how long does a propane tank last before it expires?", "how long will my propane last at 40%?",
                  "how long will propane last at $3 a gallon?", "how do i bank my fire?",
                  "how do i keep the fire going all night?"):
        assert (_route(words) or ("",))[0] not in ("propane_lasts", "bank_stove"), words
    assert "never a heat lamp" in winter_house.keep_well()


def test_celsius_thresholds(monkeypatch):
    """A Celsius forecast gets 13 °C and -7 °C, never 55 F and 20 F."""
    monkeypatch.setattr(weather, "card", lambda context: {"low": -10, "unit": "°C"})
    assert "13 °C" in winter_house.drip_tonight(None)
    monkeypatch.setattr(weather, "card", lambda context: {"low": -3, "unit": "°C"})
    assert "-7 °C" in winter_house.drip_tonight(None)
