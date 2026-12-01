"""
tests.test_homestead_asks
===========================

A second live sweep's questions, answered in code (2026-12-01): what to build next is structures, never courses
(core/self_reliance.build_next); getting started off-grid with no money is the cheapest-first order with his own next
steps (getting_started); what's using the most power is his loads by kWh a day, a typical homestead's said as typical
(core/power_picture.say_biggest); and planning his week reaches the week. Then a review's fixes (hijacking routes,
a repair priced as a build, a couple as one person, the crop moved, food sold counted twice), the plain phrasings it
found missing, and his battery: its hours on the essentials, its size and charge said plainly and kept.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, power_picture, self_reliance


def _area(aid, name, structures):
    """An area's worked-out state with its structures."""
    return {"id": aid, "name": name, "icon": "", "structures": structures}


def test_what_to_build_next_is_a_structure_one_under_way_first(monkeypatch):
    states = [_area("grow", "Grow food", [{"name": "the raised beds", "verb": "Build", "state": ""}]),
              _area("build", "Build", [{"name": "a shed", "verb": "Build", "state": "building"}])]
    monkeypatch.setattr(self_reliance, "areas", lambda c: states)
    monkeypatch.setattr(self_reliance, "next_steps", lambda c, t, many=3, states=None: [{"area": "grow", "title": "x"}])
    got = self_reliance.build_next(E())
    assert [s["name"] for s in got] == ["a shed", "the raised beds"]  # the one under way first
    said = self_reliance.say_build_next(E())
    assert said.startswith("To build next: 1. Build a shed for Build (finish it, it's under way)")


def test_getting_started_is_cheapest_first_with_his_own_steps(monkeypatch):
    monkeypatch.setattr(self_reliance, "next_steps", lambda c, t, many=3, states=None: [{"title": "Start Gardening"}])
    said = self_reliance.getting_started(E())
    assert said.startswith("Start where it costs least and pays back first. 1. Skills, free")
    assert "5. Power last" in said and said.endswith("Your own next steps: Start Gardening.")


def test_the_biggest_loads_come_most_first_and_typical_ones_say_so(monkeypatch):
    monkeypatch.setattr(power_picture, "loads", lambda c: ([
        {"name": "well pump", "watts": 1000.0, "hours": 1.0, "kwh_day": 1.0},
        {"name": "freezer", "watts": 150.0, "hours": 24.0, "kwh_day": 3.6}], False))
    said = power_picture.say_biggest(E())
    assert said.startswith("The most power a day: freezer 3.6 kWh a day") and "typical homestead's figures" in said


def test_his_words_reach_each_in_code():
    routes = {}
    for name, pattern, _words in assistant_turn._OWN_TOOLS:
        routes.setdefault(name, pattern)
    first = next(name for name, pattern, _w in assistant_turn._OWN_TOOLS
                 if pattern.search("what should I build next for the homestead?"))
    assert first == "build_next"  # never homestead_next's courses
    assert routes["homestead_start"].search("how do I start an off grid homestead with no money?")
    assert routes["biggest_loads"].search("what's using the most power?")
    assert routes["get_week"].search("help me plan my week")


def test_the_reviews_hijacks_stay_with_the_model():
    """The review (2026-12-01): everyday words that a route took whole."""
    def first(words):
        return next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search(words)), None)

    for words in ("how much should I plant tomatoes deep", "how much should I grow my business",
                  "is the farm worth it if I lose my job", "what can I bring to the stand-up meeting"):
        assert first(words) is None, words
    assert first("how much should I plant to feed my family?") == "food_plan"
    assert first("how big a garden for a family of four?") == "food_plan"
    assert first("is the homestead paying for itself?") == "homestead_paying"
    assert first("what is my most profitable product?") == "earnings_per_hour"


def test_a_cost_that_isnt_building_it_new_is_never_priced_as_a_build():
    from core.assistant_plan_actions import cost_reply

    for words in ("how much would it cost to repair a 10x12 deck", "what would it cost to paint the shed",
                  "how much would it cost to run electricity to the 10x12 shed", "how much would a chicken coop cost to feed",
                  "how much does a 10x12 shed kit cost"):
        assert cost_reply(E(), words) is None, words


def test_a_couple_is_two_people():
    from core.food_plan import people_in

    assert people_in("how big a garden for me and my wife") == 2
    assert people_in("for my husband and I") == 2
    assert people_in("just me") == 1


def test_the_crop_being_moved_is_the_one_before_where():
    from core.crop_rotation import crop_rule

    assert crop_rule("can I plant garlic where tomatoes were").startswith("Yes")
    assert crop_rule("can I plant broccoli where the beans were").endswith("That's the usual order, too.")
    assert crop_rule("can I plant beans where they were last year").startswith("Better not: beans are in the legumes")
    assert "corn rootworm" in crop_rule("can I plant sweet corn where it was last year")


