"""
tests.test_email_extract
==========================

Pulling real-world facts out of email (core/email_extract.py, DEC-0133): an order confirmation becomes a purchase, an
auto-care receipt a service, a utility email a bill with its due date, a protection-plan notice a warranty reminder —
each secret-free. A card or account number in a message never survives into a fact (docs/SECURITY.md step 6).
"""

from core.email_extract import EmailFact, extract

LOWES_ORDER = {
    "from": "Lowe's <no-reply@email.lowes.com>", "id": "m1",
    "subject": "Your order confirmation",
    "body": "Thanks for your order!\nJohn Deere Z315E 42-in Zero-Turn Mower\nOrder # 300901249261492037\n"
            "Total: $3,300.00\nDelivery: Sep 12, 2026 to 351 Snipe Creek Rd\nUnsubscribe here",
}
WALMART_SERVICE = {
    "from": "Walmart Auto Care <help@walmart.com>", "id": "m2",
    "subject": "Your Auto Care Center receipt",
    "body": "Oil change (up to 5 qts)\nOrder 2000156-09780695\nPaid with card 4111 1111 1111 1111\nTotal $38.88",
}
ELECTRIC_BILL = {
    "from": "West KY Rural Electric <billing@wkrecc.com>", "id": "m3",
    "subject": "Your bill is ready",
    "body": "Your statement is ready.\nAmount due: $140.87\nDue date: Nov 23, 2026\nAccount 226626164802",
}
WARRANTY = {
    "from": "Lowe's Protection Plus <noreply@lowesprotect.com>", "id": "m4",
    "subject": "Your protection plan",
    "body": "Your manufacturer warranty coverage ends Nov 7, 2026. Consider a protection plan.",
}


def _one(message, kind) -> EmailFact:
    """The single fact of `kind` an email yields (fails the test when there isn't exactly one)."""
    facts = [f for f in extract(message) if f.kind == kind]
    assert len(facts) == 1, f"expected one {kind} fact, got {[f.kind for f in extract(message)]}"
    return facts[0]


def test_an_order_confirmation_becomes_a_purchase_for_the_garage():
    f = _one(LOWES_ORDER, "purchase")
    assert f.sink == "garage" and f.fields["vendor"] == "Lowe's" and f.fields["amount"] == 3300.0
    assert f.fields["order"] == "300901249261492037" and "John Deere" in f.fields["item"]
    assert f.confidence == "high" and f.source == "m1"


def test_an_auto_care_receipt_becomes_a_service_and_drops_the_card_number():
    f = _one(WALMART_SERVICE, "service")
    assert f.fields["task"] == "oil & filter change" and f.fields["amount"] == 38.88
    assert f.fields["order"] == "2000156-09780695"
    # the card number must not survive anywhere in the fact
    blob = f.title + " " + " ".join(str(v) for v in f.fields.values())
    assert "4111" not in blob and "1111" not in blob


def test_a_utility_email_becomes_a_bill_with_its_due_date_and_no_account_number():
    f = _one(ELECTRIC_BILL, "bill")
    assert f.sink == "budget" and f.fields["amount"] == 140.87 and "Nov 23, 2026" in f.fields["due"]
    blob = f.title + " " + " ".join(str(v) for v in f.fields.values())
    assert "226626164802" not in blob and f.confidence == "high"


def test_a_protection_plan_notice_becomes_a_warranty_reminder():
    f = _one(WARRANTY, "warranty")
    assert f.sink == "reminders" and "expir" in f.title.lower()
    assert "Nov 7, 2026" in (f.fields.get("expires") or "")


def test_an_unrelated_email_yields_nothing():
    assert extract({"from": "a@friend.com", "subject": "lunch?", "body": "wanna grab tacos", "id": "x"}) == []


def test_every_long_digit_run_is_stripped_before_anything_is_kept():
    msg = {"from": "store <no-reply@email.lowes.com>", "id": "s1", "subject": "Your order confirmation",
           "body": "Widget\nOrder # 12\nCard 4242424242424242\nSSN 123-45-6789\nTotal $10.00"}
    f = _one(msg, "purchase")
    blob = f.title + " " + " ".join(str(v) for v in f.fields.values())
    assert "4242424242424242" not in blob and "4242" not in blob
