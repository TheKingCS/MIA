"""The exercise sweep: everyday questions about working out answered in code.

What it is: the tests for the exercise sweep (2026-12-13), in which 32 of 40 everyday questions about exercise went
to the model, and "how much water should I drink when exercising?" got the general daily amount.
What it does: checks each of those questions now has a route to body_rule and the answer recorded (body_sums'
`EXERCISE`, and older rows for push-ups and days a week), that the daily water and the CDC's guidance keep their own
questions, and that the answers that could meet pain say when to stop.
How: `_own_tool_for` picks the tool and `body_sums.body_rule` is called with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import body_sums
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how many push ups should I be able to do?': "There's no magic number: start ",
    'how do I do a proper push up?': 'A push-up: hands a little wider',
    'how do I do a squat correctly?': 'A squat: feet shoulder-width, t',
    'how do I do a plank?': 'A plank: forearms on the floor,',
    'how long should I hold a plank?': 'How long to hold a plank: 20 to',
    'how do I avoid shin splints?': 'Shin splints: build up running ',
    'should I stretch before or after a workout?': 'Stretching before or after: bef',
    'how many days a week should I work out?': "The CDC's guidance for adults: ",
    'how many reps should I do to build muscle?': 'Reps to build muscle: 6 to 12 r',
    "should I work out when I'm sore?": 'Working out when sore: yes, for',
    'how do I warm up before lifting?': 'Warming up before lifting: 5 mi',
    'how do I do a deadlift safely?': 'A deadlift: bar over the middle',
    'how do I strengthen my lower back?': 'Strengthening the lower back: b',
    'how do I build grip strength?': 'Grip strength: dead hangs from ',
    'what is a good beginner workout?': "A beginner's week: 3 full-body ",
    "how do I do a pull up if I can't do one?": 'Working up to a pull-up: dead h',
    'how do I increase my endurance?': 'Building endurance: most of you',
    'what should I eat after a workout?': 'After a workout: within a coupl',
    'how much water should I drink when exercising?': 'Water while exercising: drink t',
    'how do I stay motivated to exercise?': 'Staying motivated: make it smal',
    'how do I build abs?': 'Building abs: train them 2 or 3',
    'what is HIIT?': 'HIIT (high-intensity interval t',
    'how do I do burpees?': 'A burpee: from standing, squat ',
    'how do I do lunges correctly?': 'A lunge: step forward far enoug',
    'how do I foam roll?': 'Foam rolling: roll slowly over ',
    'how do I prevent knee pain when squatting?': 'Knee pain when squatting: knees',
    'how long does it take to build muscle?': 'How long muscle takes: a beginn',
    'how do I breathe while running?': 'Breathing while running: throug',
    'how do I get rid of a side stitch?': 'A side stitch: slow down or wal',
    'what is a rest day?': 'A rest day: a day off hard trai',
    'how do I improve flexibility?': 'Improving flexibility: stretch ',
    'how do I do a bodyweight workout at home?': 'A bodyweight workout at home: a',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_exercise_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("body_rule", True)
    assert body_sums.body_rule(question).startswith(ROUTED[question])


@pytest.mark.parametrize("question, start", [
    ("how much water should I drink a day?", "About 3.7 liters"),
    ("how much water do I need?", "About 3.7 liters"),
    ("how much should I exercise?", "The CDC's guidance"),
    ("how often should I work out?", "The CDC's guidance"),
])
def test_the_older_water_and_guidance_rows_keep_their_questions(question, start):
    """Narrowing the daily water and CDC rows for exercise left them their own questions."""
    assert body_sums.body_rule(question).startswith(start)


@pytest.mark.parametrize("question, stop", [
    ("how do I prevent knee pain when squatting?", "Sharp pain, swelling, locking"),
    ("should I work out when I'm sore?", "Sharp pain, swelling"),
    ("how do I strengthen my lower back?", "numbness, weakness in a leg"),
    ("how do I avoid shin splints?", "stress fracture"),
    ("how much water should I drink when exercising?", "Dizziness, confusion"),
])
def test_answers_that_could_meet_an_injury_say_when_to_stop(question, stop):
    """Pain, numbness or heat illness each send the person to rest or a doctor, never to push through."""
    assert stop in body_sums.body_rule(question)
