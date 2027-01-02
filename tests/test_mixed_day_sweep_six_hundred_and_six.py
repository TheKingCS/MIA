"""
tests/test_mixed_day_sweep_six_hundred_and_six.py — mixed day sweep 606, computer help.

What it is: the fix from putting a day of computer questions through whole turns. What it does: checks that finding
an IP address and restarting or resetting the router get core/tech_help's new rows, and that connecting a printer
reaches its printer row (widened to "connect"), through a new route, while restarting a truck stays the model's. How:
the route list and tech_help.tech_help.
"""

from core import assistant_turn, tech_help


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_computer_question_gets_its_row():
    for said, start in (("how do I find my ip address", "Your IP address"),
                        ("what's my ip address", "Your IP address"),
                        ("how do I restart my router", "Restarting the router"),
                        ("how do I reset my router", "Restarting the router"),
                        ("how do I connect my printer", "Turn the printer off and on")):
        assert "tech_help" in _routes(said), said
        assert tech_help.tech_help(None, said).startswith(start), said


def test_restarting_a_truck_is_not_the_router():
    said = "how do I restart my truck"
    assert "tech_help" not in _routes(said)
    assert not (tech_help.tech_help(None, said) or "").startswith("Restarting the router")
