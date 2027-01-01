"""
tests/test_mixed_day_sweep_five_hundred_and_eighty_two.py — mixed day sweep 582, a car.

What it is: the fix from putting a day of car questions through whole turns. What it does: checks that "how do I know
if my brakes are bad" (or brake pads worn) reaches core/truck_facts' older brake pad row (widened) through a new
truck_rule route, and that clicking on a turn reaches its older CV joint row, while a plain "my brakes are bad" stays
the model's. How: the route list and truck_rule.
"""

from core import assistant_turn, truck_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words, in the order they're tried."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_worn_brakes_and_a_click_on_a_turn_get_the_older_rows():
    for said, start in (("how do I know if my brakes are bad", "Replacing brake pads"),
                        ("how can I tell if my brakes need replacing", "Replacing brake pads"),
                        ("how do I know if my brake pads are worn", "Replacing brake pads"),
                        ("why is my car making a clicking noise when I turn", "A clicking when turning"),
                        ("why does my truck click when I turn", "A clicking when turning")):
        assert _routes(said)[:1] == ["truck_rule"], said
        assert truck_facts.truck_rule(said).startswith(start), said


def test_a_plain_statement_about_the_brakes_is_not_routed_here():
    assert "truck_rule" not in _routes("my brakes are bad")
