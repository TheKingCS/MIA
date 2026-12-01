"""
tests.test_offgrid_cost
=========================

"What would it cost to go fully off grid?" in code (core/offgrid_cost.py; a sweep, 2026-12-01: it went to the model):
the route takes the cost questions and leaves the next step and a load's running cost to theirs; the power is sized
from his words' kWh, else his essentials said as only those; a part he has is left out of the total. Placeholder
figures only.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, offgrid_cost


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_the_off_grid_cost_questions_reach_it_and_the_next_step_does_not():
    for words in ("what would it cost to go fully off grid?", "how much does it cost to go off grid?",
                  "how much would it cost to get off the grid?", "what will going off grid cost me?",
                  "what's the cost of going off grid?",
                  "what would it cost to go off grid if we use 900 kWh a month?"):
        assert _route(words) == "offgrid_cost", words
    assert _route("what would it cost to go off grid if we have a wood stove?") == "offgrid_cost"
    assert _route("what's my next step to go off grid?") == "offgrid_next"
    for words in ("what would it take to go off grid?", "what does it take to live off grid?"):
        assert _route(words) != "offgrid_cost", words
    assert _route("how much does it cost to run my freezer?") != "offgrid_cost"


def _context(monkeypatch, rows=(("freezer", 150.0, 8.0),), mine=False):
    """A context with no meter, and essentials of `rows` (name, watts, hours)."""
    monkeypatch.setattr("core.solar_size.house_kwh_day", lambda context, today=None: None)
    monkeypatch.setattr("core.power_picture.loads", lambda context: (
        [{"name": n, "watts": w, "hours": h, "kwh_day": round(w * h / 1000, 2)} for n, w, h in rows], mine))
    return E(config=None)


def test_his_words_kwh_size_the_whole_house_and_a_part_he_has_is_left_out(monkeypatch):
    context = _context(monkeypatch)
    said = offgrid_cost.say(context, "what would it cost to go off grid, we use 900 kWh a month and already have a well")
    assert "from the 900 kWh a month you said" in said and "about 9.9 kW of panels" in said
    assert "Water: you have a well" in said and "drilled well" not in said
    assert "shallow well" not in said and "All in: about $" in said
    assert "essentials only" not in said


def test_with_no_figures_it_sizes_the_essentials_and_says_so(monkeypatch):
    context = _context(monkeypatch)
    said = offgrid_cost.say(context, "what would it cost to go fully off grid?")
    assert "typical homestead essentials (1.2 kWh a day: freezer)" in said
    assert "a drilled well at a typical 150 to 300 ft" in said and "wood stove" in said
    assert "(doing it yourself, a shallow well)" in said
    assert said.endswith("tell me your bill's kWh a month and it's the whole house.")


def test_with_no_loads_it_asks_for_the_house_s_use(monkeypatch):
    context = _context(monkeypatch, rows=())
    said = offgrid_cost.say(context, "what would it cost to go off grid?")
    assert "tell me what the house uses" in said


def test_a_part_is_his_only_when_he_says_he_has_it():
    assert offgrid_cost.has("we already have a well and a wood stove") == {"well", "heat"}
    assert offgrid_cost.has("I have solar panels as well") == {"solar"}
    for words in ("what would it cost to go off grid, I don't have a well", "we have no generator",
                  "do I have to have a well", "we haven't got a generator"):
        assert offgrid_cost.has(words) == set(), words
    # the review: "would" with no comma, and one "no" said of the other thing
    assert offgrid_cost.has("what would it cost to go off grid we already have a well") == {"well"}
    assert offgrid_cost.has("what would it cost to go off grid, we have a well and no generator") == {"well"}
    assert offgrid_cost.has("we have a wood stove that I would like to replace") == {"heat"}


def test_his_kwh_said_in_short_forms_and_his_sun_hours_are_read(monkeypatch):
    context = _context(monkeypatch)
    assert offgrid_cost.daily_use(context, "if we use 1,216 kWh/month")[0] == 40.0
    assert offgrid_cost.daily_use(context, "we use 30 kWh daily")[0] == 30.0
    said = offgrid_cost.say(context, "what would it cost to go off grid, we use 30 kWh a day and get 5 hours of sun")
    assert "at 5 peak sun hours" in said


def test_with_solar_already_it_never_says_it_sized_the_essentials(monkeypatch):
    said = offgrid_cost.say(_context(monkeypatch), "what would it cost to go off grid if we already have solar")
    assert "you have solar already" in said and "essentials only" not in said


def test_estimates_are_rounded_to_the_hundred():
    assert offgrid_cost._money(17717) == "$17,700"
    assert offgrid_cost._money(550) == "$550"
