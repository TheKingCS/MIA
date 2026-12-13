"""The sewing sweep (2026-12-13): everyday sewing machine, garment and quilting questions answered in code.

33 of 40 went to the model before, and how often to change the needle got "which job on which thing?". Each question
here must reach craft_rule through its route and start with the answer core/craft_rules.SEWING (or an older row)
gives; a chainsaw's tension, drywall seams and a batting cage stay away from the sewing rows.
"""

from types import SimpleNamespace

import pytest

from core import craft_rules
from core.assistant_turn import _own_tool_for

ANSWERS = {
    'how do I thread a sewing machine?': 'Threading a sewing machine: pre',
    'how do I wind a bobbin?': 'Winding a bobbin: thread from t',
    'why does my sewing machine thread keep breaking?': 'Thread that keeps breaking: ret',
    'why is my sewing machine skipping stitches?': 'A sewing machine skipping stitc',
    'why is my thread bunching underneath?': 'Thread bunching underneath (a b',
    'how do I adjust thread tension?': 'Adjusting thread tension: sew a',
    'what needle should I use for denim?': 'Sewing machine needles by fabri',
    'how often should I change my sewing machine needle?': 'Changing a sewing machine needl',
    'how do I oil my sewing machine?': 'Oiling a sewing machine: unplug',
    'how do I sew a straight seam?': 'Sewing a straight seam: line th',
    'what seam allowance should I use?': 'Seam allowance: whatever the pa',
    'how do I finish a seam without a serger?': 'Finishing seams without a serge',
    'what is a serger?': 'A serger (an overlocker) sews a',
    'how do I sew a button on?': 'Sewing on a button: double thre',
    'how do I hem pants?': 'Hemming pants: put them on with',
    'how do I install a zipper?': 'Putting in a zipper: baste the ',
    'how do I sew a buttonhole?': 'Sewing a buttonhole: mark its l',
    'how do I patch jeans?': 'Patching clothes: trim loose th',
    'how do I darn a sock?': 'Darning a sock or sweater: wool',
    'how do I read a sewing pattern?': 'Reading a sewing pattern: the e',
    'how do I take my measurements for sewing?': 'Measurements for sewing: a soft',
    'how do I prewash fabric?': 'Prewashing fabric: wash and dry',
    'what fabric is best for beginners?': 'Fabric for a beginner: a medium',
    'how do I start quilting?': 'Starting quilting: a rotary cut',
    'how do I cut fabric for a quilt?': 'Cutting fabric for a quilt: pre',
    'what is a fat quarter?': 'A fat quarter is a quarter yard',
    'how do I make a quilt sandwich?': 'A quilt sandwich: the backing f',
    'how do I bind a quilt?': 'Binding a quilt: strips 2.25 to',
    'how do I machine quilt on a regular sewing machine?': 'Machine quilting on a home mach',
    'how much fabric do I need for a quilt?': 'Fabric for a quilt, roughly (to',
    'what batting should I use?': 'Quilt batting: cotton for a fla',
    'how do I sew a pillowcase?': 'A pillowcase (the burrito way):',
    'how do I make curtains?': 'Making curtains: measure the wi',
    'how do I sew a tote bag?': 'A tote bag: two rectangles of c',
    'how do I use a rotary cutter?': 'Using a rotary cutter: on a sel',
    'how do I sew with knit fabric?': 'Sewing knit fabric: a ballpoint',
    'how do I sew leather on a sewing machine?': 'Leather on a home sewing machin',
    'how do I make a cloth face mask?': 'A cloth face mask: two layers o',
    'how do I sew canvas?': 'Sewing canvas: a denim or jeans',
    'how do I repair a tear in a jacket?': 'Patching clothes: trim loose th',
}


@pytest.mark.parametrize("question", sorted(ANSWERS))
def test_each_sewing_question_is_answered_in_code(question):
    """Each sweep question routes to craft_rule and gets its own answer, never the model's."""
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(ANSWERS[question])


def test_outside_meanings_stay_off_the_sewing_rows():
    """A chainsaw chain's tension, drywall seams and a batting cage never get sewing answers."""
    for question in ("how do I adjust the tension on my chainsaw chain?", "how do I finish drywall seams?",
                     "where is the batting cage?"):
        answer = craft_rules.craft_rule(None, question) or ""
        assert not answer.startswith(("Adjusting thread tension", "Finishing seams", "Quilt batting"))
