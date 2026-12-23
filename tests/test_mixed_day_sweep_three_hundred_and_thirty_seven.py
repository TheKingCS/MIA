"""
tests/test_mixed_day_sweep_three_hundred_and_thirty_seven.py — mixed day sweep 337, planning the garden in winter.

What it is: the fixes from putting a winter evening of seed catalogs and garden plans through whole turns. What it
does: checks that an order paid for ("I ordered seeds for 42 dollars") is said as bought, so the money is kept (it was
only "Noted"); that what to plant after or where tomatoes were is answered by family rotation, and potatoes beside
tomatoes with the shared blight, both routed (they went to the model); and that "together" still gives the companions'
answer for other crops. How: reshaped, crop_growing.grow_rule and the route list.
"""

from core import assistant_turn, crop_growing


def test_an_order_paid_for_is_said_as_bought():
    assert assistant_turn.reshaped("I ordered seeds from quill creek for 42 dollars") == \
        "I bought seeds from quill creek for 42 dollars"
    assert assistant_turn.reshaped("we ordered a new chain for $25") == "we bought a new chain for $25"
    assert assistant_turn.reshaped("I ordered pizza for the kids") == "I ordered pizza for the kids"


def test_rotation_and_potatoes_beside_tomatoes_are_answered_and_routed():
    for said, start in (("what can I plant after tomatoes", "Rotate by family"),
                        ("what should I plant where the tomatoes were", "Rotate by family"),
                        ("can I plant potatoes next to tomatoes", "Better not: potatoes and tomatoes"),
                        ("can tomatoes and potatoes be planted together", "Better not: potatoes and tomatoes")):
        assert crop_growing.grow_rule(None, said).startswith(start), said
        assert any(n == "grow_rule" and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS), said
    assert crop_growing.grow_rule(None, "can carrots and onions be planted together").startswith("Good neighbors")
