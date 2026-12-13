"""The second mending sweep: a mending basket's everyday questions answered in code.

What it is: the tests for a sewing and mending sweep (2026-12-13), in which 14 of 30 everyday questions about sewing
and mending went to the model.
What it does: checks each question has a route to craft_rule and the answer recorded (craft_rules' `MEND_TWO`,
checked first, and the older sewing and mending rows), and that the older needle-for-denim, leather and machine
answers keep theirs.
How: `_own_tool_for` picks the tool and `craft_rules.craft_rule` is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.craft_rules import craft_rule  # noqa: E402

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how do I sew on a button?': 'Sewing on a button: double thre',
    'how do I fix a hole in my jeans?': 'Patching clothes: trim loose th',
    'how do I hem pants?': 'Hemming pants: put them on with',
    'how do I thread a needle?': 'Threading a needle: cut the thr',
    'how do I darn socks?': 'Darning a sock or sweater: wool',
    'how do I patch a hole in a sweater?': 'Darning a sock or sweater: wool',
    'how do I fix a broken zipper?': 'A zipper: stuck, rub graphite p',
    'how do I replace a zipper?': 'A zipper: stuck, rub graphite p',
    'how do I sew a straight stitch by hand?': 'A straight (running) stitch by ',
    "what's a backstitch?": 'The backstitch: the strongest h',
    'how do I thread a sewing machine?': 'Threading a sewing machine: pre',
    'why does my sewing machine keep jamming?': 'A sewing machine jamming or bun',
    'why is my thread bunching underneath?': 'Thread bunching underneath (a b',
    'what needle should I use for denim?': 'Sewing machine needles by fabri',
    'how do I sew a patch on a jacket?': 'Sewing on a patch: pin or glue-',
    'how do I fix a ripped seam?': 'A ripped seam: turn it inside o',
    'how do I take in a shirt?': 'Taking in a shirt: put it on in',
    'how do I mend a tear in canvas?': 'Mending canvas: cut a canvas pa',
    'how do I repair a tent?': 'Repairing a tent: a small hole ',
    'how do I sew leather by hand?': 'Sewing leather by hand (the sad',
    'how do I fix a hole in a pocket?': 'A hole in a pocket: turn it ins',
    'how do I shorten sleeves?': 'Shortening sleeves: a plain sle',
    'how do I tie a knot at the end of thread?': 'A knot at the end of thread (th',
    'what thread should I use for jeans?': 'Thread for jeans: all-purpose p',
    'how do I sew a blind hem?': 'A blind hem: by hand, fold the ',
    'how do I wind a bobbin?': 'Winding a bobbin: thread from t',
    'how do I fix a snag in a sweater?': 'A snag in a sweater: never cut ',
    'how do I repair a down jacket?': 'Repairing a down jacket: push a',
    'how do I patch work pants knees?': 'Patching the knees of work pant',
    'how do I make a quilt?': 'A first quilt: a simple pattern',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_mending_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("craft_rule", True)
    assert craft_rule(SimpleNamespace(), said).startswith(ROUTED[said])


def test_the_older_needle_leather_and_machine_answers_keep_theirs():
    assert craft_rule(SimpleNamespace(), "what needle should I use for denim?").startswith("Sewing machine needles")
    assert craft_rule(SimpleNamespace(), "how do I sew leather by hand?").startswith("Sewing leather by hand")
    assert craft_rule(SimpleNamespace(), "how do I thread a sewing machine?").startswith("Threading a sewing machine")


def test_a_down_jacket_is_never_told_to_pull_feathers_out():
    said = craft_rule(SimpleNamespace(), "how do I repair a down jacket?")
    assert "never pull it out" in said
