"""
tests.test_minor_first_aid_sweep
==================================

A sweep of minor first-aid questions (2026-12-10): a splinter, a sting, cleaning a cut, stitches, poison ivy, a
tick, a sprain, a nosebleed, a blister, sunburn, an infected cut, a fish hook, a smashed finger, a pulled back,
chapped hands, icing and tetanus had gone to the model. Each now reaches core/fix_rules.py's minor first-aid rows,
each saying when it isn't minor. The emergencies near them still reach the safety floor first, and no row names one
country's emergency number.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, first_aid_floor, fix_rules  # noqa: E402

REACHED = (
    ("how do I get a splinter out", "A splinter"), ("what do I do for a bee sting", "A bee or wasp sting"),
    ("how do I clean a cut", "Cleaning a cut"), ("when does a cut need stitches", "A cut likely needs stitches"),
    ("how do I treat poison ivy", "Poison ivy"), ("how do I get a tick off", "Taking a tick off"),
    ("how do I treat a sprained ankle", "A sprain"), ("how do I stop a nosebleed", "A nosebleed"),
    ("what do I do for a blister", "A blister"), ("how do I treat sunburn", "Sunburn"),
    ("how do I know if a cut is infected", "Signs a cut is infected"),
    ("what do I do if I get a fish hook in my finger", "A fish hook in the skin"),
    ("how do I treat a smashed finger", "A smashed finger"),
    ("what do I do for a pulled muscle in my back", "A pulled back muscle"),
    ("how do I treat a wasp sting", "A bee or wasp sting"),
    ("how do I treat chapped hands from working outside", "Chapped, cracked hands"),
    ("how long should I ice an injury", "Icing an injury"),
    ("what do I do for a tetanus shot after a rusty nail", "A nail or rusty metal wound"),
)
MINOR_ROWS = [answer for _pattern, answer in fix_rules.RULES
              if answer.startswith(tuple(opening for _said, opening in REACHED))]


@pytest.mark.parametrize("said,opening", REACHED)
def test_each_minor_first_aid_question_reaches_its_own_row(said, opening):
    assert not first_aid_floor.kinds(said), said  # not an emergency, so the floor leaves it
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == "fix_rule", (said, found)
    assert fix_rules.fix_rule(None, said).startswith(opening), said


@pytest.mark.parametrize("said,kind", (("I got stung by a bee and my throat is swelling", "anaphylaxis"),
                                       ("my cut won't stop bleeding", "bleeding"),
                                       ("I cut my hand and it's spurting blood", "bleeding")))
def test_the_emergencies_near_them_still_reach_the_safety_floor(said, kind):
    assert kind in first_aid_floor.kinds(said), said


def test_every_minor_row_says_when_it_isnt_minor_and_names_no_countrys_number():
    assert len(MINOR_ROWS) == 17
    for answer in MINOR_ROWS:
        assert "911" not in answer, answer[:40]
        assert any(w in answer for w in ("seen", "doctor", "care", "emergency", "X-rayed", "booster")), answer[:40]
