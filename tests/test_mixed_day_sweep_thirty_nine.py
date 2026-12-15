"""The thirty-ninth mixed day sweep: 30 sewing, needlework, soap, candle, clay and carving troubles said as they are.

What it is: the tests for a thirty-ninth mixed sweep (2026-12-15), in which 27 of 30 craft troubles said as
statements ("the needle keeps breaking", "I dropped a stitch", "the soap didn't set") went to the model, five with
an answer in core/craft_rules.py that no route reached, and "I dropped a stitch" met core/fix_rules.py's answer for
a cut that needs stitches.
What it does: checks each has a route to craft_rule and its answer (new MEND_TWO rows for a breaking needle,
puckering fabric, a wavy seam, tight knitting, a dropped stitch, splitting yarn, a curling scarf, curving crochet,
quilt corners, fraying fabric, soda ash, candle sinkholes, a candle that won't stay lit, a
split carving, sticky clay, wool that won't felt, cracking paint and puckered embroidery; the blotchy stain row
widened to "splotchy" and the soft soap row to soap that didn't set); that a knitter's or sewer's stitches never
get the cut's answer while a person's still do;
and that nearby sentences (clay soil, curling leaves, a needle in an arm) aren't routed or answered as crafts.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, fix_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of craft_rule's answer, from the probe after the fix
ROUTED = {
    'the sewing machine is skipping stitches': 'A sewing machine skipping stit',
    'the thread keeps breaking': 'Thread that keeps breaking: re',
    'the bobbin thread is bunching': 'Thread bunching underneath (a ',
    'the needle keeps breaking': 'A sewing machine needle that k',
    'the fabric is puckering': 'Fabric puckering along a seam:',
    'the seam is wavy': 'A wavy seam usually means the ',
    'my knitting is too tight': "Knitting that's too tight: kni",
    'I dropped a stitch': 'A dropped stitch in knitting: ',
    'the yarn is splitting': 'Yarn that keeps splitting: use',
    'my scarf is curling': 'A knitted scarf curling is sto',
    'the crochet is curving': 'Crochet curving or cupping usu',
    "the quilt corners don't match": "Quilt corners that don't meet:",
    'the fabric frayed': 'Fabric fraying at the cut edge',
    'the zipper is stuck': 'A zipper: stuck, rub graphite ',
    "the soap didn't set": 'Soft soap: too much liquid or a',
    'the soap has white powder on it': 'White powder on top of soap is',
    'the candle is tunneling': 'Tunneling (burning straight do',
    'the candle has sinkholes': 'Sinkholes in a homemade candle',
    "the candle won't stay lit": "A candle that won't stay lit u",
    'the leather is cracking': 'Cleaning and conditioning leat',
    'the wood carving split': 'A carving splitting: green woo',
    'the pottery cracked in the kiln': 'Pots crack or burst in a fire ',
    'the glaze crawled': 'Glaze crawling (it pulls back ',
    'the clay is too sticky': "Clay that's too sticky is too ",
    "the felt won't felt": "Wool that won't felt: check it",
    'the paint is cracking': 'Paint cracking as it dries usu',
    'the stain is splotchy': 'Blotchy stain: pine, cherry, m',
    'the embroidery is puckering': 'Embroidery puckering: keep the',
}

# everyday sentences near the new routes, none a craft trouble
NEARBY = ["I need stitches", "does this cut need stitches", "my stitches are itchy", "the needle broke off in my arm",
          "my clay soil is too wet", "the garden clay is sticky", "the leaves are curling", "the rope is fraying",
          "the edges of the pie are curling", "my knee is tight", "the candle is lit", "my scarf is red",
          "I felt the wool", "how do I knit a scarf", "the wall is cracking"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_craft_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_craft_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("craft_rule", True)


@pytest.mark.parametrize("said", ["I dropped a stitch", "my knitting stitches are too tight",
                                  "the sewing machine skips stitches", "how many stitches do I cast on"])
def test_a_knitters_or_sewers_stitches_never_get_the_answer_for_a_cut(said):
    assert not (fix_rules.fix_rule(None, said) or "").startswith("A cut likely needs stitches")


@pytest.mark.parametrize("said", ["I need stitches", "does this cut need stitches", "I cut my hand, do I need stitches"])
def test_a_cut_that_may_need_stitches_still_gets_its_answer(said):
    assert fix_rules.fix_rule(None, said).startswith("A cut likely needs stitches")


@pytest.mark.parametrize("said", ["my clay soil is too wet", "the garden clay is sticky", "the needle broke off in my arm",
                                  "the leaves are curling", "the rope is fraying"])
def test_the_garden_a_body_or_a_rope_never_gets_a_craft_trouble_answer(said):
    answer = craft_rules.craft_rule(None, said) or ""
    assert not answer.startswith(("Clay that's too sticky", "A sewing machine needle", "A knitted scarf",
                                  "Fabric fraying"))


def test_no_thirty_ninth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in craft_rules.craft_rule(None, said)
