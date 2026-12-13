"""A pig and cattle sweep (2026-12-11): forty pig and cattle questions through whole turns; twenty-seven had gone to the
model.

What it does: checks each now reaches core/animal_facts.py (`STOCK`'s new first rows, the older answers for milking and
a birth, and how many pigs, which a pig sweep (2026-12-13) gave its own answer in `PIGS_TWO`) with its own answer, never a gestation figure (feeding pigs, scraps, fencing, heat,
sickness, worming, a sow's heat, farrowing, piglets' warmth and crushing, calving signs, bloat, pinkeye, scours, a sick
cow, a shot, water in winter, loading cattle, a beef steer, homestead breeds, moving pigs, pigs in winter), and that
the law on meat scraps and bloat's emergency are said. How: `_own_tool_for` for the route, `say` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ROUTED = {
    "what do I feed pigs?": "Feeding pigs: a",
    "can pigs eat food scraps?": "Pigs and scraps:",
    "what fence keeps pigs in?": "Fencing pigs: electric",
    "how do I keep pigs cool in summer?": "Keeping pigs cool:",
    "how do I tell if a pig is sick?": "Signs a pig",
    "how do I worm pigs?": "Worming pigs: give",
    "how do I tell when a sow is in heat?": "A sow in",
    "how do I know when a sow is about to farrow?": "Signs a sow",
    "how do I keep piglets warm?": "Keeping piglets warm:",
    "why is my sow laying on her piglets?": "A sow lying",
    "how do I know when a cow is about to calve?": "Signs a cow",
    "what is bloat in cattle?": "Bloat: gas trapped",
    "how do I treat pinkeye in cattle?": "Pinkeye in cattle:",
    "how do I treat scours in calves?": "Scours (calf diarrhea):",
    "how do I tell if a cow is sick?": "Signs a cow",
    "how do I give a cow a shot?": "Giving a shot",
    "how do I keep water from freezing for cows?": "Keeping livestock water",
    "how do I load cattle into a trailer?": "Loading cattle: calm",
    "how do I raise a steer for beef?": "Raising a steer",
    "how long to raise a beef steer?": "Raising a steer",
    "what breed of cow is best for a small homestead?": "Cows for a",
    "what breed of pig is best for a homestead?": "Pigs for a",
    "how do I move pigs?": "Moving pigs: they're",
    "do pigs need shelter in winter?": "Pigs in winter:",
    "how many pigs should I raise?": "How many pigs to raise: two",
    "how do I milk a cow by hand?": "Milking a goat",
    "how do I help a cow calving?": "A goat, ewe"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_pig_and_cattle_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    answer = say(SimpleNamespace(), said)
    assert answer.startswith(ROUTED[said])
    assert " carries about " not in answer, said


def test_the_law_and_the_emergency_are_said():
    assert "illegal" in say(SimpleNamespace(), "can pigs eat food scraps?")
    assert "emergency" in say(SimpleNamespace(), "what is bloat in cattle?")
