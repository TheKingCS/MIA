"""
tests.test_hundred_thirty_eighth_sweep
========================================

The generator, through a whole turn (a sweep, 2026-12-03): "how long can I run the freezer on the generator?", "how
long will a tank of gas run my generator?" and "should I run the generator?" went to the model. Now the freezer is
core/homestead_sums.FREEZER_ON_GENERATOR (1 to 2 hours, two or three times a day, never indoors), a tank is the
generator's rule of thumb, and whether to run it comes from his battery bank's charge (core/power_picture
.run_generator: below 20% lithium or 50% lead-acid), the model's with no charge logged.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, homestead_sums, power_picture


def test_the_freezer_and_a_tank():
    """The freezer's hours a day; a tank reaches the generator's route."""
    for said in ("how long can I run the freezer on the generator?",
                 "how often should I run the generator to keep the food cold?"):
        assert homestead_sums.generator_runtime(None, said) == homestead_sums.FREEZER_ON_GENERATOR, said
        assert "generator_runtime" in [n for n, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)], said
    assert "generator_runtime" in [n for n, rx, *rest in assistant_turn._OWN_TOOLS
                                   if rx.search("how long will a tank of gas run my generator?")]


def test_whether_to_run_it(monkeypatch):
    """Below the bank's floor yes, above it no, with no charge the model's."""
    from core import person_settings

    monkeypatch.setattr(person_settings, "get", lambda context, key, default=None: default)
    monkeypatch.setattr(power_picture, "battery_charge", lambda context: (15.0, "2026-12-03T07:00:00"))
    assert power_picture.run_generator(E()).startswith("Your battery bank was at 15% (2026-12-03 07:00): yes")
    monkeypatch.setattr(power_picture, "battery_charge", lambda context: (60.0, "2026-12-03T07:00:00"))
    assert ": no need yet; start it below about 20%" in power_picture.run_generator(E())
    monkeypatch.setattr(power_picture, "battery_charge", lambda context: None)
    assert power_picture.run_generator(E()) is None
    assert assistant_turn._RUN_GENERATOR.match("should I run the generator?")
