"""The hundred-and-twentieth mixed day sweep: sleep said as it is.

What it is: the tests for a hundred-and-twentieth mixed sweep (2026-12-16), in which 23 of 30 sleep and energy
sentences said as statements ("I keep waking up at 3am", "I'm sleepy while driving", "the rooster wakes me up too
early") went to the model, and "I'm exhausted after lunch" got the "do you want me to just listen" menu.
What it does: checks that each has a route and its answer (core/body_sums.py's SLEEP_FIRST and SLEEP_TWO rows, the
rest SLEEP's own answers word for word), that the afternoon slump isn't taken for strain (core/support_choice.py),
that "I only slept 4 hours" stays the sleep log's, and that nearby sentences (a dog that snores, hot soup, a bad
dream about the market) aren't routed to it.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import body_sums, support_choice  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    "I can't fall asleep": 'Sleeping better: the same bedt',
    'I keep waking up at 3am': 'Waking at 3 a.m. is common: sl',
    "I'm exhausted after lunch": 'The afternoon slump is normal ',
    'I snore really loud': 'Snoring, the usual fixes: slee',
    'I slept badly last night': 'After one bad night: get up at',
    "I can't stay asleep": 'Sleeping better: the same bedt',
    'I wake up tired every morning': 'Tired after 8 hours: the quali',
    'I drink too much coffee': 'Cutting back on caffeine: go s',
    'I have no energy in the afternoon': 'The afternoon slump is normal ',
    'my legs are restless at night': 'Restless legs: walking, stretc',
    'I nap too long': 'A nap of 10 to 20 minutes, bef',
    "I can't get up in the morning": 'Getting up in the morning: eno',
    'I stay up too late on my phone': 'Phones before bed: they keep t',
    'I have nightmares': 'Nightmares now and then are co',
    "I work nights and can't sleep during the day": 'Adjusting to night shift: keep',
    'my mind races at night': 'A racing mind at night: write ',
    "I'm sleepy while driving": 'Sleepy while driving: pull ove',
    'the rooster wakes me up too early': 'A rooster crows at first light',
    'I grind my teeth at night': 'Grinding teeth at night: a den',
    'I wake up with a headache': 'Waking with a headache: the us',
    'my bedroom is too hot to sleep': 'Sleeping in a hot room without',
    'I keep hitting snooze': 'Stopping the snooze habit: put',
    'I feel groggy after a nap': 'A nap of 10 to 20 minutes, bef',
    'I want to wake up earlier': 'Waking up earlier: move the al',
    "I'm tired all the time": 'Always tired: start with the b',
    'I fall asleep on the couch': 'Falling asleep on the couch us',
    'I wake up to pee every night': 'Waking to pee: drink most of y',
    'my partner snores': 'When a partner snores: earplug',
    "I can't sleep after working late in the shop": 'Sleeping better: the same bedt',
}

# everyday sentences near the new route, none of them his sleep
NEARBY = [
    "my dog snores",
    "the soup is too hot",
    "I had a bad dream about the market",
    "I'm tired of the rain",
    "the rooster is crowing",
    "I only slept 4 hours",
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_sleep_sentence_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("body_rule", True)
    assert body_sums.body_rule(said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_sleep_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("body_rule", True)


def test_the_afternoon_slump_is_never_taken_for_strain_but_exhaustion_still_is():
    assert not support_choice.sounds_heavy("I'm exhausted after lunch")
    assert support_choice.sounds_heavy("I'm exhausted")
    assert support_choice.sounds_heavy("rough day")


def test_sleepy_driving_says_to_pull_over_now():
    assert "pull over somewhere safe now" in body_sums.body_rule("I'm sleepy while driving")


def test_a_partner_snoring_gets_the_partner_answer_not_his_own():
    assert body_sums.body_rule("my partner snores").startswith("When a partner snores")


def test_no_hundred_and_twentieth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in body_sums.body_rule(said)
