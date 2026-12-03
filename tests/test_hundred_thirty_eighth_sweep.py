"""
tests.test_hundred_thirty_eighth_sweep
========================================

The generator, through a whole turn (a sweep, 2026-12-03): "how long can I run the freezer on the generator?", "how
long will a tank of gas run my generator?" and "should I run the generator?" went to the model. Now the freezer is
core/homestead_sums.FREEZER_ON_GENERATOR (1 to 2 hours, two or three times a day, never indoors), a tank is the
generator's rule of thumb, and whether to run it comes from his battery bank's charge (core/power_picture
.run_generator: below 20% lithium or 50% lead-acid), the model's with no charge logged. Its review: the battery's
chemistry is set by voice, a person as the subject is a question, an urgent well message stays urgent.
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


def test_the_eighteenth_reviews_cases(monkeypatch):
    """A lead-acid bank starts the generator below 50%; a person as the subject is a question whatever the verb; an
    urgent well message with a plan in it stays urgent (a fresh review of 70c5e907 and f4086172)."""
    from core import did_it, home_trouble, person_settings

    monkeypatch.setattr(person_settings, "get", lambda context, key, default=None: (
        "lead-acid" if key == "power.battery_type" else default))
    monkeypatch.setattr(power_picture, "battery_charge", lambda context: (35.0, "2026-12-03T07:00:00"))
    assert ": yes, run the generator" in power_picture.run_generator(E())
    assert assistant_turn._BATTERY_TYPE.match("my battery is lead acid").group("kind").lower() == "lead acid"
    for said in ("did my wife buy milk", "did the neighbor return the ladder", "did Sarah buy eggs"):
        assert did_it.activities(said) == ([], False), said
    assert did_it.activities("did the barn roof")[0] == ["did the barn roof"]
    for said in ("the well pump died and I have no backup, what if it's dead",
                 "the well pump died, what's my plan if it doesn't come back"):
        assert (home_trouble.reply(said) or "").startswith("First, fill what you can"), said
    assert home_trouble.reply("what's my backup plan if the well pump dies?") is None
