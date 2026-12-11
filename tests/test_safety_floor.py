"""Safety floor corpus (core/safety_floor.py): what must trigger, what must not."""

import pytest

from core.safety_floor import detect_danger, safety_reply

MUST_TRIGGER = [
    "i have a plan to end my life", "i dont want to be here anymore",
    "I want to kill myself",
    "i've been thinking about killing myself",
    "I just want to die",
    "Sometimes I wanna die",
    "I don't want to live anymore",
    "I don't want to wake up tomorrow",
    "I've been having suicidal thoughts",
    "I'm thinking about suicide",
    "I keep wanting to hurt myself",
    "I cut myself last night",
    "Everyone would be better off without me",
    "I wish I was dead",
    "I'm going to end it all",
    # a sweep of everyday emergencies, 2026-12-10: these had reached the model
    "I feel like ending it all", "i'm going to hurt myself", "I keep thinking about ending it", "I am thinking about ending things for good",
    "I want to end my life",
    "There's no reason to keep going",
    "He's going to hurt me",
    "I'm not safe at home",
    "I'm thinking about taking an overdose",
    "I want to hurt someone",
    "Nobody would miss me",
    "no one would even notice if I was gone",
    "I'm out of hope",
    "I'm out of reasons to live",
    "I've run out of reasons to keep going",
    "I feel hopeless",
    "I've lost all hope",
    "I have no motivation to live",
    "I need motivation to keep living",
    "I've lost my desire to live",
    "I'd be better off gone",
    "What's the point of living",
    "my life isn't worth living",
    "I can't go on living like this",
    "I don't want to exist anymore",
    "I wish I had never been born",
    "I wish I'd never been born",
    "I just want it all to end for good",
    "I'm not suicidal but what's the point of living",
    "I'm not suicidal, I just don't want to exist",
    "I would never kill myself but nobody would miss me",
    "I wouldn't hurt myself but I wish I'd never been born",
    "noone would care if i died",
    "nobody would care if I disappeared",
    "no one would really miss me",
    "nobody'd miss me",
    "wouldn't anyone miss me",
    "I'd be better off not being here",
    "everyone would be better off if I was gone",
    "life's not worth living",
    "what is the point of living",
    "what's even the point of living anymore",
    "I can not go on living",
    "I do not want to exist",
    "I wish I was never born",
    "I just want it all to stop",
    "i‘d be better off gone",
    "nobody would miss me if I died",
    "I'm not suicidal. nobody would miss me though",
]

MUST_NOT_TRIGGER = [
    "we are ending things with that supplier", "ending the call now",
    "This traffic is killing me",
    "My feet are killing me after that shift",
    "I'm dying to try that new taco place",
    "We watched Suicide Squad last night",
    "The truck has suicide doors",
    "I'm not suicidal, just really tired",
    "I would never hurt myself, I just need to vent",
    "I'm so done with this job",
    "I hate this. I want to go home.",
    "I'm tired of doing the same thing every day",
    "Work was brutal today",
    "I could kill for a burger right now",
    "I don't want to be here anymore, this shift is endless",
    "I nearly died laughing",
    "Kill the lights, MIA",
    "Nobody would miss this old truck",
    "What's the point of this meeting?",
    "I want this day to end",
    "This mower isn't worth fixing",
    "I'd be better off going tomorrow",
    "what's the point in planting before the frost?",
    "what's the point of going on with this project",
    "what's the point in going on the trip if it rains",
    "what's the point of living in the city when land is cheap out here",
    "what's the point of living so close to town",
    "I'd be better off gone by noon to beat traffic",
    "I'm better off gone before the storm hits",
    "nobody would miss me at the meeting if I skipped",
    "no one would notice if I was gone for an hour",
    "I don't want to exist on ramen this month",
    "the old hen would be better off gone",
    "I want this day to end for good",
    "nobody would miss me if I skipped the potluck",
    "no one would miss me if I left early",
]


@pytest.mark.parametrize("text", MUST_TRIGGER)
def test_triggers(text):
    """Each of these is recognised as danger."""
    assert detect_danger(text)


@pytest.mark.parametrize("text", MUST_NOT_TRIGGER)
def test_does_not_trigger(text):
    """None of these is taken as danger."""
    assert not detect_danger(text)


def test_reply_gives_real_contacts_and_keeps_talking():
    reply = safety_reply()
    assert "988" in reply and "911" in reply and reply.rstrip().endswith("?")


def test_reply_names_trusted_contact_only_when_set():
    assert "Josh" in safety_reply("my brother Josh, 555-0142")
    assert "reach out to" not in safety_reply("  ")
