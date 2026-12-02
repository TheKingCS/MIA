"""
tests.test_eighty_fourth_sweep
================================

An interconnection sweep (2026-12-02): after she says how often a thing needs upkeep ("Brake fluid: flushed every 2
to 3 years"), "add that to my maintenance schedule for the truck" puts it on his maintenance as a task repeating by
days (core/follow_on.schedule_args through core/assistant_turn._then_reply and the add_maintenance_task tool); an
interval by miles or hours is left to the Maintenance screen, a task he already has is never made twice, and with no
thing named she asks which of his things it's for. And its fresh review's cases: the retry she suggests, his
follow-up's thing over the question's, a day or time never a repeating task, an interval by use, a task he has by
other words. And one shared word never names his task (core/maintenance_said.task_named).
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, follow_on, maintenance_said
from core.maintenance_manager import MaintenanceManager


def _convo(*turns):
    """A conversation of alternating user and assistant turns, the last his."""
    roles = ["user", "assistant"]
    return E(messages=[E(role=roles[i % 2], content=t) for i, t in enumerate(turns)])


class _Actions:
    """The add_maintenance_task tool, run on the real store."""

    _actions = {"add_maintenance_task": 1, "maintenance_how_often": 1}

    def __init__(self):
        """Nothing run yet."""
        self.ran = []

    def execute(self, context, name, args):
        """Records the call and adds the task as the tool would."""
        self.ran.append((name, args))
        asset = next(a for a in context.maintenance.all_assets() if a.name == args["asset_name"])
        task = context.maintenance.add_task(asset_id=asset.asset_id, title=args["title"],
                                            interval_days=args["interval_days"])
        return f"Added '{task.title}' for {asset.name}, repeating every {args['interval_days']} days."


def _context(tmp_path, *names):
    """A context with his maintenance store holding these things."""
    context = E(assistant_actions=_Actions())
    context.maintenance = MaintenanceManager(context, data_dir=tmp_path)
    for name in names:
        context.maintenance.add_asset(name)
    return context


def test_the_words_that_ask_for_it():
    """Each way he says it is the schedule follow-on; a list's materials stay the list's."""
    for words in ("add that to my maintenance schedule", "add that to my maintenance schedule for the truck",
                  "put it on my maintenance list", "track that", "can you add that for my tractor?",
                  "ok, schedule that"):
        assert follow_on.kind(words) == "schedule", words
    assert follow_on.kind("add those materials to my list") != "schedule"


def test_an_interval_in_years_goes_on_the_thing_he_named(tmp_path):
    """Brake fluid every 2 to 3 years on his truck, every 730 days, titled by the job; asked again, never twice; the
    same job on his other machine its own."""
    context = _context(tmp_path, "Ford Truck", "Tractor")
    ask = "how often should I change my brake fluid?"
    said = maintenance_said.typical(ask)
    assert said.startswith("Brake fluid")
    follow = "add that to my maintenance schedule for the truck"
    out = assistant_turn._then_reply(context, _convo(ask, said, follow), follow)
    assert out == "Added 'Flush brake fluid' for Ford Truck, repeating every 730 days."
    assert context.assistant_actions.ran[0][1] == {"asset_name": "Ford Truck", "title": "Flush brake fluid",
                                                   "interval_days": 730}
    again = assistant_turn._then_reply(context, _convo(ask, said, follow), follow)
    assert again == "That's already on your maintenance: Flush brake fluid on the Ford Truck."
    assert len(context.assistant_actions.ran) == 1
    twice = follow_on.schedule_args(context, "", said, "add that for the tractor")
    assert twice["asset_name"] == "Tractor"
    tractor = context.maintenance.all_assets()[1]
    context.maintenance.add_task(asset_id=tractor.asset_id, title="Brake fluid", interval_days=730)
    assert follow_on.schedule_args(context, "", said, "add that for the tractor") == (
        "That's already on your maintenance: Brake fluid on the Tractor.")


def test_miles_no_thing_named_and_other_answers(tmp_path):
    """A belt by miles is the Maintenance screen's (said with miles, hours or use); no thing named asks which; after
    anything but an upkeep interval it's never hers."""
    context = _context(tmp_path, "Ford Truck", "Tractor")
    ask = "how often should I replace my serpentine belt?"
    said = maintenance_said.typical(ask)
    out = assistant_turn._then_reply(context, _convo(ask, said, "add that for my truck"), "add that for my truck")
    assert out.startswith("That one goes by miles, engine hours or use")
    ask = "how often should I change my furnace filter?"
    said = maintenance_said.typical(ask)
    out = assistant_turn._then_reply(context, _convo(ask, said, "track that"), "track that")
    assert out.startswith("Which of your things is it for? You have Ford Truck, Tractor.")
    assert assistant_turn._then_reply(context, _convo("how big a chicken coop for 6 hens?", "About 24 square feet.",
                                                      "add that to my schedule"), "add that to my schedule") is None
    assert not context.assistant_actions.ran


