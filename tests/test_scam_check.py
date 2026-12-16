"""
tests.test_scam_check
=======================

Is this message a scam (core/scam_check.py, DEC-0314): the common scam emails and texts are named with their signs,
ordinary messages and a company's real ones aren't, a pasted message reaches the check by voice before any other
route, and the Inbox's screen asks the same check (/api/scam-check).
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, scam_check as s  # noqa: E402

SCAMS = [
    "USPS: Your package could not be delivered due to an incomplete address. Update it within 24 hours at "
    "https://usps-redelivery-help.com/track",
    "Your Amazon account has been suspended. Verify your account at http://amaz0n-secure.co/login immediately",
    "Hi mom, this is my new number, I lost my phone. Can you send me some money on Zelle? Dont tell dad",
    "Unpaid toll balance of $4.15. Pay now to avoid a late fee: https://ezpass-tolls.top/pay",
    "Microsoft Security Alert: your computer is infected. Call Windows support at 1-888-555-0199 now",
    "This is the IRS. You owe back taxes and a warrant will be issued for your arrest unless you pay today with gift "
    "cards.",
    "Your Geek Squad auto-renewal of $399.99 was charged. If you did not authorize this, call 1-800-555-0123 to cancel.",
    "Congratulations! You've won a $1,000 Walmart gift card. Claim your prize here: bit.ly/claim-now",
    "We noticed a sign-in. Reply with the 6-digit verification code we just sent to keep your account active.",
]

FINE = [
    "Hey, are we still on for dinner Saturday at 6? I can bring the salad.",
    "Your order has shipped and will arrive Thursday. Track it in the Amazon app or at https://www.amazon.com/orders",
    "Reminder: your dentist appointment is Tuesday at 2:30. Reply C to confirm.",
    "The feed store has your order of layer pellets ready for pickup after noon.",
    "Thanks for your Etsy order! We'll let you know when it ships.",
]


@pytest.mark.parametrize("message", SCAMS)
def test_the_common_scams_are_named_as_scams(message):
    assert s.verdict(message) == s.LIKELY, s.signs(message)
    assert s.describe(message).startswith("That looks like a scam.")


@pytest.mark.parametrize("message", FINE)
def test_ordinary_messages_and_a_companys_real_ones_show_no_signs(message):
    assert s.verdict(message) == s.NONE_FOUND, s.signs(message)
    assert "isn't a guarantee" in s.describe(message)


def test_a_sender_whose_address_isnt_the_companys_is_a_sign():
    said = " ".join(sign for _w, sign in s.signs("Your PayPal payment was received.", "service@paypal-billing.net"))
    assert "sent from paypal-billing.net" in said
    assert not s.link_signs("Your PayPal payment was received.", "service@paypal.com")


def test_a_brands_own_subdomain_is_its_own_and_a_lookalike_is_not():
    assert not s.link_signs("PayPal: see https://www.paypal.com/activity")
    assert s.link_signs("PayPal: see https://paypal.com.account-check.ru/login")


def test_the_message_is_taken_from_after_the_ask_and_too_short_is_none():
    assert s.message_in("is this a scam: Your package is on hold, pay the fee") == "Your package is on hold, pay the fee"
    assert s.message_in('does this look legit? "Claim your refund now at this link today"').startswith("Claim")
    assert s.message_in("is this a scam?") == ""
    assert s.message_in("is this a scam: hi") == ""


def _turn(said):
    """The reply to `said` through her own answers, with the scam tool registered."""
    from core.assistant_actions import AssistantActionRegistry

    registry = AssistantActionRegistry()
    s.register_scam_check_actions(registry)
    return assistant_turn._own_tool_reply(SimpleNamespace(assistant_actions=registry), said)


def test_a_pasted_message_reaches_the_check_before_any_other_route():
    assert _turn("is this a scam: " + SCAMS[0]).startswith("That looks like a scam.")
    assert _turn("I got this text: " + SCAMS[3]).startswith("That looks like a scam.")
    # its words never reach another route: "how do I can tomatoes" inside a pasted message stays the check's
    reply = _turn("is this a scam: Win a free canner! Learn how do I can tomatoes, claim your prize now")
    assert reply.startswith(("That looks like a scam.", "Be careful with that one."))
    assert _turn("is this a scam?") == s.ASK_FOR_IT


def test_the_inbox_screen_asks_the_same_check(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    import server.app as server_app
    from tests.engine_world import build_world

    world = build_world(tmp_path, monkeypatch)
    world.voice = world.llm = world.push_subscriptions = None
    world.profiles.set_password(world.me.profile_id, "pw")
    client = TestClient(server_app.create_app(world))
    token = client.post("/api/login", json={"profile_id": world.me.profile_id, "password": "pw"}).json()["token"]
    client.headers.update({"Authorization": f"Bearer {token}"})
    got = client.post("/api/scam-check", json={"text": SCAMS[1]}).json()
    assert got["verdict"] == s.LIKELY and got["answer"].startswith("That looks like a scam.")
    assert client.post("/api/scam-check", json={"text": "hi"}).status_code == 400
