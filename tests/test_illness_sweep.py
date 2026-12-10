"""
tests.test_illness_sweep
==========================

A sweep of everyday illness questions (2026-12-10): a cold, a headache, a fever, the flu's contagious days, a stomach
bug, dehydration, a sore throat and strep, hiccups, acetaminophen's limit and taking it with ibuprofen, a cough at
night, heartburn, a migraine, clogged ears, allergies and a hangover had gone to the model. Each now reaches
core/body_sums.RULES, with when it's a doctor's and medicines only as their labels say. Two real dangers had gone
quiet at the emergency floor and now reach it: a worst-ever headache and too much of a medicine.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, body_sums, first_aid_floor  # noqa: E402

ROWS = (
    ("what's good for a cold", "For a cold"),
    ("how do I get rid of a headache", "A headache"),
    ("what temperature is a fever", "A fever is 100.4 F"),
    ("how long is the flu contagious", "Contagious:"),
    ("what should I eat when I have a stomach bug", "A stomach bug"),
    ("how do I know if I'm dehydrated", "Signs of dehydration"),
    ("what helps a sore throat", "A sore throat"),
    ("how do I stop hiccups", "Hiccups:"),
    ("how much tylenol can I take", "Acetaminophen (Tylenol), adults"),
    ("can I take ibuprofen and tylenol together", "Ibuprofen and acetaminophen together"),
    ("how do I get rid of a cough at night", "A cough at night"),
    ("what helps with heartburn", "Heartburn:"),
    ("how do I know if it's strep throat", "A sore throat"),
    ("what helps a migraine", "A migraine"),
    ("how long does a cold last", "A cold lasts"),
    ("when should I go to the doctor for a fever", "A fever and the doctor"),
    ("how do I unclog my ears", "Clogged ears"),
    ("what helps with seasonal allergies", "Seasonal allergies"),
    ("how do I get over a hangover", "A hangover"),
)


@pytest.mark.parametrize("said,opening", ROWS)
def test_each_illness_question_reaches_its_own_row(said, opening):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == "body_rule", (said, found)
    assert body_sums.body_rule(said).startswith(opening), said


def test_the_medicine_rows_follow_the_label_and_name_their_danger():
    tylenol = body_sums.body_rule("how much tylenol can I take")
    assert "follow the package" in tylenol and "poison control" in tylenol and "4,000 mg" in tylenol
    assert "pharmacist" in body_sums.body_rule("can I take ibuprofen and tylenol together")


def test_the_heartburn_row_never_calls_chest_pain_heartburn_and_names_no_countrys_number():
    answer = body_sums.body_rule("what helps with heartburn")
    assert "your emergency" in answer and "911" not in answer


@pytest.mark.parametrize("said", ("what helps cold hands", "what is good for cold sores"))
def test_cold_hands_and_cold_sores_are_never_a_cold(said):
    assert not (body_sums.body_rule(said) or "").startswith("For a cold"), said


@pytest.mark.parametrize("said,kind", (("I have the worst headache of my life", "stroke"),
                                       ("worst headache ive ever had", "stroke"), ("sudden severe headache", "stroke"),
                                       ("I took too much tylenol", "poison"),
                                       ("she took too much of her insulin", "poison")))
def test_the_dangerous_ones_reach_the_floor(said, kind):
    assert kind in first_aid_floor.kinds(said), said


@pytest.mark.parametrize("said", ("how much tylenol is too much", "how do I get rid of a headache", "I ate too much pie"))
def test_asking_about_them_is_not_an_emergency(said):
    assert first_aid_floor.kinds(said) == [], said
