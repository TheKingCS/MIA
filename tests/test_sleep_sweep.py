"""The sleep sweep: everyday questions about sleep answered in code.

What it is: the tests for the sleep sweep (2026-12-13), in which 35 of 40 everyday questions about sleep went to the
model, and "when should I stop drinking coffee before bed?" got how to quit caffeine.
What it does: checks each of those questions now has a route to body_rule and the answer recorded (body_sums'
`SLEEP`, and older rows for waking at night and naps), that quitting caffeine keeps its own answer, and that the
answers which could hide a sleep disorder send the person to a doctor.
How: `_own_tool_for` picks the tool and `body_sums.body_rule` is called with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import body_sums
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how do I stop waking up in the middle of the night?': 'Waking at 3 a.m. is common: sle',
    'is it bad to use my phone before bed?': 'Phones before bed: they keep th',
    'how do I fix my sleep schedule?': 'Fixing a sleep schedule: pick a',
    'is napping good for you?': 'A nap of 10 to 20 minutes, befo',
    'why am I tired after sleeping 8 hours?': 'Tired after 8 hours: the qualit',
    'does caffeine affect sleep?': 'Caffeine and sleep: it lasts lo',
    'when should I stop drinking coffee before bed?': 'Caffeine and sleep: it lasts lo',
    'does alcohol help you sleep?': 'Alcohol and sleep: it makes you',
    'what is the best temperature for sleeping?': 'The best temperature for sleepi',
    'should I sleep with a fan on?': 'Sleeping with a fan on: fine fo',
    'how do I sleep in a hot room without AC?': 'Sleeping in a hot room without ',
    'what is a good bedtime routine?': 'A bedtime routine: the same ste',
    'how do I stop my mind racing at night?': 'A racing mind at night: write d',
    'does melatonin work?': "Melatonin: it shifts the body's",
    'how do I wake up earlier?': 'Waking up earlier: move the ala',
    'how do I stop hitting snooze?': 'Stopping the snooze habit: put ',
    'how do I get better quality sleep?': 'Better sleep (sleep hygiene): t',
    'what is sleep hygiene?': 'Better sleep (sleep hygiene): t',
    'is it bad to sleep in on weekends?': 'Sleeping in on weekends: an hou',
    'how do I deal with jet lag?': 'Jet lag: start shifting a few d',
    'what position is best for sleeping?': 'Sleeping positions: on the side',
    'how often should I replace my pillow?': 'Replacing a pillow: about every',
    'how often should I replace my mattress?': 'Replacing a mattress: about eve',
    'how do I stop grinding my teeth at night?': 'Grinding teeth at night: a dent',
    'how do I sleep with a stuffy nose?': 'Sleeping with a stuffy nose: ra',
    'why do I have trouble sleeping?': 'Trouble sleeping, the usual cau',
    'does exercise help you sleep?': 'Exercise and sleep: yes, regula',
    'what should I eat before bed?': 'Eating before bed: nothing big ',
    'how do I make my bedroom darker?': 'A darker bedroom: blackout curt',
    'is white noise good for sleep?': 'White noise for sleep: it helps',
    'how do I adjust to night shift?': 'Adjusting to night shift: keep ',
    'why do I feel groggy in the morning?': "Grogginess in the morning: it's",
    'how do I stop sleep talking?': 'Sleep talking: common and harml',
    'can I catch up on lost sleep?': 'Catching up on sleep: partly. A',
    "how do I get to sleep when I'm not tired?": "Getting to sleep when you're no",
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_sleep_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("body_rule", True)
    assert body_sums.body_rule(question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ["how do I quit caffeine?", "how do I stop drinking coffee?"])
def test_quitting_caffeine_keeps_its_own_answer(question):
    """Coffee before bed no longer gets how to quit, and quitting still does."""
    assert body_sums.body_rule(question).startswith("Quitting caffeine")


@pytest.mark.parametrize("question", [
    "why am I tired after sleeping 8 hours?", "why do I have trouble sleeping?", "how do I get better quality sleep?",
])
def test_answers_that_could_hide_a_sleep_disorder_name_a_doctor(question):
    """Weeks of bad sleep, or tiredness after a full night, can be apnea or an illness, so each answer says a doctor."""
    assert "doctor" in body_sums.body_rule(question)
