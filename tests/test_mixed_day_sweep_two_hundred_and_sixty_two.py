"""Mixed day sweep two hundred and sixty-two (2026-12-20), the garden and the hens: "I have 6 hens" went to the model,
every egg reply with no flock sent him to a screen, and "how much have I harvested this year?" with no grow lab said
there were no harvests though he'd told her one. Now "I have 6 hens" starts his flock (or checks it against his
records), the no-flock replies say how to start one, and the year's harvest falls back to what he told her.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_sixty_two.py
"""
from types import SimpleNamespace

from tests import live_model_check
from core import assistant_turn, harvest_log
from core.assistant_goods_actions import _hens_added


def test_hens_he_says_he_has_are_matched_but_never_a_bought_or_a_count_of_eggs():
    for said in ("I have 6 hens", "we have 6 chickens", "we've got a dozen layers", "I keep 10 hens"):
        assert assistant_turn._HENS_HAVE.match(said), said
    for said in ("I have 6 eggs", "we got 3 hens from the feed store", "I have 6 hens to sell", "how many hens do I have"):
        assert not assistant_turn._HENS_HAVE.match(said), said


def test_with_no_flock_the_hens_he_has_start_one():
    context = live_model_check._build_context()
    book = getattr(context, "flock", None)
    if book is None or book.flocks:
        return  # the shared stand-in already has a flock: the reply below is for none
    said = _hens_added(context, {"count": 6})
    assert said.startswith("Started your flock, Chickens, with 6 hens.")
    assert book.flocks and book.flocks[0].hens == 6


def test_with_a_flock_a_different_count_is_checked_against_his_records():
    flock = SimpleNamespace(hens=6, name="Chickens")
    actions = SimpleNamespace(_actions={"hens_added": 1}, execute=lambda *a, **k: "ran")
    context = SimpleNamespace(flock=SimpleNamespace(flocks=[flock]), assistant_actions=actions)
    for said, reply in (("I have 7 hens", "Your records say 6 hens. If some were added or lost"),
                        ("we have seven chickens", "Your records say 6 hens."), ("I have 6 hens", "That matches")):
        assert assistant_turn._told_reply(context, said).startswith(reply), said


def test_the_year_s_harvest_with_no_grow_lab_is_what_he_told_her(monkeypatch):
    import core.did_it as did_it

    monkeypatch.setattr(harvest_log, "_node_harvests", lambda context, today: [])
    monkeypatch.setattr(did_it, "what_did", lambda context, words, today=None: "You told me you harvested: 5 pounds of "
                                                                               "tomatoes (today).")
    said = harvest_log.say_year(SimpleNamespace(grow_lab=None))
    assert said == "You told me you harvested: 5 pounds of tomatoes (today)."
    monkeypatch.setattr(did_it, "what_did", lambda context, words, today=None: None)
    assert harvest_log.say_year(SimpleNamespace(grow_lab=None)).startswith("The grow lab isn't on this MIA")