def test_why_after_a_brainstorm_the_model_answered_is_the_models():
    convo = E(messages=[E(role="user", content="I have an idea for a birthday party"), E(role="user", content="why?")])
    assert assistant_turn._why_reply(E(assistant_actions=None), convo, "why?") is None


def test_food_he_sold_counts_once_and_feed_in_both_books_once(monkeypatch):
    from datetime import date

    from core import production

    day = date(2026, 12, 1)
    ledger = E(all_revenue=lambda: [E(amount=30.0, description="6 dozen eggs", notes="", date="2026-11-20",
                                      product_id="")],
               all_expenses=lambda: [E(amount=25.0, category="Supplies", description="layer feed", date="2026-11-03")])
    flock = E(entries=[E(kind="feed", cost=25.0, date="2026-11-03")])
    got = production.money(E(ledger=ledger, flock=flock), day, 1)
    assert got == {"sold": 30.0, "food_sold": 30.0, "feed": 25.0, "workshop_spent": 0.0}


def test_the_plain_phrasings_the_review_found_missing_reach_code():
    """The review (2026-12-01): obvious ways to ask that went to the model."""
    def first(words):
        return next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search(words)), None)

    assert first("what should I plant this month?") == "what_to_plant"
    assert first("how much solar power do I need for my cabin") == "size_solar"
    assert first("should I rotate my crops?") == "crop_rotation"
    assert first("what did my chickens produce this month?") == "homestead_production"
    assert first("how much money does the homestead make?") == "homestead_paying"


def test_the_batterys_hours_go_by_its_charge_and_the_sun(monkeypatch):
    """How long the battery bank lasts: its size at its newest charge, on the essentials, stretched by the sun."""
    from core import person_settings

    monkeypatch.setattr(person_settings, "get", lambda c, key, default=None: 10 if key == "power.battery_kwh" else default)
    monkeypatch.setattr(power_picture, "loads", lambda c: ([{"name": "freezer", "watts": 250.0, "hours": 24.0,
                                                            "kwh_day": 6.0}], True))
    monkeypatch.setattr(power_picture, "battery_charge", lambda c: (60.0, "2026-12-01T18:00:00"))
    monkeypatch.setattr(power_picture, "solar_kwh_day", lambda c, t: 3.0)
    said = power_picture.say_battery_hours(E())
    assert said.startswith("At 60% (2026-12-01 18:00), your 10 kWh battery carries your essentials (6 kWh a day) "
                           "about 24 hours with no sun.")
    assert "stretches to about 2.0 days" in said


def test_with_no_battery_size_she_asks_for_it(monkeypatch):
    from core import person_settings

    monkeypatch.setattr(person_settings, "get", lambda c, key, default=None: default)
    assert power_picture.say_battery_hours(E()).startswith("I don't know your battery's size yet")


def test_how_long_the_batteries_last_reaches_code_never_the_outage_list():
    first = next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search("how long will my batteries last?")), None)
    assert first == "battery_hours"


def test_his_batterys_size_and_charge_said_plainly_are_kept():
    """"My battery is 10 kWh" goes to set_preparedness, "the battery bank is at 60%" to its charge reading."""
    ran = []

    class Actions:
        _actions = {"set_preparedness": 1, "log_energy_reading": 1}

        def execute(self, context, name, args):
            ran.append((name, args))
            return "Logged."

    bank = E(name="House bank", source_type="Battery Bank")
    context = E(assistant_actions=Actions(), actions=object(), energy=E(all_energy_sources=lambda: [bank]))
    import core.power_picture as pp

    original = pp.say_battery_hours
    pp.say_battery_hours = lambda c, today=None: "Hours."
    try:
        assert assistant_turn._load_watts_reply(context, "my battery is 10 kWh") == "Kept: your battery holds 10 kWh. Hours."
        assert assistant_turn._load_watts_reply(context, "the battery bank is at 60%") == "Logged. Hours."
    finally:
        pp.say_battery_hours = original
    assert ran == [("set_preparedness", {"battery_kwh": 10.0}),
                   ("log_energy_reading", {"source": "House bank", "value": "60%", "unit": "%", "meter": "Charge"})]


def test_the_charge_is_read_from_the_battery_banks_percent_meter():
    rows = {"Charge": [E(value=40.0, unit="%", timestamp="2026-12-01T08:00:00"),
                       E(value=55.0, unit="%", timestamp="2026-12-01T12:00:00")],
            "Volts": [E(value=52.1, unit="V", timestamp="2026-12-01T13:00:00")]}
    energy = E(all_energy_sources=lambda: [E(source_id="b", source_type="Battery Bank")],
               energy_source_meter_names=lambda sid: list(rows), energy_source_readings=lambda sid, m: rows[m])
    assert power_picture.battery_charge(E(energy=energy)) == (55.0, "2026-12-01T12:00:00")
