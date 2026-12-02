"""
tests.test_eighty_fifth_sweep
===============================

An interconnection sweep (2026-12-02): after she says when to start or plant a crop from his last frost, "remind me
when it's time" puts that crop's next step on his calendar on its day (core/follow_on.planting_reminder through
core/assistant_turn._then_reply and add_calendar_event); with no frost date she asks for it, a window gone by is
said, a step due now is said as now, and a crop she has no dates for stays the model's (garlic, fall's, from his first frost; a tree's pruning, its window from his last). And its fresh
review's cases: his real task titles found again by core/maintenance_said.task_named, more ways of saying it, never
after a planting question she didn't answer, and still the crop's with his frost date said in between. And the
pruning round's review: his frost given after she asked, his own trees' kinds, a Feb 29 window.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, follow_on


def _convo(*turns):
    """A conversation of alternating user and assistant turns, the last his."""
    roles = ["user", "assistant"]
    return E(messages=[E(role=roles[i % 2], content=t) for i, t in enumerate(turns)])


class _Actions:
    """The add_calendar_event tool, recorded."""

    _actions = {"add_calendar_event": 1}

    def __init__(self):
        """Nothing run yet."""
        self.ran = []

    def execute(self, context, name, args):
        """Records the call and says it as the tool would."""
        self.ran.append((name, args))
        return f"On your calendar for {args['date']}: {args['title']}."


def _context(frost="April 20"):
    """A context whose garden keeps this last frost."""
    settings = {"garden.last_frost": frost} if frost else {}
    return E(assistant_actions=_Actions(), config=E(get=lambda key, default="": settings.get(key, default)))


def test_the_words_that_ask_for_it():
    """Each way he says it; a reminder with its own day stays the remind follow-on's."""
    for words in ("remind me when it's time", "remind me then", "let me know when it's time to plant them",
                  "ok, remind me when it's time", "can you tell me when to start them?", "remind me on that day"):
        assert follow_on.kind(words) == "when_time", words
    assert follow_on.kind("remind me to do that Saturday") == "remind"


def test_a_crop_step_goes_on_its_day():
    """Tomatoes from an April 20 frost, asked in January: started indoors on their day, titled by the step."""
    got = follow_on.planting_reminder(_context(), "my tomato seeds", today=date(2027, 1, 5))
    assert got["title"] == "Tomatoes: start indoors" and date.fromisoformat(got["date"]) > date(2027, 1, 5)
    convo = _convo("when should I start my tomato seeds?", "Tomatoes: start indoors ...", "remind me when it's time")
    context = _context()
    out = assistant_turn._then_reply(context, convo, "remind me when it's time")
    name, args = context.assistant_actions.ran[0]
    assert name == "add_calendar_event" and args["title"].startswith("Tomatoes: ") and out.startswith("On your calendar")
    assert date.fromisoformat(args["date"]) > date.today()


def test_no_frost_a_window_gone_now_and_others():
    """No frost date asks for it; a window past or due now is said; a crop she hasn't got, or after anything but a
    planting date, never hers."""
    assert follow_on.planting_reminder(_context(None), "tomatoes").startswith("When's your last spring frost?")
    late = follow_on.planting_reminder(_context("April 20"), "tomatoes", today=date(2026, 6, 15))
    assert late == "The spring window for tomatoes has passed: it was Apr 27."
    again = follow_on.planting_reminder(_context("April 20"), "radishes", today=date(2026, 7, 20))
    assert again.startswith("It's time now: radishes can still be sown")  # as she said, never next spring
    assert follow_on.planting_reminder(_context(), "my unicorn plants") is None
    context = _context()
    assert assistant_turn._then_reply(context, _convo("how big a coop for 6 hens?", "About 24 square feet.",
                                                      "remind me when it's time"), "remind me when it's time") is None
    assert not context.assistant_actions.ran


def test_the_review_of_the_reminder_round(tmp_path):
    """The fresh review's cases (2026-12-02): his real task titles found again ("change the oil" is his Change Oil and
    Filter, "rotate the tires" his Tire Rotation, the furnace filter his Replace HVAC Filter) while brake fluid is never
    his Brake Pads; a curly apostrophe, "to plant" and "thanks" said; "tell me then" never; no reminder after a planting
    question she didn't answer ("start selling tomatoes"); a step two days ahead goes on the calendar."""
    from core import maintenance_said
    from tests.test_eighty_fourth_sweep import _context as upkeep

    for i, (title, words) in enumerate((("Change oil and filter", "when did I last change the oil?"),
                                        ("Engine oil and filter change", "when did I change the oil?"),
                                        ("Tire Rotation", "how often should I rotate my tires?"),
                                        ("Wiper blades", "when did I last replace the wipers?"),
                                        ("Replace HVAC filter", "when did I last change the furnace filter?"))):
        context = upkeep(tmp_path / str(i), "Ford Truck")
        truck = context.maintenance.all_assets()[0]
        context.maintenance.add_task(asset_id=truck.asset_id, title=title, interval_days=90)
        assert maintenance_said.task_named(context, words)[0].title == title, words
    context = upkeep(tmp_path / "pads", "Ford Truck")
    context.maintenance.add_task(asset_id=context.maintenance.all_assets()[0].asset_id, title="Brake Pads",
                                 interval_days=365)
    assert maintenance_said.task_named(context, "how often should I flush the truck's brake fluid?") == (None, None)
    for words in ("remind me when it’s time", "remind me when it's time to plant", "remind me when to plant",
                  "remind me when it's time, thanks", "remind me to do it when it's time"):
        assert follow_on.kind(words) == "when_time", words
    for words in ("tell me then", "ok, tell me then", "tell me when to plant tomatoes"):
        assert follow_on.kind(words) != "when_time", words
    for ask in ("when should I start selling tomatoes?", "when should I start harvesting potatoes?"):
        context = _context()
        assert assistant_turn._then_reply(context, _convo(ask, "...", "remind me when it's time"),
                                          "remind me when it's time") is None, ask
        assert not context.assistant_actions.ran
    soon = follow_on.planting_reminder(_context(), "my tomato seeds", today=date(2026, 2, 28))
    assert soon == {"title": "Tomatoes: start indoors", "date": "2026-03-02"}


