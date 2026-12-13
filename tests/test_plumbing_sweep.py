"""The plumbing sweep (2026-12-13): everyday plumbing questions answered in code.

13 of 40 went to the model before, "where is my water shut off valve?" said it wasn't in his inventory, and
"how do I install a garbage disposal?" got the jammed disposal's fix. Each question here must reach its tool
(house_fix: core/house_fixes.FIXTURES and older rows; water_rule: core/water_system.RULES) and start with its answer.
"""

from types import SimpleNamespace

import pytest

from core import house_fixes, water_system
from core.assistant_turn import _WHERE_IS, _own_tool_for

ANSWERS = {
    'how do I fix a leaky faucet?': ('house_fix', 'A dripping faucet: shut the val'),
    'how do I fix a running toilet?': ('house_fix', 'A running toilet is almost alwa'),
    'how do I unclog a toilet without a plunger?': ('house_fix', 'Unclogging a toilet: stop it ov'),
    'how do I unclog a bathroom sink?': ('house_fix', 'A clogged drain, gentlest first'),
    'how do I unclog a shower drain?': ('house_fix', 'A clogged drain, gentlest first'),
    'how do I use a drain snake?': ('house_fix', 'Using a drain snake: pull the s'),
    'why is my water pressure low?': ('water_rule', 'Weak water pressure on a well, '),
    'how do I fix low water pressure in the shower?': ('house_fix', 'Weak pressure at one shower: so'),
    'how do I replace a toilet fill valve?': ('house_fix', 'Replacing a toilet fill valve o'),
    'how do I replace a wax ring?': ('house_fix', "Replacing a toilet's wax ring: "),
    'how do I fix a leaking pipe under the sink?': ('house_fix', 'A leaking pipe: shut the water '),
    'what is a sharkbite fitting?': ('house_fix', 'A SharkBite (push-to-connect) f'),
    'how do I glue pvc pipe?': ('house_fix', 'Gluing PVC pipe: cut square, de'),
    'how do I shut off the water to my house?': ('house_fix', 'The main water shutoff: usually'),
    'where is my water shut off valve?': ('house_fix', 'The main water shutoff: usually'),
    'how do I replace a shower head?': ('house_fix', 'Replacing a shower head: unscre'),
    'how do I fix a dripping shower valve?': ('house_fix', 'A dripping shower valve: shut t'),
    'how do I replace a kitchen faucet?': ('house_fix', 'Replacing a faucet: shut the va'),
    'how do I install a garbage disposal?': ('house_fix', 'Installing a garbage disposal: '),
    'why does my drain smell?': ('house_fix', 'A smelly drain: pour 1/2 cup of'),
    'what is a p trap?': ('house_fix', 'A P-trap is the U-shaped bend u'),
    'how do I clean a p trap?': ('house_fix', 'Cleaning a P-trap: a bucket und'),
    'how do I drain my water heater?': ('house_fix', 'Flushing a tank water heater, o'),
    'why is my water heater making noise?': ('house_fix', 'A water heater that pops or rum'),
    'how do I relight a water heater pilot?': ('house_fix', 'If you smell gas (rotten eggs) '),
    'how do I replace a water heater element?': ('house_fix', 'Replacing a water heater elemen'),
    'why is my hot water running out fast?': ('house_fix', 'Hot water running out fast: sed'),
    'how do I winterize plumbing in a cabin?': ('water_rule', "Winterizing a cabin's plumbing:"),
    'how do I install an outdoor faucet?': ('water_rule', 'Installing an outdoor faucet: a'),
    'how do I fix a leaking hose bib?': ('water_rule', 'A leaking outdoor faucet: from '),
    'what size pipe for a house water line?': ('water_rule', 'For a water line at about 10 gp'),
    'how do I install a pressure tank for a well?': ('water_rule', 'Installing a well pressure tank'),
    'how do I replace a well pressure switch?': ('water_rule', 'Replacing a well pressure switc'),
    'when should I call a plumber?': ('house_fix', 'Call a plumber for: a gas line '),
}


def _answer(tool, question):
    """The answer the question's tool gives, called the way the turn calls it."""
    return house_fixes.house_fix(None, question) if tool == "house_fix" else water_system.water_rule(question)


@pytest.mark.parametrize("question", sorted(ANSWERS))
def test_each_plumbing_question_is_answered_in_code(question):
    """Each sweep question routes to its tool and gets its own answer, never the model's."""
    tool, start = ANSWERS[question]
    assert _own_tool_for(SimpleNamespace(), question) == (tool, True)
    assert _answer(tool, question).startswith(start)


def test_the_houses_shutoff_is_never_looked_for_in_his_inventory():
    """Where the shutoff, panel or septic tank is never reaches the inventory lookup; his drill still does."""
    for question in ("where is my water shut off valve?", "where's the breaker box?", "where is my septic tank?"):
        assert not _WHERE_IS.match(question)
    assert _WHERE_IS.match("where's my drill?")


def test_installing_a_disposal_is_not_the_jammed_ones_fix():
    """Installing a disposal gets the install steps, and a jammed one still gets its fix."""
    assert house_fixes.house_fix(None, "how do I install a garbage disposal?").startswith("Installing a garbage disposal")
    assert house_fixes.house_fix(None, "my garbage disposal hums but won't turn").startswith("A garbage disposal that hums")


def test_a_shock_from_a_faucet_stays_first():
    """A shock from the outdoor faucet still gets the ground-fault warning before any faucet answer."""
    assert water_system.water_rule("I got a shock from the outdoor faucet").startswith("A shock from the water")
