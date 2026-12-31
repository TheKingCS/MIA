"""
tests/test_mixed_day_sweep_five_hundred_and_forty_three.py — mixed day sweep 543, turkeys and quail.

What it is: the fixes from putting a day of turkey and quail questions through whole turns. What it does: checks
that turkeys in the cold reach core/animal_facts' new row (and that a turkey being thawed or cooked doesn't), a
turkey's butcher weight the butcher row (widened, now with dressed weights), and quail in the cold and per cage
their older rows (widened). How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_turkey_and_quail_questions_reach_their_rows():
    for said, start in (("what weight do you butcher turkeys", "Butchering a turkey"),
                        ("how cold is too cold for turkeys", "Turkeys handle cold well"),
                        ("how cold is too cold for quail", "Quail in winter"),
                        ("how many quail per cage", "Quail (Coturnix) need about 1 square foot")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said
    assert "dress out" in animal_facts.say(None, "what weight do you butcher turkeys")


def test_a_turkey_being_thawed_or_cooked_is_not_a_live_bird_in_the_cold():
    for said in ("can I thaw the turkey in the cold garage", "how cold should the fridge be to thaw a turkey"):
        assert not animal_facts.say(None, said).startswith("Turkeys handle cold well"), said
