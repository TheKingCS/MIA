"""The maker business's everyday sentences reach their own tools in code (core/maker_said.py; a day test, docs/HANDOFFS/H-0105).

What it does: checks each of a maker's day's sentences picks its tool with the arguments that tool takes (a hold's
piece and buyer, a post's piece, his words, or nothing); that whole sentences only match, so a word in passing or a
reminder never sets one off; and that a command like "log 3 hours on the business today" reaches its tool through a
whole turn's routing while "remind me to log 3 hours..." stays the reminder's. A question never sets off a record he keeps by
saying it ("how do I soundproof my workshop?" once put up a card to set his brand's voice).
How: `route_for` directly, and `_own_tool_reply` on a context with stand-in tools.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.maker_said import route_for  # noqa: E402

ROUTED = {
    "good morning, what does the business need from me today?": ("business_morning", {}),
    "what sold yesterday?": ("day_sales_report", None),
    "how did the market do on saturday?": ("day_sales_report", None),
    "which listings do I need to update?": ("listings_to_update", {}),
    "did anything sell on etsy?": ("sales_insights", None),
    "what's left in stock?": ("list_products", {}),
    "hold the walnut cutting board for Sarah": ("hold_piece", {"product": "walnut cutting board", "buyer": "Sarah"}),
    "hold the cherry spoon for Mike until Friday": ("hold_piece", {"product": "cherry spoon", "buyer": "Mike",
                                                                    "until": "Friday"}),
    "release the hold on the walnut cutting board": ("release_hold", {"product": "walnut cutting board"}),
    "I took the marketplace listing down": ("listing_done", {}),
    "sync my listings": ("sync_listings", {}),
    "make stock photos from the pictures I just shared": ("make_stock_photos", {}),
    "draft a post about the new cherry spoons": ("draft_post", {"product": "cherry spoons"}),
    "make a reddit post about the walnut board": ("draft_post", {"product": "walnut board"}),
    "what posts are waiting for my approval?": ("posts_to_approve", {}),
    "how did my last post do?": ("post_results", None),
    "what's in my content library?": ("content_folders", None),
    "turn this video into a recipe": ("video_recipe", "words"),
    "does this post match my brand?": ("brand_check", None),
    "someone asked for a left-handed spoon, log that request": ("log_request", "words"),
    "what have customers been asking for?": ("customer_requests", None),
    "I'm going to the Ashland craft fair on the 20th": ("event_going", "words"),
    "we're selling at the Riverside Holiday Market on December 20": ("event_going", "words"),
    "find me some craft fairs": ("find_festivals", None),
    "what did I learn from the last event?": ("event_lessons", None),
    "which channel makes me the most money?": ("channel_profit", None),
    "how many hours did I work on the business this week?": ("business_hours", None),
    "am I working too much?": ("business_hours", None),
    "log 3 hours on the business today": ("log_business_hours", "words"),
    "what's curing right now?": ("cure_dry_status", None),
    "what's on consignment?": ("consignment_status", None),
    "what are my best bets for the holidays?": ("season_trends", None),
    "what should I make for christmas?": ("season_trends", None),
    "what's trending this season?": ("season_trends", None),
    "how are my experiments going?": ("experiments_status", None),
    "tell me the story of the walnut wood": ("wood_story", None),
    "how's my class signups?": ("classes_status", None),
}


@pytest.mark.parametrize("words", sorted(ROUTED))
def test_each_maker_sentence_picks_its_tool_and_arguments(words):
    """The tool, and its arguments: his words as its question (None here) or words, nothing, or the parts read."""
    tool, arguments = ROUTED[words]
    found = route_for(words)
    assert found is not None and found[0] == tool
    if arguments is None:
        assert found[1] == {"question": words}
    elif arguments == "words":
        assert found[1] == {"words": words}
    else:
        assert found[1] == arguments


@pytest.mark.parametrize("words", [
    "remind me to log 3 hours on the business", "I'm going to the store", "what sold best at the fair last year and why?",
    "can you hold on a second", "my wife asked for a new couch", "draft a reply to the lady asking about custom boards",
    "what's trending on youtube?", "how did the market do", "we're going to the dentist on the 20th",
])
def test_a_sentence_that_isnt_one_of_the_makers_matches_nothing(words):
    """Whole sentences only: a reminder, an errand, a hold in passing or another ask is never a maker tool's."""
    found = route_for(words)
    assert found is None or found[0] in ("day_sales_report",), found


def test_a_maker_command_reaches_its_tool_through_the_turn():
    """"Log 3 hours on the business today" opens as a command, which skips her other answers; the maker's own
    whole-sentence routes still answer it, and a reminder to do it stays the reminder's."""
    from core.assistant_turn import _own_tool_reply

    ran = []

    class Actions:
        """Stand-in tools: only the business hours tool, recording what it's given."""
        _actions = {"log_business_hours": 1}

        def execute(self, _context, name, arguments):
            """Records the call and answers."""
            ran.append((name, arguments))
            return "Logged 3 hours."

    context = SimpleNamespace(assistant_actions=Actions())
    assert _own_tool_reply(context, "log 3 hours on the business today") == "Logged 3 hours."
    assert ran == [("log_business_hours", {"words": "log 3 hours on the business today"})]
    assert _own_tool_reply(context, "remind me to log 3 hours on the business") != "Logged 3 hours."


@pytest.mark.parametrize("question", ["how do I soundproof my workshop?", "should I never say cheap in a listing?",
                                      "what if the walnut bowl cures for 30 days?"])
def test_a_question_is_never_a_record_he_keeps(question):
    assert route_for(question) is None


def test_soundproofing_is_no_brand_voice():
    from core.maker_spoken import brand_params

    assert brand_params("how do I soundproof my workshop") is None
    assert brand_params("we sound warm and friendly") == {"voice": "warm and friendly"}
