"""The maker extras' assistant tools (core/assistant_maker_extras.py): his words reach the right tool, the read tools
answer from their modules, and a plain record change (a request, hours, his target, a sign-up) runs as the screen's
action, undoable."""

from core.assistant_actions import AssistantActionRegistry
from core.assistant_maker_extras import register_maker_extras_tools
from tests.maker_world import maker  # noqa: F401  (the fixture)


def _registry():
    """A registry with only the maker extras' tools."""
    registry = AssistantActionRegistry()
    register_maker_extras_tools(registry)
    return registry


def test_his_words_reach_the_maker_extras_tools(maker):  # noqa: F811
    registry = _registry()
    for said, tool in (("is the osage stave dry yet?", "cure_dry_status"),
                       ("what have people asked for?", "customer_requests"),
                       ("which channel makes me the most after fees?", "channel_profit"),
                       ("is the winter faire worth applying at $150 and 80 miles?", "channel_profit"),
                       ("where will we be this month?", "where_we_will_be"),
                       ("what did I learn at the riverside market?", "event_lessons"),
                       ("what's come from the walnut?", "wood_story"),
                       ("how's the mushroom stake experiment going?", "experiments_status"),
                       ("what should I make for the season?", "season_trends"),
                       ("how's the carving class filling?", "classes_status"),
                       ("what do the shops owe me on consignment?", "consignment_status"),
                       ("check this post for instagram: new wands!", "brand_check"),
                       ("how many hours did I put in this week?", "business_hours"),
                       ("someone asked for a dragon staff", "log_request"),
                       ("I spent 3 hours packing orders", "log_business_hours"),
                       ("keep the business to 25 hours a week", "set_business_hours_target"),
                       ("add jo@example.com to my list, she signed up at the booth", "add_signup")):
        assert tool in [a.name for a in registry.matching_actions(said, maker)], said


def test_the_tools_answer_and_change_his_records(maker):  # noqa: F811
    from core import maker_balance, maker_marketing, maker_requests

    tools = {a.name: a for a in _registry().all_actions()} if hasattr(AssistantActionRegistry, "all_actions") else {
        a.name: a for a in _registry()._actions.values()}
    assert "Logged" in tools["log_request"].handler(maker, {"words": "someone asked for a dragon staff"}) or \
        maker_requests.ranked(maker)
    assert [r["thing"] for r in maker_requests.ranked(maker)] == ["dragon staff"]
    tools["log_business_hours"].handler(maker, {"words": "I spent 3 hours packing orders"})
    assert maker_balance.book(maker).items("logs")[0]["hours"] == 3.0
    tools["set_business_hours_target"].handler(maker, {"words": "keep the business to 25 hours a week"})
    assert maker_balance.book(maker).settings["weekly_target"] == 25.0
    assert tools["add_signup"].handler(maker, {"words": "add to my list"}) == "What's their email or phone number?"
    said = tools["add_signup"].handler(maker, {"words": "add jo@example.com to my list", "name": "Jo"})
    assert "waiting for your yes" in said and maker_marketing.emails(maker) == []  # a person's details: his yes first
    assert "Asked for: dragon staff" in tools["customer_requests"].handler(maker, {"question": ""})