def test_his_frost_date_said_in_between():
    """She asked for his frost; he gave it; "remind me when it's time" is still the crop's (the review's gap)."""
    context = _context()
    convo = _convo("when should I start my tomato seeds?", "When's your last spring frost?", "my last frost is April 20",
                   "Kept: April 20.", "remind me when it's time")
    out = assistant_turn._then_reply(context, convo, "remind me when it's time")
    assert out.startswith("On your calendar") and context.assistant_actions.ran[0][1]["title"].startswith("Tomatoes")


def test_garlic_is_falls_from_his_first_frost():
    """Garlic goes on his first fall frost while it's ahead, is "time now" in the four weeks after, next fall's once
    gone by; without his first frost she asks for it (core/follow_on._garlic_reminder)."""
    from types import SimpleNamespace

    settings = {"garden.first_frost": "October 15"}
    context = SimpleNamespace(config=SimpleNamespace(get=lambda key, default="": settings.get(key, default)))
    ahead = follow_on.planting_reminder(context, "garlic", today=date(2026, 8, 1))
    assert ahead == {"title": "Garlic: plant the cloves (until about 4 weeks after your first frost)",
                     "date": "2026-10-15"}
    assert follow_on.planting_reminder(context, "garlic", today=date(2026, 10, 20)).startswith("It's time now: garlic")
    assert follow_on.planting_reminder(context, "garlic", today=date(2026, 12, 2))["date"] == "2027-10-15"
    assert follow_on.planting_reminder(_context(), "garlic").startswith("Tell me your first fall frost")


def test_a_trees_pruning_goes_on_its_window():
    """After "when should I prune my apple trees?", the start of the apples' window (8 to 4 weeks before his last
    frost) goes on the calendar; a peach inside its window is "time now"; a window gone by is worked out again from
    next year's frost; no frost asks for it; raspberries stay the model's (core/follow_on.prune_reminder)."""
    context = _context()
    apple = follow_on.prune_reminder(context, "when should I prune my apple trees?", date(2027, 1, 5))
    assert apple == [{"title": "Prune the apple trees (until about Mar 23)", "date": "2027-02-23"}]
    peach = follow_on.prune_reminder(context, "when do I prune peach trees?", date(2027, 5, 1))
    assert peach == "It's time now: prune the peach trees until about May 4."
    later = follow_on.prune_reminder(context, "when should I prune my apple trees?", date(2027, 5, 1))
    assert later == [{"title": "Prune the apple trees (until about Mar 23)", "date": "2028-02-24"}]  # 2028's frost
    assert follow_on.prune_reminder(_context(None), "when should I prune my apple trees?").startswith("Tell me your last")
    assert follow_on.prune_reminder(context, "when should I prune my raspberries?") is None
    context.assistant_actions._actions = {"add_calendar_event": 1, "prune_when": 1}
    said = assistant_turn._then_reply(context, _convo("when should I prune my apple trees?", "...",
                                                      "remind me when it's time"), "remind me when it's time")
    assert said.startswith("On your calendar") and context.assistant_actions.ran[0][1]["title"].startswith("Prune")


def test_the_review_of_the_pruning_round():
    """The fresh review's cases (2026-12-02): his frost given after she asked for it (a "remind me" between) still
    puts the pruning on; "my fruit trees" is his own trees' kinds, one event each; a window ending on Feb 29, 2028
    rolls without a crash; "remind me when it's time to prune them" is read."""
    from types import SimpleNamespace

    from core import orchard

    context = _context()
    context.assistant_actions._actions = {"add_calendar_event": 1, "prune_when": 1}
    convo = _convo("when should I prune my apple trees?", "...", "remind me when it's time", "Tell me your last frost",
                   "my last frost is April 20", "Kept.", "remind me when it's time")
    said = assistant_turn._then_reply(context, convo, "remind me when it's time")
    assert said.startswith("On your calendar") and context.assistant_actions.ran[0][1]["title"].startswith(
        "Prune the apple trees")
    mine = _context()
    mine.maintenance = None
    real = orchard.trees
    orchard.trees = lambda ctx: [{"kind": orchard.kind_in("apple")}, {"kind": orchard.kind_in("peach")}]
    try:
        both = follow_on.prune_reminder(mine, "when should I prune my fruit trees?", date(2027, 1, 5))
    finally:
        orchard.trees = real
    assert [e["title"].split(" (")[0] for e in both] == ["Prune the apple trees", "Prune the peach trees"]
    leap = SimpleNamespace(config=SimpleNamespace(get=lambda key, default="": "April 25" if key == "garden.last_frost"
                                                  else default))
    got = follow_on.prune_reminder(leap, "when should I prune my apple trees?", date(2028, 4, 1))
    assert got[0]["date"] == "2029-02-28"
    assert follow_on.kind("remind me when it's time to prune them") == "when_time"
