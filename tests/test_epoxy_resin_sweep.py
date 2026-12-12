"""The epoxy and resin sweep (2026-12-12): forty everyday epoxy and resin questions, each answered in code.

37 of the 40 went to the model before; sealing wood before a pour got the bench course's oil step (which would stop
the epoxy bonding) and a mold that leaks got a damp house's mold. Each question here must reach craft_rule through
its route and start with the answer core/craft_rules.EPOXY gives, and outside meanings (house mold, a cracked wall)
must stay away from the epoxy rows.
"""

from types import SimpleNamespace

import pytest

from core import craft_rules
from core.region import money
from core.assistant_turn import _own_tool_for

ANSWERS = {
    'how do I make a river table?': 'A river table: two slab halves ',
    'how much epoxy do I need for a river table?': 'Epoxy for a river table: the ri',
    'what epoxy should I use for a river table?': 'Deep pour epoxy is a slow-curin',
    'what is deep pour epoxy?': 'Deep pour epoxy is a slow-curin',
    'how thick can I pour epoxy?': 'How thick to pour epoxy: whatev',
    'how do I build a mold for epoxy?': 'A mold for epoxy: melamine-face',
    'what tape keeps epoxy from sticking?': "Tape that epoxy won't stick to:",
    'how do I seal wood before pouring epoxy?': 'Sealing wood before an epoxy po',
    'how do I get bubbles out of epoxy?': 'Bubbles in epoxy: seal the wood',
    'why is my epoxy cloudy?': 'Cloudy epoxy: moisture (humid r',
    'why is my epoxy not curing?': "Epoxy that's sticky or won't cu",
    'why is my epoxy sticky?': "Epoxy that's sticky or won't cu",
    'how long does epoxy take to cure?': 'Epoxy cure times: tabletop epox',
    'what temperature should epoxy cure at?': 'Epoxy curing temperature: about',
    'how do I color epoxy?': 'Coloring epoxy: mica powder (fi',
    'what is mica powder?': 'Coloring epoxy: mica powder (fi',
    'how do I make resin coasters?': 'Resin coasters: silicone coaste',
    'how do I make an epoxy tumbler?': 'An epoxy tumbler: a stainless t',
    'how do I sand epoxy?': 'Sanding epoxy: fully cured firs',
    'how do I polish epoxy to a shine?': 'Polishing epoxy to a shine: san',
    'how do I finish a river table?': 'Finishing a river table: flatte',
    'is epoxy safe to breathe?': 'Is epoxy safe to breathe: liqui',
    'what respirator do I need for epoxy?': 'A respirator for epoxy and resi',
    'how do I get epoxy off my skin?': 'Epoxy on skin: wipe it off righ',
    'how do I dispose of leftover epoxy?': 'Leftover epoxy: mix small lefto',
    'why did my epoxy crack?': 'Epoxy cracking: poured too thic',
    'why did my epoxy turn yellow?': 'Epoxy yellowing: all epoxy yell',
    'how do I stop epoxy from overheating?': 'Epoxy overheating (it gets hot,',
    'what is the difference between resin and epoxy?': 'Resin and epoxy: epoxy is one k',
    'how do I make a live edge epoxy table?': 'A live-edge epoxy table: the sl',
    'how do I fill knots with epoxy?': 'Filling knots with epoxy: clean',
    'how do I fill cracks in wood with epoxy?': 'Filling cracks with epoxy: the ',
    'can I use epoxy outside?': 'Epoxy outdoors: plain epoxy bre',
    'how do I price a river table?': 'Pricing a river table: slab cos',
    'how do I make epoxy jewelry?': 'Resin jewelry: small silicone m',
    'what is UV resin?': 'UV resin cures in a few minutes',
    'how do I embed objects in resin?': 'Embedding objects in resin: eve',
    'how do I make a resin mold?': 'Making a silicone mold: a box a',
    'how do I make silicone molds?': 'Making a silicone mold: a box a',
    'how do I keep epoxy from leaking out of the mold?': 'A mold for epoxy: melamine-face',
}


@pytest.mark.parametrize("question", sorted(ANSWERS))
def test_each_epoxy_question_is_answered_in_code(question):
    """Each sweep question routes to craft_rule and gets its own answer, never the model's."""
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(ANSWERS[question])


def test_sealing_wood_for_epoxy_never_gets_the_oil_step():
    """Sealing wood before a pour is epoxy's seal coat, and the answer warns oil stops the bond."""
    answer = craft_rules.craft_rule(None, "how do I seal wood before pouring epoxy?")
    assert "Never oil or wax first" in answer


def test_a_damp_house_mold_is_not_an_epoxy_mold():
    """Mold on a wall or in a bathroom never gets the epoxy mold answer."""
    for question in ("how do I get rid of mold in my bathroom?", "why is there mold on my wall?"):
        assert not (craft_rules.craft_rule(None, question) or "").startswith("A mold for epoxy")


def test_a_cracked_wall_is_not_cracked_epoxy():
    """A crack with no epoxy in the question never gets the epoxy cracking answer."""
    assert not (craft_rules.craft_rule(None, "why did my wall crack?") or "").startswith("Epoxy cracking")


def test_the_river_table_epoxy_sum_is_in_his_currency_and_worked_in_code():
    """How much epoxy works the sum (648 cubic inches, about 2.8 gallons) and prices it through money()."""
    answer = craft_rules.craft_rule(None, "how much epoxy do I need for a river table?")
    assert "2.8 gallons" in answer
    assert money(80, ",.0f") in answer
