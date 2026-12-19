"""A two-hundredth mixed day (2026-12-19): errands and the truck.

What it is: sweep 200 found "I spent $42 at the feed store" going to the model (only a capitalized store's name was
read), "$30 at the hardware store on hinges" kept as Other, "what errands do I have today" the model's, and "how many
miles until the next oil change" saying "never done" right after "I changed the oil in the truck".
What it does: checks the spending reply reads a kind of store in plain words and its category, the errands route,
and a mileage task done without a reading saying when it was done. How: `_spent_reply` on a recording context,
`_OWN_TOOLS`' patterns, and `list_maintenance_tasks` on a small maintenance store made here.
"""

from types import SimpleNamespace

from core import assistant_turn as turn


def _recorder(**stores):
    """A context whose tools only record what they'd run."""
    ran = []
    context = SimpleNamespace(assistant_actions=SimpleNamespace(execute=lambda c, n, a: ran.append((n, a)) or "ok"),
                              **stores)
    return ran, context


def test_spending_at_a_kind_of_store_is_kept_with_its_category():
    ran, context = _recorder()
    for words, category in (("I spent $42 at the feed store", "Animals & Feed"),
                            ("I spent $30 at the hardware store on hinges", "Building Materials"),
                            ("I spent $15 on deck screws", "Building Materials")):
        assert turn._spent_reply(context, words) == "ok", words
        assert ran[-1][0] == "add_expense" and ran[-1][1]["category"] == category, words
    assert turn._spent_reply(context, "I paid $20 at the door") is None


def test_errands_today_reach_today_s_list():
    first = next((n for n, p, _w in turn._OWN_TOOLS if p.search("what errands do I have today")), None)
    assert first == "get_today"


def test_a_mileage_task_done_without_a_reading_says_when():
    from core.assistant_tools import AssistantTools

    task = SimpleNamespace(task_id="t", asset_id="a", title="Oil Change", trigger_type="meter", is_meter_task=True,
                           meter_unit="miles", meter_interval=5000.0, last_completed_meter_value=None,
                           last_completed="2026-12-19", interval_days=None)
    truck = SimpleNamespace(asset_id="a", name="Truck", category="vehicle")
    maintenance = SimpleNamespace(all_tasks=lambda: [task], get_asset=lambda aid: truck,
                                  readings_for_task=lambda tid: [])
    said = AssistantTools._action_list_maintenance_tasks(SimpleNamespace(maintenance=maintenance), {"query": "oil"})
    assert "last done Dec 19, 2026" in said and "never done" not in said