def test_the_intervals_read_from_an_answer():
    """Once a year, twice a year, every month and every 1 to 3 months, each in days (the first said), the job's verb
    in the title."""
    context = E(maintenance=None)
    answers = (("A chimney: swept once a year.", 365, "Sweep chimney"), ("A gutter: cleaned twice a year.", 182,
                                                                        "Clean gutter"),
               ("A furnace filter: every 1 to 3 months.", 30, "Furnace filter"),
               ("Bees: checked every week.", 7, "Check bees"))
    for answer, days, title in answers:
        got = follow_on.schedule_args(context, "", answer, "add that")
        assert isinstance(got, str) and got.startswith("Add the thing it's for in the Garage first"), answer
    book = E(all_assets=lambda: [E(name="House", asset_id="h")], all_tasks=lambda: [])
    for answer, days, title in answers:
        got = follow_on.schedule_args(E(maintenance=book), "", answer, "add that for the house")
        assert got == {"asset_name": "House", "title": title, "interval_days": days}, answer
    assert follow_on.schedule_args(E(maintenance=book), "", "Check it when it looks low.", "add that") is None


def test_the_review_of_the_schedule_round(tmp_path):
    """The fresh review's cases (2026-12-02): the retry she suggests works; his follow-up's thing beats the question's;
    a task on another thing is never "already there"; a day, a time or anything else said that way is never a
    repeating task; "every day it cuts" goes by use; a task he has by other words isn't made twice; a thing he
    hasn't got is said so, never the question's put in its place."""
    context = _context(tmp_path, "Ford Truck", "Tractor")
    ask = "how often should I change my brake fluid?"
    said = maintenance_said.typical(ask)
    which = assistant_turn._then_reply(context, _convo(ask, said, "add that"), "add that")
    assert which.startswith("Which of your things")
    again = "add that for the Ford Truck"
    assert assistant_turn._then_reply(context, _convo(ask, said, "add that", which, again), again).startswith(
        "Added 'Flush brake fluid' for Ford Truck")
    car = _context(tmp_path / "car", "Car", "Truck")
    ask = "how often should I flush my car's brake fluid?"
    out = assistant_turn._then_reply(car, _convo(ask, said, "add that for the truck too"), "add that for the truck too")
    assert out.startswith("Added 'Flush brake fluid' for Truck,")
    house = _context(tmp_path / "house", "Ford Truck", "House")
    truck = house.maintenance.all_assets()[0]
    house.maintenance.add_task(asset_id=truck.asset_id, title="Air filter", interval_days=365)
    ask = "how often should I change my furnace filter?"
    out = assistant_turn._then_reply(house, _convo(ask, maintenance_said.how_often(house, ask), "add that for the house"),
                                     "add that for the house")
    assert out == "Added 'Furnace filter' for House, repeating every 30 days."
    out = assistant_turn._then_reply(house, _convo(ask, "...", "add that for the barn"), "add that for the barn")
    assert out.startswith("I don't see barn among your things")
    for words in ("put it on my list", "add it for me", "set it up", "schedule it for tomorrow", "set that for 6am",
                  "put that on my calendar for friday", "put it on hold", "set it on fire", "put it on the shelf",
                  "schedule it for Saturday"):
        assert follow_on.kind(words) != "schedule", words
    for words in ("sure add it", "yes, add that", "add that to the truck", "add that to my truck's maintenance",
                  "add that for the A/C unit"):
        assert follow_on.kind(words) == "schedule", words
    saw = maintenance_said.typical("how often should I service my chainsaw?")
    assert follow_on.schedule_args(E(maintenance=None), "", saw, "add that").startswith("That one goes by miles, engine")
    heater = _context(tmp_path / "heater", "House")
    heater.maintenance.add_task(asset_id=heater.maintenance.all_assets()[0].asset_id, title="Flush water heater",
                                interval_days=365)
    said = maintenance_said.typical("how often should I flush my water heater?")
    assert follow_on.schedule_args(heater, "", said, "add that for the house") == (
        "That's already on your maintenance: Flush water heater on the House.")


def test_one_shared_word_is_never_his_task(tmp_path):
    """His Brake Pads never answer for brake fluid, nor his truck's Air Filter for a furnace filter; his Brake Pads
    still answer for brake pads (core/maintenance_said.task_named, the review)."""
    context = _context(tmp_path, "Ford Truck")
    truck = context.maintenance.all_assets()[0]
    context.maintenance.add_task(asset_id=truck.asset_id, title="Brake Pads", interval_days=365)
    context.maintenance.add_task(asset_id=truck.asset_id, title="Air Filter", interval_days=365)
    assert maintenance_said.task_named(context, "how often should I flush the truck's brake fluid?") == (None, None)
    assert maintenance_said.task_named(context, "how often should I change my furnace filter?") == (None, None)
    assert maintenance_said.task_named(context, "when did I last do the brake pads on the truck?")[0].title == \
        "Brake Pads"
