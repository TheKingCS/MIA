"""
tests.test_fifty_seventh_sweep
================================

A winter house sweep (2026-12-02): whether to drip the faucets tonight from his forecast's low, keeping the pipes
and the well from freezing, when pipes freeze, how long propane lasts and banking a wood stove
(core/winter_house), each in code where the model had answered.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, weather, winter_house


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_drip_tonight_reads_the_forecast(monkeypatch):
    """Below 20 F (either unit) yes; freezing but above it, not needed; above freezing no; no forecast, his town
    asked for."""
    for card, start in (({"low": 15, "unit": "°F", "tomorrow": {"low": 18}}, "Yes: tonight's low is about 15°F"),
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
