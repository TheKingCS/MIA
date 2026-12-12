"""A studio pottery sweep (2026-12-12): forty questions on throwing, drying, glazing and firing through whole turns; thirty-eight had gone to the model.

What it does: checks each now reaches its own answer in core/craft_rules.py (`POTTERY`, checked first; a coil pot
stays the clay sweep's row), that pottery's broad words stay narrow (a concrete slab, lobster bisque, a splitting
wedge, reclaimed barn wood, a crawl space, cabinet pulls, a dishwasher-safe cutting board and a pine cone fire
starter are no pottery rows), that the kiln's firing cost is said in his currency, and that a kiln indoors is
vented.
How: `_own_tool_for` for the route, `craft_rule` for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

POTTERY = {
    'how do I center clay on the wheel?': 'Centering clay: wedge it, slap ',
    'how do I throw a bowl on the wheel?': 'Throwing a bowl: center about 1',
    'how do I throw a mug?': 'Throwing a mug: center about 1 ',
    'how do I pull a handle?': 'Pulling a handle: a carrot of s',
    'how do I attach a handle to a mug?': 'Attaching a handle: both the mu',
    'how do I trim a pot?': 'Trimming: at leather-hard, the ',
    'what is leather hard clay?': 'Leather-hard clay has dried eno',
    'what is bone dry clay?': 'Bone-dry clay has given up all ',
    'how long does pottery take to dry?': 'Drying pottery: slowly and even',
    'why did my pot crack while drying?': 'A pot cracking while drying: un',
    'what is bisque firing?': 'Bisque firing is the first firi',
    'what cone should I fire to?': 'What cone to fire to: your clay',
    'what is the difference between earthenware and stoneware?': 'Earthenware or stoneware: earth',
    'how do I glaze pottery?': 'Glazing pottery: bisqueware cle',
    'how thick should glaze be?': 'Glaze thickness: about a credit',
    'why is my glaze crawling?': 'Glaze crawling (it pulls back i',
    'why is my glaze crazing?': 'Crazing (a web of fine cracks i',
    'what is glaze pinholing?': 'Glaze pinholing (tiny holes in ',
    'how do I make my own glaze?': 'Making your own glaze: a tested',
    'is my glaze food safe?': 'Is a glaze food safe: a commerc',
    'how do I load a kiln?': 'Loading a kiln: bisque pieces c',
    'how long does a kiln firing take?': "A kiln firing's length: a bisqu",
    'how much does it cost to fire a kiln?': "A kiln firing's cost: the kiln'",
    'what kiln should I buy?': 'Which kiln to buy: an electric ',
    'do I need a vent for my kiln?': 'A kiln vent: yes for any kiln i',
    'how do I wedge clay?': 'Wedging clay: kneading it to ev',
    'how do I reclaim clay?': 'Reclaiming clay: let scraps dry',
    'what is slip?': 'Slip is clay mixed with water t',
    'how do I use underglaze?': 'Underglazes are colored slips f',
    'what is a slab built pot?': 'Slab building: roll clay to an ',
    'how do I make a slab mug?': 'Slab building: roll clay to an ',
    'what is raku firing?': 'Raku firing: glazed pieces fire',
    'how do I price pottery?': 'Pricing pottery: clay, glaze an',
    'what pottery sells best?': 'What pottery sells: mugs above ',
    'how do I make pottery dishwasher safe?': 'Dishwasher-safe pottery: stonew',
    'what wheel should I buy?': 'Which pottery wheel: a quiet, s',
    'how do I keep clay moist?': 'Keeping clay moist: sealed in t',
    'how do I sign my pottery?': 'Signing pottery: at leather-har',
}


@pytest.mark.parametrize("question", sorted(POTTERY))
def test_each_pottery_question_reaches_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(POTTERY[question])


@pytest.mark.parametrize("question", ["how do I pour a concrete slab?", "how do I make lobster bisque?",
                                      "how do I use a wedge to split wood?", "how do I reclaim barn wood?",
                                      "how do I insulate a crawl space?", "how do I install pull handles on cabinets?",
                                      "is my cutting board dishwasher safe?", "how do I make a pine cone fire starter?"])
def test_the_broad_words_are_no_pottery_rows(question):
    said = craft_rules.craft_rule(None, question) or ""
    assert not any(said.startswith(row[1][:20]) for row in craft_rules.POTTERY if isinstance(row[1], str))


def test_the_kiln_cost_is_in_his_currency(monkeypatch):
    import core.region

    monkeypatch.setattr(core.region, "money", lambda amount, spec=",.2f": f"<{amount:{spec}}>")
    assert "<0.15>" in craft_rules.craft_rule(None, "how much does it cost to fire a kiln?")


def test_a_kiln_indoors_is_vented():
    assert craft_rules.craft_rule(None, "do I need a vent for my kiln?").startswith("A kiln vent: yes")
