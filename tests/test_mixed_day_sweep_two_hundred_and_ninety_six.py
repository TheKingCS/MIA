"""
tests/test_mixed_day_sweep_two_hundred_and_ninety_six.py — mixed day sweep 296, chickens.

What it is: the fixes from putting everyday chicken sentences through whole turns. What it does: checks that eggs
asked for yesterday reach get_eggs (a bare "how many eggs this week?" stays with the model, as sweeps 21 and 160
decided), that "how much does it cost me per dozen
eggs" does too, that yesterday's span is yesterday alone, that feed bought by the bag with only its price goes to the
flock's feed log, and that goat feed by the bag stays an expense. How: the route list and _egg_span directly, and
_spent_reply with a stand-in context that records the action it runs.
"""

from datetime import date, timedelta
from types import SimpleNamespace

from core import assistant_turn
from core.assistant_goods_actions import _egg_span


def _routes(name):
    """The patterns of one tool in the route list."""
    return [p for n, p, *_ in assistant_turn._OWN_TOOLS if n == name]


def _reaches(name, said):
    """Whether any of a tool's patterns matches the sentence whole."""
    return any(p.search(said) for p in _routes(name))


def test_eggs_asked_for_yesterday_reach_get_eggs():
    for said in ("how many eggs did we get yesterday", "how many eggs did the hens lay yesterday?"):
        assert _reaches("get_eggs", said), said
    assert not _reaches("get_eggs", "how many eggs this week?")


def test_cost_per_dozen_said_with_it_reaches_get_eggs():
    for said in ("how much does it cost me per dozen eggs", "how much does it cost us to produce a dozen"):
        assert _reaches("get_eggs", said), said


def test_egg_questions_with_more_after_them_stay_off_the_route():
    assert not _reaches("get_eggs", "how many eggs did we get today and what should I make with them")


def test_yesterday_is_its_own_egg_span():
    label, first, last = _egg_span("how many eggs did we get yesterday")
    assert label == "yesterday"
    assert first == last == date.today() - timedelta(days=1)


class _Recorder:
    """Stands in for assistant_actions: keeps each action run and its arguments."""

    def __init__(self):
        """Nothing run yet."""
        self.ran = []

    def execute(self, context, name, arguments):
        """Keeps the call and answers with its name."""
        self.ran.append((name, arguments))
        return name


def _context():
    """A context with one flock and a recorder for the actions run."""
    flock = SimpleNamespace(flocks=[SimpleNamespace(name="Quillcluck", flock_id="q1")], entries=[])
    return SimpleNamespace(flock=flock, assistant_actions=_Recorder(), budget=None)


def test_layer_feed_by_the_bag_goes_to_the_flock_feed_log():
    context = _context()
    assistant_turn._spent_reply(context, "I bought 2 bags of layer feed for 40 dollars")
    assert context.assistant_actions.ran == [("log_feed", {"pounds": None, "cost": 40.0})]


def test_goat_feed_by_the_bag_stays_an_expense():
    context = _context()
    assistant_turn._spent_reply(context, "I bought 2 bags of goat feed for 30 dollars")
    assert [n for n, _ in context.assistant_actions.ran] != ["log_feed"]
