"""
tests.test_email_inbox
========================

Parsing raw messages into the shape the extractor wants (core/email_inbox.py, DEC-0133): the decoded sender and
subject, and the text/plain body in preference to HTML. Pure — no IMAP server (fetch_recent is the thin live wrapper
around this).
"""

from email.message import EmailMessage

from core.email_inbox import message_to_dict


def _raw(subject: str, sender: str, plain: str, html: str = "") -> bytes:
    """A raw email as a mailbox serves it: subject, sender, a plain body and an optional HTML one."""
    msg = EmailMessage()
    msg["From"] = sender
    msg["Subject"] = subject
    msg["Date"] = "Sat, 12 Sep 2026 10:00:00 -0500"
    msg.set_content(plain)
    if html:
        msg.add_alternative(html, subtype="html")
    return msg.as_bytes()


def test_a_message_parses_to_from_subject_and_the_plain_body():
    raw = _raw("Your order confirmation", "Lowe's <no-reply@email.lowes.com>",
               "John Deere Z315E\nTotal $3,300.00", html="<p>ignore this HTML</p>")
    got = message_to_dict(raw, "u42")
    assert got["from"] == "Lowe's <no-reply@email.lowes.com>"
    assert got["subject"] == "Your order confirmation"
    assert "John Deere Z315E" in got["body"] and "$3,300.00" in got["body"]
    assert "ignore this HTML" not in got["body"]  # text/plain is preferred, HTML skipped
    assert got["id"] == "u42"


def test_an_encoded_subject_is_decoded():
    # A UTF-8 encoded-word subject, as providers send for non-ASCII.
    raw = _raw("=?utf-8?B?WW91ciBiaWxsIGlzIHJlYWR5?=", "Utility <billing@wkrecc.com>", "Amount due: $140.87")
    got = message_to_dict(raw, "u7")
    assert got["subject"] == "Your bill is ready"


def test_a_plain_only_message_still_reads():
    raw = _raw("hi", "a@b.com", "just text, no html part")
    assert message_to_dict(raw, "u1")["body"].strip() == "just text, no html part"
