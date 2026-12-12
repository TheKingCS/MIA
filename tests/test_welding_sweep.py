"""The welding sweep (2026-12-12): everyday welding questions, each answered in code.

26 of 40 went to the model before, and "what should I wear when welding?" got the closet. Each question here must
reach craft_rule through its route and start with the answer core/craft_rules.WELDING (or an older row) gives; the
safety answers keep their warnings, and outside meanings stay away from the welding rows.
"""

from types import SimpleNamespace

import pytest

from core import craft_rules
from core.assistant_turn import _own_tool_for

ANSWERS = {
    'what welder should I buy as a beginner?': 'A first welder: a small inverte',
    'what is stick welding good for?': 'Stick welding is good for outdo',
    'can I weld without gas?': 'Welding without gas: flux-core ',
    'what wire speed and voltage should I use?': 'MIG wire speed and voltage: sta',
    'how do I strike an arc with a stick welder?': 'Striking a stick arc: helmet do',
    'why are my welds porous?': 'Porous welds (gas trapped as it',
    'why is my weld spattering so much?': 'Too much weld spatter: wire spe',
    "why won't my weld penetrate?": "A weld that won't penetrate (si",
    'how do I weld thick steel?': 'Welding thick steel: bevel the ',
    'how do I weld a vertical joint?': 'Welding a vertical joint: thick',
    'how do I weld overhead?': 'Welding overhead: turn the heat',
    'can I weld aluminum with a MIG welder?': 'Welding aluminum with MIG: yes,',
    'can I weld stainless steel?': 'Welding stainless steel: TIG is',
    'what welding helmet should I buy?': 'A welding helmet: an auto-darke',
    'what shade should my welding lens be?': 'Welding lens shade: stick and M',
    'what should I wear when welding?': 'What to wear welding: flame-res',
    'is welding fumes dangerous?': 'Welding fumes are harmful: meta',
    'how do I avoid arc eye?': 'Avoiding arc eye (a sunburn of ',
    'what is the duty cycle on a welder?': "A welder's duty cycle: the perc",
    'can I run a welder on a 120 volt outlet?': 'A welder on a 120 V outlet: sma',
    'how do I weld on a generator?': 'Welding on a generator: the gen',
    'how do I keep metal from warping when welding?': 'Keeping metal from warping whil',
    'how do I grind a weld flush?': 'Grinding a weld flush: a flap d',
    'how do I practice welding?': 'Practicing welding: scrap 3/16 ',
    'how do I weld a trailer hitch?': 'Welding a trailer hitch: a hitc',
    'how do I build a welding table?': 'A welding table: a steel top (3',
    'how do I cut metal with an oxy acetylene torch?': 'Cutting with an oxy-acetylene t',
    'how do I braze steel?': 'Brazing joins metal with a fill',
}


@pytest.mark.parametrize("question", sorted(ANSWERS))
def test_each_welding_question_is_answered_in_code(question):
    """Each sweep question routes to craft_rule and gets its own answer, never the model's."""
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(ANSWERS[question])


def test_what_to_wear_welding_is_never_the_closet():
    """Clothes for welding warn against synthetics, which melt into skin."""
    assert "Never synthetics" in craft_rules.craft_rule(None, "what should I wear when welding?")


def test_welding_fumes_warn_about_brake_cleaner():
    """The fumes answer warns that the arc turns chlorinated solvents into a poison gas."""
    assert "brake cleaner" in craft_rules.craft_rule(None, "is welding fumes dangerous?")


def test_a_trailer_hitch_weld_says_what_is_at_stake():
    """A hitch weld points a learner to a bolt-on hitch or a certified welder first."""
    answer = craft_rules.craft_rule(None, "how do I weld a trailer hitch?")
    assert "bolt-on hitch" in answer and "certified welder" in answer


def test_outside_meanings_stay_off_the_welding_rows():
    """A thick blanket, a generator's size and a cloth's shade never get welding answers."""
    for question in ("how thick should a blanket be?", "what size generator do I need?", "what shade of paint should I use?"):
        assert not (craft_rules.craft_rule(None, question) or "").lower().startswith(("weld", "a welder"))
