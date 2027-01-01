"""
tests/test_mixed_day_sweep_five_hundred_and_ninety_one.py — mixed day sweep 591, computer and phone help.

What it is: the fix from putting a day of computer and phone questions through whole turns. What it does: checks that
faster Wi-Fi and a battery that dies fast reach core/tech_help's older rows (widened), that a printer onto the Wi-Fi,
the Wi-Fi password, blocking a number, forwarding an email and a VPN get its new rows, and that "forward this email to
Sam" (a thing to do, not a how-to) stays off the tech_help route. How: the route list and tech_help.
"""

from core import assistant_turn, tech_help


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_how_to_gets_its_tech_help_row():
    for said, start in (("how do I get my wifi faster", "Run a speed test"),
                        ("why does my phone battery die so fast", "Settings, Battery"),
                        ("how do I connect my printer to wifi", "A printer onto the Wi-Fi"),
                        ("how do I find my wifi password", "Your Wi-Fi password"),
                        ("how do I block a number on my phone", "Blocking a number"),
                        ("how do I forward an email", "Forwarding an email"),
                        ("what is a vpn", "A VPN sends")):
        assert "tech_help" in _routes(said), said
        assert tech_help.tech_help(None, said).startswith(start), said


def test_forwarding_a_particular_email_is_not_the_how_to_route():
    assert "tech_help" not in _routes("forward this email to Sam")
