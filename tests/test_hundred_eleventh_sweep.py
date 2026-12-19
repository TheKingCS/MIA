"""
tests.test_hundred_eleventh_sweep
===================================

What he tells MIA as he goes, probed through a whole turn (tools/turn_probe, 2026-12-03): "the solar made 12 kWh
today", "it rained an inch last night", "the rain gauge says half an inch" and "we canned 7 quarts
of tomatoes" went to the model, though a tool keeps each, and "got 9 eggs this morning" was kept as a generic note.
Now core/assistant_turn._told_reply reads each into its tool (log_energy_reading, log_rain, put_up_jars, log_eggs),
and the rain is said "1 inch", never "1 inches".
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn


class _Actions:
    """A stand-in registry that has every tool: keeps each call."""

    def __init__(self):
        """No calls yet."""
        self.calls = []
        self._actions = {n: 1 for n in ("log_energy_reading", "log_rain", "put_up_jars", "log_eggs")}

    def execute(self, context, name, arguments):
        """Keeps the call."""
        self.calls.append((name, arguments))
        return "kept"


def _told(words):
    """The tool call his words make through _told_reply (a generator in his energy log), or None."""
    actions = _Actions()
    generator = E(name="Generator", source_type="Generator")  # one in the energy log (round 112: else the meter's)
    said = assistant_turn._told_reply(E(assistant_actions=actions, energy=E(all_energy_sources=lambda: [generator])),
                                      words)
    return actions.calls[-1] if said == "kept" else None


def test_readings_rain_jars_and_eggs_are_kept():
    """Each into its own tool, with what he said."""
    assert _told("the solar made 12 kWh today") == ("log_energy_reading", {"source": "solar", "value": "12",
                                                                           "unit": "kWh"})
    assert _told("propane is at 40%") == ("log_energy_reading", {"source": "propane", "value": "40", "unit": "%"})
    assert _told("the generator is at 300 hours") == ("log_energy_reading", {"source": "generator", "value": "300",
                                                                             "unit": "hours"})
    assert _told("it rained an inch last night") == ("log_rain", {"amount": "an inch", "when": "today"})
    assert _told("the rain gauge says half an inch") == ("log_rain", {"amount": "half an inch", "when": "today"})
    assert _told("we got 0.6 inches of rain yesterday") == ("log_rain", {"amount": "0.6 inches", "when": "yesterday"})
    assert _told("we canned 7 quarts of tomatoes") == ("put_up_jars", {"food": "tomatoes", "jars": 7, "size": "quarts"})
    assert _told("I put up 12 pints of green beans") == ("put_up_jars", {"food": "green beans", "jars": 12,
                                                                         "size": "pints"})
    assert _told("got 9 eggs this morning") == ("log_eggs", {"count": 9})
    assert _told("I got 12 eggs") is None  # bought or collected? the model asks (the eighth sweep)


def test_what_isnt_a_log():
    """Eggs bought, a bank's charge (its own path's), dead batteries, dirty panels and a question are never these."""
    for words in ("I got 12 eggs at the store", "battery bank at 60%", "the batteries are dead", "my solar panels are dirty",
                  "how much solar did I make today?", "is it going to rain an inch tonight?"):
        assert _told(words) is None, words


def test_rain_said_in_inches_right():
    """"1 inch", never "1 inches"; the week's only rain said as its first (sweep 222)."""
    from core import assistant_today_actions, weather_watch

    class Logger:
        """A stand-in data logger."""

        def __init__(self):
            """No readings."""
            self.rows = []

        def readings_for(self, series):
            """None before."""
            return []

        def add_reading(self, series, value, **kwargs):
            """Keeps it."""
            self.rows.append(value)

    context = E(data_logger=Logger())
    real = weather_watch.rain_this_week
    weather_watch.rain_this_week = lambda c: 1.0
    try:
        said = assistant_today_actions._action_log_rain(context, {"amount": "an inch"})
    finally:
        weather_watch.rain_this_week = real
    assert said == "Logged 1 inch of rain, the first this week."  # the week's only rain (sweep 222's wording)


def test_what_the_review_found():
    """A reading needs its unit; tenths read as tenths; rain needs rain said; a day or a person after the food is the
    model's; a reading goes to the meter its unit fits, asked when none or two do."""
    for words in ("the propane tank is at 80", "solar is at 400", "the panels are at 400", "the generator 50",
                  "the generator is at 50%", "we got 3 inches", "we got 12 mm",
                  "we canned 7 quarts of tomatoes last weekend", "we canned 7 quarts of tomatoes yesterday",
                  "I put up 3 quarts of beans for the neighbor"):
        assert _told(words) is None, words
    assert _told("we got 2 tenths of an inch of rain") == ("log_rain", {"amount": "2 tenths of an inch", "when": "today"})
    from core import weather_watch

    assert weather_watch.rain_inches("2 tenths of an inch") == 0.2
    assert weather_watch.rain_inches("a tenth of an inch") == 0.1


def test_a_reading_goes_to_the_meter_its_unit_fits():
    """kWh to the daily kWh meter, never the last-named watts; gallons to the fuel meter; none fitting, asked."""
    from core import assistant_energy_actions

    kept = []

    class Store:
        """A stand-in energy store: one source with two meters."""

        def __init__(self, kind, meters):
            """The source and its meters."""
            self.kind, self.meters = kind, meters

        def all_energy_sources(self):
            """The one source."""
            return [E(name=f"The {self.kind}", source_type=self.kind, source_id="s1")]

        def energy_source_meter_names(self, source_id):
            """Its meters."""
            return self.meters

    class Actions:
        """Stand-in actions: propose keeps the reading, approve runs it."""

        def propose(self, context, kind, params, proposed_by=""):
            """Keeps it."""
            kept.append(params)
            return E(proposal_id="p1")

        def approve(self, context, proposal_id):
            """Done."""
            return E(status="executed", result="Logged.")

    def log(kind, meters, source, value, unit):
        """The tool's answer for one reading."""
        context = E(energy=Store(kind, meters), actions=Actions())
        return assistant_energy_actions._action_log_energy_reading(context, {"source": source, "value": value,
                                                                             "unit": unit})

    assert log("Solar", ["Daily kWh", "Watts"], "solar", "12", "kWh").startswith("Logged.")
    assert kept[-1]["meter"] == "Daily kWh"
    log("Generator", ["Fuel", "Hours"], "generator", "300", "hours")
    assert kept[-1]["meter"] == "Hours"
    log("Propane", ["Gallons", "Pressure"], "propane", "40", "gal")
    assert kept[-1]["meter"] == "Gallons"
    assert log("Solar", ["Amps", "Watts"], "solar", "12", "kWh") == "Which meter on The Solar: Amps, Watts?"
