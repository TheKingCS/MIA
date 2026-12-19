"""Mixed day sweep two hundred and thirty two (2026-12-19): eggs counted in words, and what he planted or fixed.

What it is: checks of `assistant_turn._egg_count_words` and `did_it.what_did` on throwaway data.
What it does: checks "a dozen", "half a dozen", "two dozen", "a dozen and a half" and "eight" eggs reach the egg log
pattern ("I collected a dozen eggs this morning" was kept as a plain note), that bought eggs aren't counted as laid,
and that "what did I plant this year?" and "what did I fix this week?" list what he said he did, newest first.
How: `live_model_check._build_context()`; activities kept through `did_it.reply`, as a turn keeps them.
"""
from tests import live_model_check
from core import assistant_turn, did_it


def test_egg_counts_in_words_reach_the_egg_log():
    """Each wording is read as its number and matches `_EGGS_LAID`; "I bought a dozen eggs" doesn't."""
    for said, n in (("I collected a dozen eggs this morning", "12"), ("we gathered half a dozen eggs", "6"),
                    ("the hens laid eight eggs today", "8"), ("I got two dozen eggs from the coop", "24"),
                    ("I collected a dozen and a half eggs", "18")):
        found = assistant_turn._EGGS_LAID.match(assistant_turn._egg_count_words(said))
        assert found and n in [g for g in found.groups() if g], said
    assert not assistant_turn._EGGS_LAID.match(assistant_turn._egg_count_words("I bought a dozen eggs"))


class _Conversation:
    """A plain, not-private conversation for did_it.reply."""
    private = False
    personal = False
    messages: list = []


def test_what_did_i_plant_lists_what_he_said_he_planted():
    """Two plantings said are listed, newest first; a fix is the "fix" question's."""
    ctx = live_model_check._build_context()
    for said in ("I planted quillberries today", "I planted quillbeans", "I fixed the quillgate latch"):
        did_it.reply(ctx, _Conversation(), said)
    planted = did_it.what_did(ctx, "what did I plant this year?")
    assert planted.startswith("You told me you planted:") and "quillbeans" in planted and "quillberries" in planted
    assert planted.index("quillbeans") < planted.index("quillberries")
    assert "quillgate latch" in did_it.what_did(ctx, "what did I fix this week")
    assert "quillgate" not in planted


def test_money_verbs_and_other_questions_arent_this_one():
    """"what did I make this month" and "what did I buy" stay with the money routes."""
    assert not did_it.WHAT_ASK.match("what did I make this month")
    assert not did_it.WHAT_ASK.match("what did I buy this month")
    assert did_it.WHAT_ASK.match("what have I planted so far this year")
